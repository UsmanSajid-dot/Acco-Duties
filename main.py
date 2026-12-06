from interfaces.cli.app import run
from tracker.storage.json_store import JsonStore
from tracker.storage.repository import Repository
from tracker.models.resident import Resident
from tracker.models.accommodation import Accommodation
from tracker.models.floor import Floor
from tracker.models.room import Room
from tracker.models.facility import Facility
from tracker.services.container import Services
from tracker.services.resident_service import ResidentService
from tracker.services.property_service import PropertyService
import sys

if __name__ == "__main__":
    store = JsonStore("data/accommodation.json")
    resident_repo = Repository(store, "resident", Resident)
    resident_service = ResidentService(resident_repo)
    

    accommodation_repo = Repository(store, "accommodation", Accommodation)
    floor_repo = Repository(store, "floor", Floor)
    room_repo = Repository(store, "room", Room)
    facility_repo = Repository(store, "facility", Facility)
    property_service = PropertyService(accommodation_repo, floor_repo, room_repo, facility_repo)

    services = Services(resident=resident_service, property=property_service)

    if "--gui" in sys.argv:
        from interfaces.gui.app import run_gui
        run_gui(services)
    else:
        run(services)