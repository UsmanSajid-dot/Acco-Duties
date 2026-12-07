from dataclasses import dataclass
from datetime import date

from tracker.models.base import BaseModel
from tracker.models.enums import CleaningDutyStatus

@dataclass
class CleaningDuty(BaseModel):
    facility_id: int
    resident_id: int
    week_start: date
    cleaning_duty_id: int | None = None

    special_fields = {"week_start": date.fromisoformat}