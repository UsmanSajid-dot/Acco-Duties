from tracker.models.base import BaseModel
from dataclasses import dataclass

@dataclass
class Accommodation(BaseModel):
    """Model representing an accommodation."""
  
    name: str
    address: str
    accommodation_id: int | None = None