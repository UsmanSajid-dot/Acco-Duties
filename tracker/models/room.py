# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Room(BaseModel):
    """Model representing a room in a floor."""
  
    floor_id: int
    room_number: str
    has_ensuite: bool
    room_id: int | None = None