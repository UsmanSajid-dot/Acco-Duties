# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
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
from tracker.services.repair_service import RepairService
from tracker.services.rota_service import RotaService
from tracker.models.cleaning_duty import CleaningDuty
from tracker.models.repair import Repair
import sys

if __name__ == "__main__":
    store = JsonStore("data/accommodation.json") #use this for Live data production in app. creates new if not exist.
    #store = JsonStore("data/sample_large.json") #use for demonstration purposes, as it has more data to show the features
    
    resident_repo = Repository(store, "resident", Resident)
    resident_service = ResidentService(resident_repo)
    
    accommodation_repo = Repository(store, "accommodation", Accommodation)
    floor_repo = Repository(store, "floor", Floor)
    room_repo = Repository(store, "room", Room)
    facility_repo = Repository(store, "facility", Facility)
    property_service = PropertyService(accommodation_repo, floor_repo, room_repo, facility_repo)

    repair_repo = Repository(store, "repair", Repair)
    repair_service = RepairService(repair_repo,resident_repo)

    duty_repo = Repository(store, "cleaning_duty", CleaningDuty)
    rota_service = RotaService(duty_repo,facility_repo, resident_repo)
    
    services = Services(resident=resident_service, property=property_service, repair=repair_service, rota = rota_service)


    if "--gui" in sys.argv:
        from interfaces.gui.app import run_gui
        run_gui(services)
    else:
        run(services)