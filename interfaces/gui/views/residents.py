# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
# Acco-Duties: Residents tab (GUI)
import tkinter as tk
from tkinter import ttk, messagebox

from interfaces.gui.helpers import make_tree, resort
from tracker.utils.exceptions import ValidationError

COLUMNS = [("id", "ID", 50), ("name", "Name", 180),
           ("email", "Email", 220), ("phone", "Phone", 120)]


class ResidentsView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent, padding=10)
        self.services = services
        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        title = ttk.Label(self, text="Residents", font=("Helvetica", 14, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        self.tree = make_tree(body, COLUMNS)
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w", pady=4)
        self.name_entry = ttk.Entry(form, width=28)
        self.name_entry.grid(row=0, column=1, pady=4)

        ttk.Label(form, text="Email").grid(row=1, column=0, sticky="w", pady=4)
        self.email_entry = ttk.Entry(form, width=28)
        self.email_entry.grid(row=1, column=1, pady=4)

        ttk.Label(form, text="Phone").grid(row=2, column=0, sticky="w", pady=4)
        self.phone_entry = ttk.Entry(form, width=28)
        self.phone_entry.grid(row=2, column=1, pady=4)

        ttk.Button(form, text="Add resident", command=self.add).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        ttk.Button(form, text="Save changes", command=self.save).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(form, text="Delete", command=self.delete).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(form, text="Clear", command=self.clear_form).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for resident in self.services.resident.list_residents():
            values = (resident.resident_id, resident.name, resident.email, resident.phone)
            # row id = resident id, so selecting a row gives us the resident
            self.tree.insert("", "end", iid=resident.resident_id, values=values)
        resort(self.tree)

    def clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def selected_id(self):
        selection = self.tree.selection()
        if len(selection) == 0:
            messagebox.showwarning("No resident selected", "Select a resident in the table first.")
            return None
        return int(selection[0])  # tkinter gives the id back as a string

    def on_select(self, event):
        selection = self.tree.selection()
        if len(selection) == 0:
            return
        resident = self.services.resident.get_resident_by_id(int(selection[0]))
        if resident is None:
            return
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, resident.name)
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, resident.email)
        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, resident.phone)

    def add(self):
        try:
            resident = self.services.resident.create_resident(
                self.name_entry.get(), self.email_entry.get(), self.phone_entry.get())
        except ValidationError as error:
            messagebox.showerror("Could not add resident", str(error))
            return
        messagebox.showinfo("Added", f"{resident.name} added (ID {resident.resident_id}).")
        self.clear_form()
        self.refresh()

    def save(self):
        resident_id = self.selected_id()
        if resident_id is None:
            return
        try:
            # blank fields keep the old value, same as the CLI
            updated = self.services.resident.update_resident(
                resident_id, self.name_entry.get(), self.email_entry.get(), self.phone_entry.get())
        except ValidationError as error:
            messagebox.showerror("Could not save changes", str(error))
            return
        if updated is None:
            messagebox.showerror("Not found", "That resident no longer exists.")
        else:
            messagebox.showinfo("Saved", "Resident updated.")
        self.clear_form()
        self.refresh()

    def delete(self):
        resident_id = self.selected_id()
        if resident_id is None:
            return
        resident = self.services.resident.get_resident_by_id(resident_id)
        answer = messagebox.askyesno("Delete resident", f"Delete {resident.name}? This cannot be undone.")
        if not answer:
            return
        self.services.resident.delete_resident(resident_id)
        messagebox.showinfo("Deleted", f"{resident.name} deleted.")
        self.clear_form()
        self.refresh()