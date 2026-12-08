from tracker.utils.exceptions import ValidationError
from interfaces.cli.helpers import header, menu, ask_int, confirm, table, success, error, info


def rotas_menu(services):
    while True:
        header("Admin", "Cleaning rotas")
        choice = menu({
            "1": "Show a rota",
            "2": "Make a rota",
            "3": "Clear a rota",
            "0": "Back",
        })
        if choice == "1":
            show_rota(services)
        elif choice == "2":
            make_rota(services)
        elif choice == "3":
            clear_rota(services)
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def choose_facility(services):
    facilities = services.rota.all_facilities()
    if len(facilities) == 0:
        info("No facilities yet. Add a kitchen or bathroom in the building menu first.")
        return None

    rows = []
    for facility in facilities:
        rows.append([facility.facility_id, facility.name, facility.facility_type.value])
    table(["ID", "Facility", "Type"], rows)

    facility_id = ask_int("Facility ID (0 to cancel)")
    if facility_id == 0:
        return None
    return facility_id


def print_rota(services, duties):
    rows = []
    for duty in duties:
        resident = services.resident.get_resident_by_id(duty.resident_id)
        if resident is None:
            name = "(removed)"
        else:
            name = resident.name
        rows.append([duty.week_start, name])
    table(["Week starting", "Resident"], rows)


def show_rota(services):
    header("Admin", "Cleaning rotas", "Show")
    facility_id = choose_facility(services)
    if facility_id is None:
        return
    duties = services.rota.rota_for_facility(facility_id)
    if len(duties) == 0:
        info("No rota for this facility yet.")
        return
    print_rota(services, duties)


def make_rota(services):
    header("Admin", "Cleaning rotas", "Make")
    facility_id = choose_facility(services)
    if facility_id is None:
        return
    weeks = ask_int("How many weeks? (1-16)")
    try:
        duties = services.rota.generate_rota(facility_id, weeks)
    except ValidationError as e:
        error(str(e))
        return
    success(f"Rota made for {len(duties)} weeks.")
    print_rota(services, duties)


def clear_rota(services):
    header("Admin", "Cleaning rotas", "Clear")
    facility_id = choose_facility(services)
    if facility_id is None:
        return
    if not confirm("Clear the whole rota for this facility?"):
        info("Nothing cleared.")
        return
    try:
        count = services.rota.clear_rota(facility_id)
        success(f"Rota cleared ({count} weeks removed).")
    except ValidationError as e:
        error(str(e))