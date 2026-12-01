from tracker.models.base import BaseModel
from dataclasses import dataclass
from tracker.models.enums import FacilityType

@dataclass
class Facility(BaseModel):
    """Model representing a facility in an accommodation."""
  
    floor_id: int
    facility_type: FacilityType
    name: str
    facility_id: int | None = None

    special_fields = {"facility_type": FacilityType}