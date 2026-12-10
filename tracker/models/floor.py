# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Floor(BaseModel):
    """Model representing a floor in an accommodation."""
  
    accommodation_id: int
    floor_number: int
    name: str
    floor_id: int | None = None