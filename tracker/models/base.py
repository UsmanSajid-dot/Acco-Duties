# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
"""
Base models for the tracker application.
"""
from dataclasses import fields
from datetime import date
from enum import Enum
class BaseModel:
    """Base model for all tracker models."""
    special_fields = {}
    def to_dict(self):
        #Logic for converting the model into a dictionary

        result = {}
        for field in fields(self):
            value = getattr(self, field.name)
            if isinstance(value, Enum):
                result[field.name] = value.value
            elif isinstance(value, date):
                result[field.name] = value.isoformat()
            else:
                result[field.name] = value
        return result

    @classmethod
    def from_dict(cls, data):
        #Logic for converting a dictionary into a model

        result = {}
        for key, value in data.items():
            if value is None:
                result[key] = None
            elif key in cls.special_fields:
                result[key] = cls.special_fields[key](value)
            else:
                result[key] = value 
        return cls(**result)
    