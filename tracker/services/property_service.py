# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.utils.exceptions import ValidationError
from tracker.models.accommodation import Accommodation
from tracker.models.floor import Floor
from tracker.models.room import Room
from tracker.models.facility import Facility
from tracker.models.enums import FacilityType


class PropertyService:
    """Business rules for accommodations, floors, rooms and facilities."""

    def __init__(self, accommodations, floors, rooms, facilities):
        self.accommodations = accommodations
        self.floors = floors
        self.rooms = rooms
        self.facilities = facilities

    """ACCOMMODATION"""

    def add_accommodation(self, name, address):
        name, address = name.strip(), address.strip()
        if not name:
            raise ValidationError("Name is required.")
        if not address:
            raise ValidationError("Address is required.")
        for existing in self.accommodations.list_all():
            if existing.name.lower() == name.lower():
                raise ValidationError(f"You already have an accommodation called {name}.")
        return self.accommodations.add(Accommodation(name=name, address=address))

    def list_accommodations(self):
        return self.accommodations.list_all()

    def get_accommodation(self, accommodation_id):
        accommodation = self.accommodations.get(accommodation_id)
        if accommodation is None:
            raise ValidationError(f"No accommodation with ID {accommodation_id}.")
        return accommodation

    '''FLOOR'''

    def add_floor(self, accommodation_id, floor_number, name=""):
        """P2: floor number unique within the accommodation."""
        self.get_accommodation(accommodation_id)
        if self.floors.find(accommodation_id=accommodation_id, floor_number=floor_number):
            raise ValidationError(f"Floor {floor_number} already exists.")
        name = name.strip() or f"Floor {floor_number}"
        return self.floors.add(Floor(accommodation_id=accommodation_id,
                                     floor_number=floor_number, name=name))

    def floors_in(self, accommodation_id):
        return sorted(self.floors.find(accommodation_id=accommodation_id),
                      key=lambda f: f.floor_number)

    def get_floor(self, floor_id):
        floor = self.floors.get(floor_id)
        if floor is None:
            raise ValidationError(f"No floor with ID {floor_id}.")
        return floor

    

    def add_room(self, floor_id, room_number, has_ensuite=False):
        floor = self.get_floor(floor_id)
        room_number = room_number.strip().upper()
        if not room_number:
            raise ValidationError("Room number is required.")
        for other_floor in self.floors.find(accommodation_id=floor.accommodation_id):
            for room in self.rooms.find(floor_id=other_floor.floor_id):
                if room.room_number == room_number:
                    raise ValidationError(f"Room {room_number} already exists.")
        return self.rooms.add(Room(floor_id=floor_id, room_number=room_number,
                                   has_ensuite=has_ensuite))

    def rooms_on(self, floor_id):
        return self.rooms.find(floor_id=floor_id)

    '''FACILITY'''

    def add_facility(self, floor_id, facility_type, name):
        floor = self.get_floor(floor_id)
        if not isinstance(facility_type, FacilityType):
            raise ValidationError("Facility type must be Kitchen or Bathroom.")
        name = name.strip()
        if not name:
            raise ValidationError("Name is required.")
        for existing in self.facilities.find(floor_id=floor_id):
            if existing.name.lower() == name.lower():
                raise ValidationError(f"{floor.name} already has {name}.")
        return self.facilities.add(Facility(floor_id=floor_id,
                                            facility_type=facility_type, name=name))

    def facilities_on(self, floor_id):
        return self.facilities.find(floor_id=floor_id)