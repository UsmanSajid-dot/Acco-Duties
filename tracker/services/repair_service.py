from datetime import date

from tracker.models.repair import Repair
from tracker.models.enums import Priority, RepairStatus
from tracker.utils.exceptions import ValidationError

# lower number = more urgent
PRIORITY_RANK = {Priority.HIGH: 1, Priority.MEDIUM: 2, Priority.LOW: 3}


class RepairService:
    def __init__(self, repairs, residents):
        self.repairs = repairs
        self.residents = residents

    def report_repair(self, resident_id, location, description, priority):
        if self.residents.get(resident_id) is None:
            raise ValidationError(f"No resident with ID {resident_id}.")

        location = location.strip()
        description = description.strip()
        if location == "":
            raise ValidationError("Location is required.")
        if description == "":
            raise ValidationError("Description is required.")
        if priority not in PRIORITY_RANK:
            raise ValidationError("Priority must be High, Medium or Low.")

        repair = Repair(resident_id=resident_id, location=location,
                        description=description, priority=priority,
                        status=RepairStatus.OPEN, reported_on=date.today())
        return self.repairs.add(repair)

    def get_repair(self, repair_id):
        repair = self.repairs.get(repair_id)
        if repair is None:
            raise ValidationError(f"No repair with ID {repair_id}.")
        return repair

    def list_repairs(self):
        return self.sort_by_priority(self.repairs.list_all())

    def repairs_for_resident(self, resident_id):
        return self.sort_by_priority(self.repairs.find(resident_id=resident_id))

    def update_status(self, repair_id, new_status):
        repair = self.get_repair(repair_id)
        if repair.status == RepairStatus.RESOLVED:
            raise ValidationError("This repair is resolved and can't be changed.")
        if repair.status == new_status:
            raise ValidationError("This repair already has that status.")
        repair.status = new_status
        return self.repairs.update(repair)

    # Sorting
    

    def comes_before(self, a, b):
        # more urgent first; if the same priority, the older one first
        if PRIORITY_RANK[a.priority] != PRIORITY_RANK[b.priority]:
            return PRIORITY_RANK[a.priority] < PRIORITY_RANK[b.priority]
        return a.reported_on < b.reported_on

    def sort_by_priority(self, repairs):
        # insertion sort
        result = list(repairs)
        for i in range(1, len(result)):
            current = result[i]
            j = i - 1
            while j >= 0 and self.comes_before(current, result[j]):
                result[j + 1] = result[j]
                j = j - 1
            result[j + 1] = current
        return result