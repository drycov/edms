from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto.workflows import (
    ApprovalActionCreate,
    WorkflowStartRequest,
    WorkflowTemplateCreate,
)
from app.application.services.audit_service import AuditService
from app.application.services.notification_service import NotificationService
from app.core.exceptions.http import NotFoundError
from app.domain.shared.enums import (
    ApprovalDecision,
    DocumentStatus,
    TaskStatus,
    WorkflowInstanceStatus,
)
from app.infrastructure.persistence.models import (
    ApprovalActionModel,
    TaskModel,
    WorkflowInstanceModel,
    WorkflowTemplateModel,
)
from app.infrastructure.persistence.unit_of_work import UnitOfWork


class WorkflowService:
    def __init__(self, session: AsyncSession) -> None:
        self.uow = UnitOfWork(session)
        self.audit = AuditService(session)
        self.notifications = NotificationService(session)

    async def create_template(self, data: WorkflowTemplateCreate) -> WorkflowTemplateModel:
        template = WorkflowTemplateModel(
            name=data.name,
            code=data.code,
            definition=data.definition,
            is_active=True,
        )
        await self.uow.workflow_templates.add(template)
        await self.uow.commit()
        return template

    async def start(self, data: WorkflowStartRequest, *, actor_id: UUID) -> WorkflowInstanceModel:
        template = await self.uow.workflow_templates.find_by_code(data.template_code)
        document = await self.uow.documents.get(data.document_id)
        if template is None:
            raise NotFoundError("Workflow template not found")
        if document is None:
            raise NotFoundError("Document not found")

        initial_state = str(template.definition.get("initial_state", "start"))
        instance = WorkflowInstanceModel(
            template_id=template.id,
            document_id=document.id,
            current_state=initial_state,
            status=WorkflowInstanceStatus.RUNNING,
            context=data.context,
        )
        document.status = DocumentStatus.ON_APPROVAL
        await self.uow.workflow_instances.add(instance)
        await self.uow.session.flush()
        await self._create_stage_tasks(
            instance=instance,
            template=template,
            actor_id=actor_id,
            document_title=document.title,
        )
        await self.audit.record(
            actor_id=actor_id,
            action="workflow.start",
            entity_type="workflow_instance",
            entity_id=instance.id,
            new_value={"document_id": str(document.id), "template_code": template.code},
        )
        await self.uow.commit()
        return instance

    async def approve(self, data: ApprovalActionCreate, *, actor_id: UUID) -> ApprovalActionModel:
        instance = await self.uow.workflow_instances.get(data.workflow_instance_id)
        if instance is None:
            raise NotFoundError("Workflow instance not found")
        template = await self.uow.workflow_templates.get(instance.template_id)
        document = await self.uow.documents.get(instance.document_id)
        if template is None:
            raise NotFoundError("Workflow template not found")
        if document is None:
            raise NotFoundError("Document not found")

        action = ApprovalActionModel(
            workflow_instance_id=data.workflow_instance_id,
            document_id=data.document_id,
            actor_id=actor_id,
            decision=data.decision,
            comment=data.comment,
            delegated_to_id=data.delegated_to_id,
            decided_at=datetime.now(tz=UTC),
        )
        await self.uow.approvals.add(action)

        current_task = await self.uow.tasks.get_open_for_assignee_state(
            workflow_instance_id=instance.id,
            workflow_state=instance.current_state,
            assignee_id=actor_id,
        )
        if current_task is not None:
            await self._apply_decision_to_task(current_task, data)

        await self._advance_workflow_after_decision(
            instance=instance,
            template=template,
            document_id=document.id,
            document_title=document.title,
            decision=data.decision,
            actor_id=actor_id,
        )
        await self.audit.record(
            actor_id=actor_id,
            action=f"approval.{data.decision.value.lower()}",
            entity_type="approval_action",
            entity_id=action.id,
            new_value=data.model_dump(mode="json"),
        )
        await self.uow.commit()
        return action

    async def _apply_decision_to_task(
        self,
        task: TaskModel,
        data: ApprovalActionCreate,
    ) -> None:
        if data.decision == ApprovalDecision.DELEGATE and data.delegated_to_id is not None:
            task.assignee_id = data.delegated_to_id
            task.status = TaskStatus.TODO
            task.version += 1
            await self.notifications.create_in_app(
                recipient_id=data.delegated_to_id,
                subject="Approval task delegated",
                payload={"task_id": str(task.id), "document_id": str(task.document_id)},
            )
            return

        if data.decision in {ApprovalDecision.APPROVE, ApprovalDecision.REJECT}:
            task.status = TaskStatus.DONE
            task.version += 1
        elif data.decision == ApprovalDecision.REQUEST_CHANGES:
            task.status = TaskStatus.DONE
            task.version += 1

    async def _advance_workflow_after_decision(
        self,
        *,
        instance: WorkflowInstanceModel,
        template: WorkflowTemplateModel,
        document_id: UUID,
        document_title: str,
        decision: ApprovalDecision,
        actor_id: UUID,
    ) -> None:
        if decision == ApprovalDecision.DELEGATE:
            return

        if decision == ApprovalDecision.REJECT:
            await self._cancel_open_stage_tasks(instance)
            await self._finish_workflow(
                instance,
                document_id=document_id,
                document_status=DocumentStatus.REJECTED,
                workflow_status=WorkflowInstanceStatus.COMPLETED,
            )
            return

        if decision == ApprovalDecision.REQUEST_CHANGES:
            await self._cancel_open_stage_tasks(instance)
            await self._finish_workflow(
                instance,
                document_id=document_id,
                document_status=DocumentStatus.DRAFT,
                workflow_status=WorkflowInstanceStatus.WAITING,
            )
            return

        if decision != ApprovalDecision.APPROVE:
            return

        open_tasks = await self.uow.tasks.list_open_for_workflow_state(
            instance.id,
            instance.current_state,
        )
        if open_tasks:
            return

        next_state = self._find_next_state(template.definition, instance.current_state, "approve")
        if next_state is None or next_state in {"approved", "completed", "end"}:
            await self._finish_workflow(
                instance,
                document_id=document_id,
                document_status=DocumentStatus.APPROVED,
                workflow_status=WorkflowInstanceStatus.COMPLETED,
            )
            return

        instance.current_state = next_state
        instance.version += 1
        await self._create_stage_tasks(
            instance=instance,
            template=template,
            actor_id=actor_id,
            document_title=document_title,
        )

    async def _finish_workflow(
        self,
        instance: WorkflowInstanceModel,
        *,
        document_id: UUID,
        document_status: DocumentStatus,
        workflow_status: WorkflowInstanceStatus,
    ) -> None:
        document = await self.uow.documents.get(document_id)
        if document is None:
            raise NotFoundError("Document not found")
        document.status = document_status
        document.version += 1
        instance.status = workflow_status
        instance.version += 1

    async def _cancel_open_stage_tasks(self, instance: WorkflowInstanceModel) -> None:
        open_tasks = await self.uow.tasks.list_open_for_workflow_state(
            instance.id,
            instance.current_state,
        )
        for task in open_tasks:
            task.status = TaskStatus.CANCELLED
            task.version += 1

    async def _create_stage_tasks(
        self,
        *,
        instance: WorkflowInstanceModel,
        template: WorkflowTemplateModel,
        actor_id: UUID,
        document_title: str,
    ) -> None:
        stage = self._find_stage(template.definition, instance.current_state)
        assignee_ids = self._stage_assignee_ids(stage, instance.context)
        if not assignee_ids:
            return

        sla_hours = int(stage.get("sla_hours", 24))
        due_at = datetime.now(tz=UTC) + timedelta(hours=sla_hours)
        title = str(stage.get("title", f"Approve document: {document_title}"))
        for assignee_id in assignee_ids:
            task = TaskModel(
                title=title,
                description=str(stage.get("description", "")) or None,
                document_id=instance.document_id,
                workflow_instance_id=instance.id,
                workflow_state=instance.current_state,
                assignee_id=assignee_id,
                status=TaskStatus.TODO,
                priority=str(stage.get("priority", "normal")),
                due_at=due_at,
                checklist=list(stage.get("checklist", [])),
            )
            await self.uow.tasks.add(task)
            await self.notifications.create_in_app(
                recipient_id=assignee_id,
                subject="Approval required",
                payload={
                    "task_id": str(task.id),
                    "document_id": str(instance.document_id),
                    "workflow_instance_id": str(instance.id),
                    "workflow_state": instance.current_state,
                },
            )
            await self.audit.record(
                actor_id=actor_id,
                action="workflow.task.create",
                entity_type="task",
                entity_id=task.id,
                new_value={
                    "workflow_instance_id": str(instance.id),
                    "workflow_state": instance.current_state,
                    "assignee_id": str(assignee_id),
                },
            )

    def _find_stage(
        self,
        definition: dict[str, object],
        state: str,
    ) -> dict[str, object]:
        stages = definition.get("stages", [])
        if not isinstance(stages, list):
            return {}
        for stage in stages:
            if isinstance(stage, dict) and stage.get("key") == state:
                return stage
        return {}

    def _stage_assignee_ids(
        self,
        stage: dict[str, object],
        context: dict[str, object],
    ) -> list[UUID]:
        raw_assignees = stage.get("assignee_ids", [])
        if not raw_assignees and isinstance(stage.get("assignee_context_key"), str):
            raw_assignees = context.get(str(stage["assignee_context_key"]), [])
        if not isinstance(raw_assignees, list):
            return []
        return [UUID(str(value)) for value in raw_assignees]

    def _find_next_state(
        self,
        definition: dict[str, object],
        current_state: str,
        action: str,
    ) -> str | None:
        transitions = definition.get("transitions", [])
        if not isinstance(transitions, list):
            return None
        for transition in transitions:
            if not isinstance(transition, dict):
                continue
            if transition.get("from") == current_state and transition.get("action") == action:
                return str(transition["to"])
        return None
