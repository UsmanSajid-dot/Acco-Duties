# Acco-Duties: Residents tab
import tkinter as tk
from tkinter import ttk, messagebox

from interfaces.gui.helpers import make_tree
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
        ttk.Label(self, text="Residents", font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 10))

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        # Left: the table
        self.tree = make_tree(body, COLUMNS)
        self.tree.pack(side="left", fill="both", expand=True)

        # Right: the form
        form = ttk.Frame(body, padding=(15, 0, 0, 0))
        form.pack(side="left", fill="y")

        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        fields = [("Name", self.name_var), ("Email", self.email_var), ("Phone", self.phone_var)]
        for row, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(form, textvariable=var, width=28).grid(row=row, column=1, pady=4)

        ttk.Button(form, text="Add resident", command=self.add).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))

        ttk.Button(form, text="Save changes", command=self.save).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(form, text="Delete", command=self.delete).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(form, text="Clear", command=self.clear_form).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(6, 0))

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for r in self.services.resident.list_residents():
            self.tree.insert("", "end", iid=r.resident_id,
                             values=(r.resident_id, r.name, r.email, r.phone))

    def clear_form(self):
        for var in (self.name_var, self.email_var, self.phone_var):
            var.set("")
        self.tree.selection_remove(self.tree.selection())

    def add(self):
        try:
            resident = self.services.resident.create_resident(
                self.name_var.get(), self.email_var.get(), self.phone_var.get())
        except ValidationError as e:
            messagebox.showerror("Could not add resident", str(e))
            return
        messagebox.showinfo("Added", f"{resident.name} added (ID {resident.resident_id}).")
        self.clear_form()
        self.refresh()

    def selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No resident selected", "Select a resident in the table first.")
            return None
        return int(selection[0])

    def on_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        resident = self.services.resident.get_resident_by_id(int(selection[0]))
        if resident:
            self.name_var.set(resident.name)
            self.email_var.set(resident.email)
            self.phone_var.set(resident.phone)

    def save(self):
        resident_id = self.selected_id()
        if resident_id is None:
            return
        try:
            updated = self.services.resident.update_resident(
                resident_id, self.name_var.get(), self.email_var.get(), self.phone_var.get())
        except ValidationError as e:
            messagebox.showerror("Could not save changes", str(e))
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
        if not messagebox.askyesno("Delete resident",
                                   f"Delete {resident.name}? This cannot be undone."):
            return
        self.services.resident.delete_resident(resident_id)
        messagebox.showinfo("Deleted", f"{resident.name} deleted.")
        self.clear_form()
        self.refresh()