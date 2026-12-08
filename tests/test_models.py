# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, drafting code structure); reviewed, edited and tested by Usman Sajid.
# Tests for the Acco-Duties service layer.
# Every test uses a temporary JSON file (pytest's tmp_path), so real data is never touched.
from datetime import date

import pytest

from tracker.storage.json_store import JsonStore
from tracker.storage.repository import Repository
from tracker.models.resident import Resident
from tracker.models.accommodation import Accommodation
from tracker.models.floor import Floor
from tracker.models.room import Room
from tracker.models.facility import Facility
from tracker.models.repair import Repair
from tracker.models.cleaning_duty import CleaningDuty
from tracker.models.enums import FacilityType, Priority, RepairStatus
from tracker.services.resident_service import ResidentService
from tracker.services.property_service import PropertyService
from tracker.services.repair_service import RepairService
from tracker.services.rota_service import RotaService, MAX_WEEKS
from tracker.utils.exceptions import ValidationError
from tracker.utils.queue import Queue


@pytest.fixture
def store(tmp_path):
    return JsonStore(str(tmp_path / "test.json"))


@pytest.fixture
def repos(store):
    return {
        "resident": Repository(store, "resident", Resident),
        "accommodation": Repository(store, "accommodation", Accommodation),
        "floor": Repository(store, "floor", Floor),
        "room": Repository(store, "room", Room),
        "facility": Repository(store, "facility", Facility),
        "repair": Repository(store, "repair", Repair),
        "duty": Repository(store, "cleaning_duty", CleaningDuty),
    }


@pytest.fixture
def residents(repos):
    return ResidentService(repos["resident"])


@pytest.fixture
def property_service(repos):
    return PropertyService(repos["accommodation"], repos["floor"], repos["room"], repos["facility"])


@pytest.fixture
def repairs(repos):
    return RepairService(repos["repair"], repos["resident"])


@pytest.fixture
def rotas(repos):
    return RotaService(repos["duty"], repos["facility"], repos["resident"])


# ---------- residents ----------

def test_blank_name_is_rejected(residents):
    with pytest.raises(ValidationError):
        residents.create_resident("   ", "ali@keele.ac.uk", "0751")
    assert len(residents.list_residents()) == 0


def test_duplicate_email_is_rejected_whatever_the_case(residents):
    residents.create_resident("Ali", "ali@keele.ac.uk", "0751")
    with pytest.raises(ValidationError):
        residents.create_resident("Sara", "ALI@keele.ac.uk", "0752")
    assert len(residents.list_residents()) == 1


def test_edit_with_blank_fields_keeps_old_values(residents):
    ali = residents.create_resident("Ali", "ali@keele.ac.uk", "0751")
    residents.update_resident(ali.resident_id, "", "", "0999")
    updated = residents.get_resident_by_id(ali.resident_id)
    assert updated.name == "Ali"
    assert updated.email == "ali@keele.ac.uk"
    assert updated.phone == "0999"


# ---------- property ----------

def test_duplicate_floor_number_is_rejected(property_service):
    hall = property_service.add_accommodation("Barnes", "Keele")
    property_service.add_floor(hall.accommodation_id, 1)
    with pytest.raises(ValidationError):
        property_service.add_floor(hall.accommodation_id, 1)


def test_room_number_is_saved_in_capitals(property_service):
    hall = property_service.add_accommodation("Barnes", "Keele")
    floor = property_service.add_floor(hall.accommodation_id, 1)
    room = property_service.add_room(floor.floor_id, "1a")
    assert room.room_number == "1A"


# ---------- repairs ----------

