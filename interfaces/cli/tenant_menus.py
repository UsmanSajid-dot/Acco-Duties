from interfaces.cli.helpers import (
    header, menu, ask, ask_int, confirm, table,
    success, error, warning, info,
)
from tracker.models.enums import Priority
from tracker.utils.exceptions import ValidationError

def run_tenant(services):
    resident = login(services)
    if resident is None:
        return
    while True:
        header("Tenant", "Main Menu")
        choice = menu({
            "1": "My details",
            "2": "My cleaning duties",
            "3": "My fridge slot",
            "4": "Report a repair",
            "5": "My repairs",
            "0": "Log out",
        })
        if choice == "1":
            print("My details selected.")
            # Add logic for this option
            show_my_details(resident)
        elif choice == "2":
            print("My cleaning duties selected.")
            # Add logic for this option
            show_my_duties(services, resident)
        elif choice == "3":
            print("My fridge slot selected.")
            # Add logic for this option
        elif choice == "4":
            print("Report a repair selected.")
            # Add logic for this option
            report_repair(services, resident)
        elif choice == "5":
            print("My repairs selected.")
            # Add logic for this option
            show_my_repairs(services, resident)
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

def login(services):
    # Doing without authentication. Select Resident from list for now...
    header("Tenant", "Login")
    residents = services.resident.list_residents()
    if not residents:
        info("No residents yet. Please assk the admin to add your details to the list.")
        return None

    rows =[]
    for resident in residents:
        rows.append([resident.resident_id, resident.name, resident.email, resident.phone])
    table(["ID", "Name", "Email", "Phone"], rows)

    resident_id = ask_int("Enter your Resident ID (0 to cancel)")
    if resident_id == 0:
        return None
    resident = services.resident.get_resident_by_id(resident_id)
    if resident is None:
        error(f"No resident with ID {resident_id}.")
        return None
    return resident 

def show_my_details(resident):
    header("Tenant", "My Details")
    table(["ID", "Name", "Email", "Phone"],
          [[resident.resident_id, resident.name, resident.email, resident.phone]])

def report_repair(services, resident):
    header("Tenant", "Report a Repair")
    location = ask("Where is the problem? (e.g., Kitchen, Bathroom, Room etc.)")
    description = ask("Describe the problem")
    priority_choice = menu({"1": "High", "2": "Medium", "3": "Low"})
    if priority_choice == "1":
        priority = Priority.HIGH
    elif priority_choice == "2":
        priority = Priority.MEDIUM
    elif priority_choice == "3":
        priority = Priority.LOW
    else:
        error("Invalid choice. Repair not reported.")
        return

    try:
        repair = services.repair.report_repair(resident.resident_id, location, description, priority)
        success(f"Repair reported with ID {repair.repair_id}.")
    except ValidationError as e:
        error(str(e))

def show_my_repairs(services, resident):
    header("Tenant", "My Repairs")
    repairs = services.repair.repairs_for_resident(resident.resident_id)
    if not repairs:
        info("You have not reported any repairs yet.")
        return

    rows = []
    for repair in repairs:
        rows.append([repair.repair_id, repair.priority.value, repair.status.value,
                     repair.location, repair.description, repair.reported_on])
    table(["ID", "Priority", "Status", "Location", "Description", "Reported On"], rows)

def show_my_duties(services, resident):
    header("Tenant", "My Cleaning Duties")
    duties = services.rota.duties_for_resident(resident.resident_id)
    if not duties:
        info("You have no cleaning duties assigned.")
        return

    rows = []
    for duty in duties:
        rows.append([duty.week_start, services.rota.facility_name(duty.facility_id)])
    table(["Week starting", "Facility"], rows)