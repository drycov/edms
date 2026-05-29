from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WorkflowTransition:
    from_state: str
    to_state: str
    action: str
    condition: str | None = None


class WorkflowEngine:
    """Small state-machine core; template definitions can later move to BPMN/DMN."""

    def next_state(
        self,
        definition: dict[str, object],
        current_state: str,
        action: str,
        context: dict[str, object],
    ) -> str:
        transitions = definition.get("transitions", [])
        if not isinstance(transitions, list):
            raise ValueError("Workflow definition transitions must be a list")

        for item in transitions:
            if not isinstance(item, dict):
                continue
            if item.get("from") == current_state and item.get("action") == action:
                return str(item["to"])
        raise ValueError(f"No transition from {current_state!r} for action {action!r}")

