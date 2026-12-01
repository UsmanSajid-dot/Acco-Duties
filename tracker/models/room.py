from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Room(BaseModel):
    """Model representing a room in a floor."""
  
    name: str
    floor_id: int
    room_number: str
    has_ensuite: bool
    room_id: int | None = None