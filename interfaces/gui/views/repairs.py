# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.

from tkinter import ttk, messagebox
from interfaces.gui.helpers import make_tree, resort
from tracker.models.enums import RepairStatus
from tracker.utils.exceptions import ValidationError

COLUMNS = [("id", "ID", 40), ("priority", "Priority", 70), ("status", "Status", 90),
           ("location", "Location", 110), ("description", "Description", 200),
           ("reported_by", "Reported by", 110), ("date", "Date", 90)]


class RepairsView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent, padding=10)
        self.services = services
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        title = ttk.Label(self, text="Repairs (most urgent first)", font=("Helvetica", 14, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        self.tree = make_tree(body, COLUMNS)
        self.tree.pack(side="left", fill="both", expand=True)

        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")

        ttk.Label(form, text="New status").grid(row=0, column=0, sticky="w", pady=4)
        self.status_box = ttk.Combobox(form, state="readonly", width=16,
                                       values=["Open", "In progress", "Resolved"])
        self.status_box.current(1)
        self.status_box.grid(row=0, column=1, pady=4)

        ttk.Button(form, text="Update selected repair", command=self.update_status).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Button(form, text="Refresh", command=self.refresh).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        # list_repairs() is already sorted by the insertion sort in RepairService
        for repair in self.services.repair.list_repairs():
            resident = self.services.resident.get_resident_by_id(repair.resident_id)
            if resident is None:
                reported_by = "(removed)"
            else:
                reported_by = resident.name
            values = (repair.repair_id, repair.priority.value, repair.status.value,
                      repair.location, repair.description, reported_by, repair.reported_on)
            self.tree.insert("", "end", iid=repair.repair_id, values=values)
        resort(self.tree)

    def update_status(self):
        selection = self.tree.selection()
        if len(selection) == 0:
            messagebox.showwarning("No repair selected", "Select a repair in the table first.")
            return
        repair_id = int(selection[0])

        choice = self.status_box.get()
        if choice == "Open":
            new_status = RepairStatus.OPEN
        elif choice == "In progress":
            new_status = RepairStatus.IN_PROGRESS
        else:
            new_status = RepairStatus.RESOLVED

        try:
            self.services.repair.update_status(repair_id, new_status)
        except ValidationError as error:
            messagebox.showerror("Could not update repair", str(error))
            return
        messagebox.showinfo("Updated", f"Repair {repair_id} is now {choice.lower()}.")
        self.refresh()