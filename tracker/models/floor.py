from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Floor(BaseModel):
    """Model representing a floor in an accommodation."""
  
    name: str
    accommodation_id: int
    floor_number: int
    name: str
    floor_id: int | None = None