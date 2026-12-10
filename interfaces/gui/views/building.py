# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
# Acco-Duties: Building tab (accommodations, floors, rooms, facilities)
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from tracker.models.enums import FacilityType
from tracker.utils.exceptions import ValidationError


class BuildingView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent, padding=10)
        self.services = services
        self.accommodations = []   
        self.floors = []           
        self.create_widgets()
        self.load_accommodations()

    def create_widgets(self):
        title = ttk.Label(self, text="Building", font=("Helvetica", 14, "bold"))
        title.pack(anchor="w", pady=(0, 10))

#ADD ACCOMMODATION, ADD FLOOR, ADD ROOM, ADD FACILITY
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Accommodation").pack(side="left")
        self.accommodation_box = ttk.Combobox(top, state="readonly", width=40)
        self.accommodation_box.pack(side="left", padx=8)
        self.accommodation_box.bind("<<ComboboxSelected>>", self.on_accommodation_chosen)
        ttk.Button(top, text="New accommodation", command=self.add_accommodation).pack(side="left")

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        # Left column screen
        self.building_list = tk.Listbox(body, font=("Courier", 12))
        self.building_list.pack(side="left", fill="both", expand=True)

        # Right column screen
        forms = ttk.Frame(body, padding=(15, 0, 0, 0))
        forms.pack(side="left", fill="y")

        # Add floor
        ttk.Label(forms, text="Add floor", font=("Helvetica", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(forms, text="Floor number").grid(row=1, column=0, sticky="w", pady=2)
        self.floor_number_entry = ttk.Entry(forms, width=20)
        self.floor_number_entry.grid(row=1, column=1, pady=2)
        ttk.Label(forms, text="Name (optional)").grid(row=2, column=0, sticky="w", pady=2)
        self.floor_name_entry = ttk.Entry(forms, width=20)
        self.floor_name_entry.grid(row=2, column=1, pady=2)
        ttk.Button(forms, text="Add floor", command=self.add_floor).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(6, 16))

        # Choose a floor, then add a room or a facility to it
        ttk.Label(forms, text="Add room or facility", font=("Helvetica", 12, "bold")).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(forms, text="Floor").grid(row=5, column=0, sticky="w", pady=2)
        self.floor_box = ttk.Combobox(forms, state="readonly", width=18)
        self.floor_box.grid(row=5, column=1, pady=2)

        ttk.Label(forms, text="Room number").grid(row=6, column=0, sticky="w", pady=2)
        self.room_number_entry = ttk.Entry(forms, width=20)
        self.room_number_entry.grid(row=6, column=1, pady=2)
        self.ensuite_var = tk.BooleanVar()
        ttk.Checkbutton(forms, text="En-suite", variable=self.ensuite_var).grid(
            row=7, column=1, sticky="w", pady=2)
        ttk.Button(forms, text="Add room", command=self.add_room).grid(
            row=8, column=0, columnspan=2, sticky="ew", pady=(6, 16))

        ttk.Label(forms, text="Facility type").grid(row=9, column=0, sticky="w", pady=2)
        self.facility_type_box = ttk.Combobox(forms, state="readonly", width=18,
                                              values=["Kitchen", "Bathroom"])
        self.facility_type_box.current(0)
        self.facility_type_box.grid(row=9, column=1, pady=2)
        ttk.Label(forms, text="Facility name").grid(row=10, column=0, sticky="w", pady=2)
        self.facility_name_entry = ttk.Entry(forms, width=20)
        self.facility_name_entry.grid(row=10, column=1, pady=2)
        ttk.Button(forms, text="Add facility", command=self.add_facility).grid(
            row=11, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    # Dropdown reads

    def load_accommodations(self):
        self.accommodations = self.services.property.list_accommodations()
        names = []
        for accommodation in self.accommodations:
            names.append(accommodation.name)
        self.accommodation_box["values"] = names
        if len(self.accommodations) > 0 and self.accommodation_box.current() == -1:
            self.accommodation_box.current(0)
        self.refresh()

    def on_accommodation_chosen(self, event):
        self.refresh()

    def current_accommodation(self):
        index = self.accommodation_box.current()
        if index == -1:
            return None
        return self.accommodations[index]

    def current_floor(self):
        index = self.floor_box.current()
        if index == -1:
            messagebox.showwarning("No floor chosen", "Choose a floor first.")
            return None
        return self.floors[index]


    def refresh(self):
        self.building_list.delete(0, tk.END)
        self.floors = []

        accommodation = self.current_accommodation()
        if accommodation is None:
            self.building_list.insert(tk.END, "No accommodations yet.")
            self.floor_box["values"] = []
            return

        self.floors = self.services.property.floors_in(accommodation.accommodation_id)
        if len(self.floors) == 0:
            self.building_list.insert(tk.END, "No floors yet.")

        floor_names = []
        for floor in self.floors:
            floor_names.append(floor.name)
            self.building_list.insert(tk.END, floor.name)

            for room in self.services.property.rooms_on(floor.floor_id):
                if room.has_ensuite:
                    line = f"    Room {room.room_number} (en-suite)"
                else:
                    line = f"    Room {room.room_number}"
                self.building_list.insert(tk.END, line)

            for facility in self.services.property.facilities_on(floor.floor_id):
                line = f"    {facility.name} ({facility.facility_type.value})"
                self.building_list.insert(tk.END, line)

        self.floor_box["values"] = floor_names

  # Button Functions

    def add_accommodation(self):
        name = simpledialog.askstring("New accommodation", "Name:", parent=self)
        if name is None:
            return
        address = simpledialog.askstring("New accommodation", "Address:", parent=self)
        if address is None:
            return
        try:
            self.services.property.add_accommodation(name, address)
        except ValidationError as error:
            messagebox.showerror("Could not add accommodation", str(error))
            return
        self.load_accommodations()
        self.accommodation_box.current(len(self.accommodations) - 1)  # select the new one
        self.refresh()

    def add_floor(self):
        accommodation = self.current_accommodation()
        if accommodation is None:
            messagebox.showwarning("No accommodation", "Add an accommodation first.")
            return

        number_text = self.floor_number_entry.get().strip()
        if not number_text.isdigit():
            messagebox.showerror("Invalid floor number", "Floor number must be a whole number.")
            return

        try:
            self.services.property.add_floor(accommodation.accommodation_id,
                                             int(number_text),
                                             self.floor_name_entry.get())
        except ValidationError as error:
            messagebox.showerror("Could not add floor", str(error))
            return

        self.floor_number_entry.delete(0, tk.END)
        self.floor_name_entry.delete(0, tk.END)
        self.refresh()

    def add_room(self):
        floor = self.current_floor()
        if floor is None:
            return
        try:
            self.services.property.add_room(floor.floor_id,
                                            self.room_number_entry.get(),
                                            self.ensuite_var.get())
        except ValidationError as error:
            messagebox.showerror("Could not add room", str(error))
            return
        self.room_number_entry.delete(0, tk.END)
        self.ensuite_var.set(False)
        self.refresh()

    def add_facility(self):
        floor = self.current_floor()
        if floor is None:
            return

        if self.facility_type_box.get() == "Kitchen":
            facility_type = FacilityType.KITCHEN
        else:
            facility_type = FacilityType.BATHROOM

        try:
            self.services.property.add_facility(floor.floor_id, facility_type,
                                                self.facility_name_entry.get())
        except ValidationError as error:
            messagebox.showerror("Could not add facility", str(error))
            return
        self.facility_name_entry.delete(0, tk.END)
        self.refresh()