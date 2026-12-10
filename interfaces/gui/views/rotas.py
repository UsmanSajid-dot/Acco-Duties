# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
# Acco-Duties: admin Cleaning rotas tab (GUI)
from tkinter import ttk, messagebox

from interfaces.gui.helpers import make_tree, resort
from tracker.utils.exceptions import ValidationError

COLUMNS = [("id", "ID", 50), ("week", "Week starting", 110), ("resident", "Resident", 160),
           ("status", "Status", 90), ("recorded", "Recorded at", 140)]

class RotasView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent, padding=10)
        self.services = services
        self.facilities = []  # the list behind the facility dropdown
        self.create_widgets()
        self.load_facilities()

    def create_widgets(self):
        title = ttk.Label(self, text="Cleaning rotas", font=("Helvetica", 14, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Facility").pack(side="left")
        self.facility_box = ttk.Combobox(top, state="readonly", width=30)
        self.facility_box.pack(side="left", padx=8)
        self.facility_box.bind("<<ComboboxSelected>>", self.on_facility_chosen)

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        self.tree = make_tree(body, COLUMNS)
        self.tree.pack(side="left", fill="both", expand=True)

        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")

        ttk.Label(form, text="Weeks (1-16)").grid(row=0, column=0, sticky="w", pady=4)
        self.weeks_entry = ttk.Entry(form, width=10)
        self.weeks_entry.insert(0, "4")
        self.weeks_entry.grid(row=0, column=1, pady=4)

        ttk.Button(form, text="Make rota", command=self.make_rota).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Button(form, text="Clear rota", command=self.clear_rota).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Label(form, text="Selected duty", font=("Helvetica", 12, "bold")).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(18, 4))
        ttk.Button(form, text="Verify", command=self.verify).grid(
            row=4, column=0, columnspan=2, sticky="ew")
        ttk.Button(form, text="Send back", command=self.send_back).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def load_facilities(self):
        self.facilities = self.services.rota.all_facilities()
        names = []
        for facility in self.facilities:
            names.append(f"{facility.name} ({facility.facility_type.value})")
        self.facility_box["values"] = names
        if len(self.facilities) > 0:
            self.facility_box.current(0)
        self.refresh()

    def on_facility_chosen(self, event):
        self.refresh()

    def current_facility(self):
        index = self.facility_box.current()
        if index == -1:
            messagebox.showwarning("No facility", "Add a kitchen or bathroom in the Building tab first.")
            return None
        return self.facilities[index]

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        index = self.facility_box.current()
        if index == -1:
            return
        facility = self.facilities[index]
        for duty in self.services.rota.rota_for_facility(facility.facility_id):
            resident = self.services.resident.get_resident_by_id(duty.resident_id)
            if resident is None:
                name = "(removed)"
            else:
                name = resident.name
            values = (duty.cleaning_duty_id, duty.week_start, name, duty.status.value, duty.completed_text())
            self.tree.insert("", "end", iid=duty.cleaning_duty_id, values=values)
        resort(self.tree)  # keep the user's chosen sort after reloading

    def make_rota(self):
        facility = self.current_facility()
        if facility is None:
            return
        weeks_text = self.weeks_entry.get().strip()
        if not weeks_text.isdigit():
            messagebox.showerror("Invalid weeks", "Weeks must be a whole number.")
            return
        try:
            duties = self.services.rota.generate_rota(facility.facility_id, int(weeks_text))
        except ValidationError as error:
            messagebox.showerror("Could not make rota", str(error))
            return
        messagebox.showinfo("Rota made", f"Rota made for {len(duties)} weeks.")
        self.refresh()

    def clear_rota(self):
        facility = self.current_facility()
        if facility is None:
            return
        answer = messagebox.askyesno("Clear rota", f"Clear the whole rota for {facility.name}?")
        if not answer:
            return
        try:
            count = self.services.rota.clear_rota(facility.facility_id)
        except ValidationError as error:
            messagebox.showerror("Could not clear rota", str(error))
            return
        messagebox.showinfo("Cleared", f"Rota cleared ({count} weeks removed).")
        self.refresh()

    def selected_duty_id(self):
        selection = self.tree.selection()
        if len(selection) == 0:
            messagebox.showwarning("No duty selected", "Select a duty in the table first.")
            return None
        return int(selection[0])

    def verify(self):
        duty_id = self.selected_duty_id()
        if duty_id is None:
            return
        try:
            self.services.rota.verify_duty(duty_id)
        except ValidationError as error:
            messagebox.showerror("Could not verify", str(error))
            return
        messagebox.showinfo("Verified", "Duty verified.")
        self.refresh()

    def send_back(self):
        duty_id = self.selected_duty_id()
        if duty_id is None:
            return
        try:
            self.services.rota.reject_duty(duty_id)
        except ValidationError as error:
            messagebox.showerror("Could not send back", str(error))
            return
        messagebox.showinfo("Sent back", "Duty sent back. It is pending again.")
        self.refresh()