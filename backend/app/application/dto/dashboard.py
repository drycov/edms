from pydantic import BaseModel


class DashboardSummary(BaseModel):
    documents_total: int
    documents_on_approval: int
    documents_approved: int
    my_open_tasks: int
    my_overdue_tasks: int
    unread_notifications: int
    active_workflows: int