def test_repairs_are_sorted_by_priority_then_oldest_first(residents, repairs, repos):
    ali = residents.create_resident("Ali", "ali@keele.ac.uk", "0751")
    repairs.report_repair(ali.resident_id, "Kitchen", "Bulb out", Priority.LOW)
    repairs.report_repair(ali.resident_id, "Bathroom", "Leak", Priority.HIGH)
    repairs.report_repair(ali.resident_id, "Door", "Sticks", Priority.MEDIUM)
    repairs.report_repair(ali.resident_id, "Heater", "Broken", Priority.HIGH)
    # make the "Heater" repair older than the "Leak" one
    heater = repos["repair"].get(4)
    heater.reported_on = date(2026, 12, 1)
    repos["repair"].update(heater)

    order = []
    for repair in repairs.list_repairs():
        order.append(repair.description)
    assert order == ["Broken", "Leak", "Sticks", "Bulb out"]


def test_blank_location_is_rejected(residents, repairs):
    ali = residents.create_resident("Ali", "ali@keele.ac.uk", "0751")
    with pytest.raises(ValidationError):
        repairs.report_repair(ali.resident_id, "  ", "Leak", Priority.HIGH)


def test_resolved_repair_cannot_change(residents, repairs):
    ali = residents.create_resident("Ali", "ali@keele.ac.uk", "0751")
    repair = repairs.report_repair(ali.resident_id, "Bathroom", "Leak", Priority.HIGH)
    repairs.update_status(repair.repair_id, RepairStatus.RESOLVED)
    with pytest.raises(ValidationError):
        repairs.update_status(repair.repair_id, RepairStatus.OPEN)


# ---------- rotas and the queue ----------

def make_kitchen_and_three_residents(residents, repos):
    for name in ["Ali", "Sara", "Omar"]:
        residents.create_resident(name, name.lower() + "@keele.ac.uk", "")
    return repos["facility"].add(Facility(1, FacilityType.KITCHEN, "Kitchen A"))


def test_rota_takes_turns_in_order(residents, rotas, repos):
    kitchen = make_kitchen_and_three_residents(residents, repos)
    duties = rotas.generate_rota(kitchen.facility_id, 5)

    turns = []
    for duty in duties:
        turns.append(duty.resident_id)
    assert turns == [1, 2, 3, 1, 2]
    assert duties[0].week_start.weekday() == 0  # starts on a Monday
    assert (duties[1].week_start - duties[0].week_start).days == 7


def test_rota_weeks_must_be_within_the_limit(residents, rotas, repos):
    kitchen = make_kitchen_and_three_residents(residents, repos)
    with pytest.raises(ValidationError):
        rotas.generate_rota(kitchen.facility_id, 0)
    with pytest.raises(ValidationError):
        rotas.generate_rota(kitchen.facility_id, MAX_WEEKS + 1)
    # the limit itself is allowed
    assert len(rotas.generate_rota(kitchen.facility_id, MAX_WEEKS)) == MAX_WEEKS


def test_second_rota_on_same_facility_is_rejected(residents, rotas, repos):
    kitchen = make_kitchen_and_three_residents(residents, repos)
    rotas.generate_rota(kitchen.facility_id, 2)
    with pytest.raises(ValidationError):
        rotas.generate_rota(kitchen.facility_id, 2)


def test_queue_is_first_in_first_out():
    queue = Queue()
    queue.enqueue("Ali")
    queue.enqueue("Sara")
    assert queue.dequeue() == "Ali"
    assert queue.size() == 1
    queue.dequeue()
    assert queue.is_empty()
    with pytest.raises(IndexError):
        queue.dequeue()


# ---------- storage ----------

def test_data_survives_reload_and_ids_are_not_reused(tmp_path):
    path = str(tmp_path / "test.json")
    repo = Repository(JsonStore(path), "resident", Resident)
    repo.add(Resident("Ali", "ali@keele.ac.uk", "0751"))
    repo.add(Resident("Sara", "sara@keele.ac.uk", "0752"))
    repo.remove(2)

    reloaded = Repository(JsonStore(path), "resident", Resident)
    assert reloaded.get(1).name == "Ali"
    assert reloaded.get(2) is None
    new = reloaded.add(Resident("Omar", "omar@keele.ac.uk", ""))
    assert new.resident_id == 3