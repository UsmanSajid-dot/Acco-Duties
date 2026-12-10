# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from dataclasses import dataclass
from datetime import date, datetime

from tracker.models.base import BaseModel
from tracker.models.enums import CleaningDutyStatus


@dataclass
class CleaningDuty(BaseModel):
    """One week of cleaning one facility, given to one resident."""

    facility_id: int
    resident_id: int
    week_start: date
    status: CleaningDutyStatus = CleaningDutyStatus.PENDING
    completed_at: datetime | None = None   # when the resident recorded it as done
    verified_at: datetime | None = None    # when the admin verified it
    cleaning_duty_id: int | None = None

    special_fields = {
        "week_start": date.fromisoformat,
        "status": CleaningDutyStatus,
        "completed_at": datetime.fromisoformat,
        "verified_at": datetime.fromisoformat,
    }

    def completed_text(self):
        """The recorded time as short text for tables, or '-' if not recorded."""
        if self.completed_at is None:
            return "-"
        return self.completed_at.strftime("%d %b %Y %H:%M")