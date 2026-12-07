from interfaces.cli.helpers import (
    header, menu, ask, ask_int, confirm, table,
    success, error, warning, info,
)
def run_tenant(services):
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
            show_my_details(services)
        elif choice == "2":
            print("My cleaning duties selected.")
            # Add logic for this option
        elif choice == "3":
            print("My fridge slot selected.")
            # Add logic for this option
        elif choice == "4":
            print("Report a repair selected.")
            # Add logic for this option
            report_repair(services)
        elif choice == "5":
            print("My repairs selected.")
            # Add logic for this option
            show_my_repairs(services)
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

def report_repair(services):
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

