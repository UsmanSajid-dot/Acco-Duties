# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.utils.exceptions import ValidationError
from tracker.models.enums import FacilityType
from interfaces.cli.helpers import (
    header, menu, ask, ask_int, confirm, table,
    success, error, info,
)

def choose_accommodation(services):
    """Return the accommodation to work on, or None."""
    accommodations = services.property.list_accommodations()
    if not accommodations:
        info("No accommodations yet. Add one under Accommodations first.")
        return None
    if len(accommodations) == 1:
        return accommodations[0]

    options = {str(i + 1): acc.name for i, acc in enumerate(accommodations)}
    options["0"] = "Back"
    while True:
        header("Admin", "Choose accommodation")
        choice = menu(options)
        if choice == "0":
            return None
        if choice in options:
            return accommodations[int(choice) - 1]
        error("Invalid choice. Please try again.")


def choose_floor(services, accommodation):
    """Return a floor in this accommodation, or None."""
    floors = services.property.floors_in(accommodation.accommodation_id)
    if not floors:
        info("No floors yet. Add a floor first.")
        return None

    options = {str(i + 1): floor.name for i, floor in enumerate(floors)}
    options["0"] = "Back"
    while True:
        header("Admin", accommodation.name, "Choose floor")
        choice = menu(options)
        if choice == "0":
            return None
        if choice in options:
            return floors[int(choice) - 1]
        error("Invalid choice. Please try again.")

def accommodations_menu(services):
    while True:
        header("Admin", "Accommodations")
        choice = menu({
            "1": "Show accommodations",
            "2": "Add accommodation",
            "0": "Back",
        })
        if choice == "1":
            show_accommodations(services)
        elif choice == "2":
            create_accommodation(services)
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def show_accommodations(services):
    accommodations = services.property.list_accommodations()
    table(["ID", "Name", "Address", "Floors"],
          [[a.accommodation_id, a.name, a.address,
            len(services.property.floors_in(a.accommodation_id))]
           for a in accommodations])


def create_accommodation(services):
    header("Admin", "Accommodations", "Add")
    name = ask("Name")
    address = ask("Address")
    try:
        accommodation = services.property.add_accommodation(name, address)
        success(f"Added {accommodation.name} (ID {accommodation.accommodation_id}).")
    except ValidationError as e:
        error(str(e))

def building_menu(services, accommodation):
    while True:
        header("Admin", accommodation.name, "Building")
        choice = menu({
            "1": "View building",
            "2": "Add floor",
            "3": "Add room",
            "4": "Add facility",
            "0": "Back",
        })
        if choice == "1":
            show_floors(services, accommodation)
        elif choice == "2":
            create_floor(services, accommodation)
        elif choice == "3":
            floor = choose_floor(services, accommodation)
            if floor:
                create_room(services, floor)
        elif choice == "4":
            floor = choose_floor(services, accommodation)
            if floor:
                create_facility(services, floor)
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def show_floors(services, accommodation):
    header("Admin", accommodation.name, "View building")
    floors = services.property.floors_in(accommodation.accommodation_id)
    if not floors:
        info("No floors yet.")
        return
    for floor in floors:
        print(f"  ▸ {floor.name}")
        rooms = services.property.rooms_on(floor.floor_id)
        facilities = services.property.facilities_on(floor.floor_id)
        if not rooms and not facilities:
            print("      (empty)")
        for room in rooms:
            ensuite = "  en-suite" if room.has_ensuite else ""
            print(f"      Room {room.room_number}{ensuite}")
        for fac in facilities:
            print(f"      {fac.facility_type.value.title()}: {fac.name}")
    print()


def create_floor(services, accommodation):
    header("Admin", accommodation.name, "Add floor")
    floor_number = ask_int("Floor number")
    name = ask(f"Name (Enter for \"Floor {floor_number}\")")
    try:
        floor = services.property.add_floor(accommodation.accommodation_id, floor_number, name)
        success(f"Added {floor.name} (ID {floor.floor_id}).")
    except ValidationError as e:
        error(str(e))


def create_room(services, floor):
    header("Admin", floor.name, "Add room")
    room_number = ask("Room number")
    has_ensuite = confirm("En-suite?")
    try:
        room = services.property.add_room(floor.floor_id, room_number, has_ensuite)
        success(f"Added room {room.room_number} to {floor.name}.")
    except ValidationError as e:
        error(str(e))


def create_facility(services, floor):
    header("Admin", floor.name, "Add facility")
    types = {"1": FacilityType.KITCHEN, "2": FacilityType.BATHROOM}
    choice = menu({"1": "Kitchen", "2": "Bathroom", "0": "Back"})
    if choice not in types:
        return
    name = ask("Name")
    try:
        facility = services.property.add_facility(floor.floor_id, types[choice], name)
        success(f"Added {facility.facility_type.value.title()} '{facility.name}' to {floor.name}.")
    except ValidationError as e:
        error(str(e))