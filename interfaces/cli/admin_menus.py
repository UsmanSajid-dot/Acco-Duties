# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.utils.exceptions import ValidationError
from interfaces.cli.admin_rotas import rotas_menu
from interfaces.cli.helpers import (
    header, menu, ask, ask_int, confirm, table,
    success, error, warning, info,
)
from interfaces.cli.admin_property import (
    accommodations_menu, building_menu, choose_accommodation, choose_floor
)
from interfaces.cli.admin_repairs import repairs_menu

def run_admin(services):
    """Admin main menu: one level above every area."""
    while True:
        header("Admin")
        choice = menu({
            "1": "Accommodations",
            "2": "Floors, rooms & facilities",
            "3": "Residents",
            "4": "Tenancies",
            "5": "Cleaning rotas",
            "6": "Fridge slots",
            "7": "Repairs",
            "8": "Dashboard",
            "0": "Log out",
        })
        if choice == "1":
            accommodations_menu(services)
        elif choice == "2":
            accommodation = choose_accommodation(services)
            if accommodation is not None:
                building_menu(services, accommodation)
        elif choice == "3":
            residents_menu(services)
        elif choice == "5":
            rotas_menu(services)
        elif choice == "7":
            repairs_menu(services)
        elif choice in ("4", "6", "8"):
            info("Coming soon.")
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def residents_menu(services):
    """Residents area: show, add, edit, delete."""
    while True:
        header("Admin", "Residents")
        choice = menu({
            "1": "Show residents",
            "2": "Add resident",
            "3": "Edit resident",
            "4": "Delete resident",
            "0": "Back",
        })
        if choice == "1":
            show_residents(services)
        elif choice == "2":
            add_resident(services)
        elif choice == "3":
            edit_resident(services)
        elif choice == "4":
            delete_resident(services)
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def show_residents(services):
    residents = services.resident.list_residents()
    table(["ID", "Name", "Email", "Phone"],
          [[r.resident_id, r.name, r.email, r.phone] for r in residents])


def add_resident(services):
    header("Admin", "Residents", "Add")
    name = ask("Name")
    email = ask("Email")
    phone = ask("Phone")
    try:
        resident = services.resident.create_resident(name, email, phone)
        success(f"Added {resident.name} (ID {resident.resident_id}).")
    except ValidationError as e:
        error(str(e))


def edit_resident(services):
    header("Admin", "Residents", "Edit")
    show_residents(services)
    resident_id = ask_int("Resident ID")
    resident = services.resident.get_resident_by_id(resident_id)
    if resident is None:
        error(f"No resident with ID {resident_id}.")
        return

    info("Press Enter to keep the current value.")
    name = ask(f"Name [{resident.name}]")
    email = ask(f"Email [{resident.email}]")
    phone = ask(f"Phone [{resident.phone}]")
    try:
        updated = services.resident.update_resident(resident_id, name, email, phone)
        success(f"Updated {updated.name}.")
    except ValidationError as e:
        error(str(e))


def delete_resident(services):
    header("Admin", "Residents", "Delete")
    show_residents(services)
    resident_id = ask_int("Resident ID")
    resident = services.resident.get_resident_by_id(resident_id)
    if resident is None:
        error(f"No resident with ID {resident_id}.")
        return

    warning(f"Delete {resident.name}? This can't be undone.")
    if not confirm("Confirm"):
        info("Cancelled.")
        return

    services.resident.delete_resident(resident_id)
    success(f"Deleted {resident.name}.")