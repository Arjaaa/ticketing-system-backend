from pydantic import BaseModel


class StatusCount(BaseModel):
    status: str
    count: int


class PriorityCount(BaseModel):
    priority: str
    count: int


class DashboardSummary(BaseModel):
    total_tickets: int
    open_count: int
    assigned_count: int
    in_progress_count: int
    qa_count: int
    done_count: int
    by_status: list[StatusCount]
    by_priority: list[PriorityCount]