# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Accommodation(BaseModel):
    """Model representing an accommodation."""
  
    name: str
    address: str
    accommodation_id: int | None = None