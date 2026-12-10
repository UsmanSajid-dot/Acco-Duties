# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from interfaces.cli.helpers import header, menu, ask, ask_int, table, success, error, info
from tracker.models.enums import Priority
from tracker.utils.exceptions import ValidationError


def run_tenant(services):
    resident = login(services)
    if resident is None:
        return
    while True:
        header("Tenant", resident.name)
        choice = menu({
            "1": "My details",
            "2": "My cleaning duties",
            "3": "Report a repair",
            "4": "My repairs",
            "0": "Log out",
        })
        if choice == "1":
            show_my_details(resident)
        elif choice == "2":
            show_my_duties(services, resident)
        elif choice == "3":
            report_repair(services, resident)
        elif choice == "4":
            show_my_repairs(services, resident)
        elif choice == "0":
            info("Logged out.")
            break
        else:
            error("Invalid choice. Please try again.")


def login(services):
    # no passwords yet: residents find themselves by name or resident ID
    header("Tenant", "Login")
    if len(services.resident.list_residents()) == 0:
        info("No residents yet. Please ask the admin to add your details first.")
        return None

    while True:
        text = ask("Search by your name or resident ID (0 to cancel)").strip()
        if text == "0":
            return None

        matches = services.resident.search_residents(text)
        if len(matches) == 0:
            error("No resident found. Try again.")
            continue

        if len(matches) == 1:
            resident = matches[0]
            success(f"Welcome, {resident.name}!")
            return resident

        # more than one match: show them and ask which one
        rows = []
        for resident in matches:
            rows.append([resident.resident_id, resident.name, resident.email])
        table(["ID", "Name", "Email"], rows)

        resident_id = ask_int("Your resident ID from this list (0 to search again)")
        if resident_id == 0:
            continue
        for resident in matches:
            if resident.resident_id == resident_id:
                success(f"Welcome, {resident.name}!")
                return resident
        error("That ID is not in the list.")


def show_my_details(resident):
    header("Tenant", "My details")
    table(["ID", "Name", "Email", "Phone"],
          [[resident.resident_id, resident.name, resident.email, resident.phone]])


def report_repair(services, resident):
    header("Tenant", "Report a repair")
    location = ask("Where is the problem? (e.g. Kitchen, Bathroom, Room 1A)")
    description = ask("Describe the problem")
    info("How urgent is it?")
    priority_choice = menu({"1": "High", "2": "Medium", "3": "Low", "0": "Cancel"})
    if priority_choice == "1":
        priority = Priority.HIGH
    elif priority_choice == "2":
        priority = Priority.MEDIUM
    elif priority_choice == "3":
        priority = Priority.LOW
    else:
        info("Repair not reported.")
        return

    try:
        repair = services.repair.report_repair(resident.resident_id, location, description, priority)
        success(f"Repair reported with ID {repair.repair_id}.")
    except ValidationError as e:
        error(str(e))


def show_my_repairs(services, resident):
    header("Tenant", "My repairs")
    repairs = services.repair.repairs_for_resident(resident.resident_id)
    if len(repairs) == 0:
        info("You have not reported any repairs yet.")
        return

    rows = []
    for repair in repairs:
        rows.append([repair.repair_id, repair.priority.value, repair.status.value,
                     repair.location, repair.description, repair.reported_on])
    table(["ID", "Priority", "Status", "Location", "Description", "Reported on"], rows)


def show_my_duties(services, resident):
    header("Tenant", "My cleaning duties")
    duties = services.rota.duties_for_resident(resident.resident_id)
    if len(duties) == 0:
        info("You have no cleaning duties yet.")
        return

    rows = []
    for duty in duties:
        rows.append([duty.cleaning_duty_id, duty.week_start,
                     services.rota.facility_name(duty.facility_id), duty.status.value,
                     duty.completed_text()])
    table(["ID", "Week starting", "Facility", "Status", "Recorded at"], rows)

    # let the resident record a duty as done
    duty_id = ask_int("Duty ID to record as done (0 to go back)")
    if duty_id == 0:
        return
    try:
        services.rota.mark_done(duty_id, resident.resident_id)
        success("Recorded as done. The admin will check it.")
    except ValidationError as e:
        error(str(e))