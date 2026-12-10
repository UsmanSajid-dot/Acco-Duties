# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
# Acco-Duties: the resident's own screen (GUI)
import tkinter as tk
from tkinter import ttk, messagebox

from interfaces.gui.helpers import make_tree, resort
from tracker.models.enums import Priority
from tracker.utils.exceptions import ValidationError

COLUMNS = [("id", "ID", 40), ("priority", "Priority", 70), ("status", "Status", 90),
           ("location", "Location", 120), ("description", "Description", 220),
           ("date", "Date", 90)]


class TenantRepairsView(ttk.Frame):
    def __init__(self, parent, services, resident):
        super().__init__(parent, padding=10)
        self.services = services
        self.resident = resident
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        details = f"{self.resident.name}   ·   {self.resident.email}   ·   {self.resident.phone}"
        ttk.Label(self, text=details).pack(anchor="w", pady=(0, 10))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        # Left: my repairs
        self.tree = make_tree(body, COLUMNS)
        self.tree.pack(side="left", fill="both", expand=True)

        # Right: report a new one
        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")

        ttk.Label(form, text="Report a repair", font=("Helvetica", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))

        ttk.Label(form, text="Location").grid(row=1, column=0, sticky="w", pady=4)
        self.location_entry = ttk.Entry(form, width=24)
        self.location_entry.grid(row=1, column=1, pady=4)

        ttk.Label(form, text="Problem").grid(row=2, column=0, sticky="w", pady=4)
        self.description_entry = ttk.Entry(form, width=24)
        self.description_entry.grid(row=2, column=1, pady=4)

        ttk.Label(form, text="Priority").grid(row=3, column=0, sticky="w", pady=4)
        self.priority_box = ttk.Combobox(form, state="readonly", width=22,
                                         values=["High", "Medium", "Low"])
        self.priority_box.current(1)
        self.priority_box.grid(row=3, column=1, pady=4)

        ttk.Button(form, text="Report", command=self.report).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(10, 0))

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for repair in self.services.repair.repairs_for_resident(self.resident.resident_id):
            values = (repair.repair_id, repair.priority.value, repair.status.value,
                      repair.location, repair.description, repair.reported_on)
            self.tree.insert("", "end", iid=repair.repair_id, values=values)
        resort(self.tree)
    def report(self):
        choice = self.priority_box.get()
        if choice == "High":
            priority = Priority.HIGH
        elif choice == "Medium":
            priority = Priority.MEDIUM
        else:
            priority = Priority.LOW

        try:
            repair = self.services.repair.report_repair(
                self.resident.resident_id, self.location_entry.get(),
                self.description_entry.get(), priority)
        except ValidationError as error:
            messagebox.showerror("Could not report repair", str(error))
            return
        messagebox.showinfo("Reported", f"Repair reported (ID {repair.repair_id}).")
        self.location_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.refresh()

        
class TenantDutiesView(ttk.Frame):
    def __init__(self, parent, services, resident):
        super().__init__(parent, padding=10)
        self.services = services
        self.resident = resident
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        ttk.Label(self, text="My cleaning duties", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        columns = [("id", "ID", 50), ("week", "Week starting", 110),
                   ("facility", "Facility", 220), ("status", "Status", 90), ("recorded", "Recorded at", 140)]
        
        self.tree = make_tree(body, columns)
        self.tree.pack(side="left", fill="both", expand=True)

        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")
        ttk.Button(form, text="Record selected as done", command=self.mark_done).pack(fill="x")

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for duty in self.services.rota.duties_for_resident(self.resident.resident_id):
            facility_name = self.services.rota.facility_name(duty.facility_id)
            values = (duty.cleaning_duty_id, duty.week_start, facility_name, duty.status.value,
                      duty.completed_text())            
            self.tree.insert("", "end", iid=duty.cleaning_duty_id, values=values)
        resort(self.tree)

    def mark_done(self):
        selection = self.tree.selection()
        if len(selection) == 0:
            messagebox.showwarning("No duty selected", "Select one of your duties first.")
            return
        try:
            self.services.rota.mark_done(int(selection[0]), self.resident.resident_id)
        except ValidationError as error:
            messagebox.showerror("Could not record duty", str(error))
            return
        messagebox.showinfo("Recorded", "Recorded as done. The admin will check it.")
        self.refresh()