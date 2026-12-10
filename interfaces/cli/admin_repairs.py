# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.models.enums import RepairStatus
from tracker.utils.exceptions import ValidationError
from interfaces.cli.helpers import (
    header, menu, ask_int, table, success, error, info
)


def repairs_menu(services):
    while True:
        header("Admin", "Repairs")
        choice = menu({
            "1": "Show repairs (most urgent first)",
            "2": "Update repair status",
            "0": "Back",
        })
        if choice == "1":
            show_repairs(services)
        elif choice == "2":
            update_repair_status(services)
        elif choice == "0":
            break
        else:
            error("Invalid choice. Please try again.")


def show_repairs(services):
    repairs = services.repair.list_repairs()  # already sorted, most urgent first
    if len(repairs) == 0:
        info("No repairs reported yet.")
        return

    rows = []
    for repair in repairs:
        resident = services.resident.get_resident_by_id(repair.resident_id)
        if resident is None:
            reported_by = "(removed)"
        else:
            reported_by = resident.name
        rows.append([repair.repair_id, repair.priority.value, repair.status.value,
                     repair.location, repair.description, reported_by, repair.reported_on])

    table(["ID", "Priority", "Status", "Location", "Description", "Reported by", "Date"], rows)


def update_repair_status(services):
    header("Admin", "Repairs", "Update status")
    show_repairs(services)

    repair_id = ask_int("Repair ID (0 to cancel)")
    if repair_id == 0:
        return

    choice = menu({"1": "Open", "2": "In progress", "3": "Resolved", "0": "Cancel"})
    if choice == "1":
        new_status = RepairStatus.OPEN
    elif choice == "2":
        new_status = RepairStatus.IN_PROGRESS
    elif choice == "3":
        new_status = RepairStatus.RESOLVED
    else:
        return

    try:
        repair = services.repair.update_status(repair_id, new_status)
        success(f"Repair {repair.repair_id} is now {repair.status.value}.")
    except ValidationError as e:
        error(str(e))