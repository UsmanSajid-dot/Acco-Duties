from dataclasses import dataclass
from datetime import date

from tracker.models.base import BaseModel
from tracker.models.enums import Priority, RepairStatus


@dataclass
class Repair(BaseModel):
    """A repair reported by a resident."""

    resident_id: int
    location: str
    description: str
    priority: Priority
    status: RepairStatus
    reported_on: date
    repair_id: int | None = None

    special_fields = {
        "priority": Priority,
        "status": RepairStatus,
        "reported_on": date.fromisoformat,
    }