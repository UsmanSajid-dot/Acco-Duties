#The window, screen,admin notebook

import tkinter as tk
from tkinter import ttk, messagebox
from interfaces.gui.views.residents import ResidentsView
from interfaces.gui.views.building import BuildingView
from interfaces.gui.views.tenant import TenantRepairsView
from interfaces.gui.views.repairs import RepairsView
from interfaces.gui.views.rotas import RotasView
from interfaces.gui.views.tenant import TenantDutiesView
from interfaces.gui.helpers import coming_soon
def run_gui(services):
    root = tk.Tk()
    root.title("Acco-Duties")
    root.geometry("1100x700")
    show_start(root, services)
    root.mainloop()


def show_start(root, services):
    clear(root)
    start = ttk.Frame(root, padding=40)
    start.pack(expand=True)
    ttk.Label(start, text="Welcome to Acco-Duties", font=("Helvetica", 16)).pack(pady=20)
    ttk.Label(start, text="Your accommodation problems solved with a click!", font=("Helvetica", 12)).pack(pady=10)
    ttk.Button(start, text="Admin", width=20,
               command=lambda: open_admin_notebook(root, services)).pack(pady=10)
    ttk.Button(start, text="Resident", width=20,
               command=lambda: open_tenant_notebook(root, services)).pack(pady=10)

def clear(root):
    for child in root.winfo_children():
        child.destroy()

def open_admin_notebook(root, services):
    clear(root)

    top = ttk.Frame(root, padding=(10, 10, 10, 0))
    top.pack(fill="x")
    ttk.Label(top, text="Admin", font=("Helvetica", 14, "bold")).pack(side="left")
    ttk.Button(top, text="Log out",
    command=lambda: show_start(root, services)).pack(side="right")

    notebook = ttk.Notebook(root)
    notebook.add(ResidentsView(notebook, services), text="Residents")
    notebook.add(BuildingView(notebook, services), text="Building")
    notebook.add(RepairsView(notebook, services), text="Repairs")
    notebook.add(coming_soon(notebook, "Tenancies"), text="Tenancies")
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

def open_tenant_notebook(root, services):
    residents = services.resident.list_residents()
    if len(residents) == 0:
        messagebox.showinfo("Resident", "No residents yet. Ask the admin to add you first.")
        return

    clear(root)
    frame = ttk.Frame(root, padding=40)
    frame.pack(expand=True)
    ttk.Label(frame, text="Who are you?", font=("Helvetica", 16)).pack(pady=(0, 10))

    names = []
    for resident in residents:
        names.append(resident.name)
    name_box = ttk.Combobox(frame, values=names, state="readonly", width=30)
    name_box.pack(pady=5)

    ttk.Button(frame, text="Log in", width=20,
               command=lambda: tenant_log_in(root, services, residents, name_box)).pack(pady=5)
    ttk.Button(frame, text="Back", width=20,
               command=lambda: show_start(root, services)).pack(pady=5)


def tenant_log_in(root, services, residents, name_box):
    index = name_box.current()
    if index == -1:
        messagebox.showwarning("Log in", "Choose your name first.")
        return
    open_tenant_screen(root, services, residents[index])


def open_tenant_screen(root, services, resident):
    # Resident tab
    clear(root)

    top = ttk.Frame(root, padding=(10, 10, 10, 0))
    top.pack(fill="x")
    ttk.Label(top, text=f"Resident: {resident.name}", font=("Helvetica", 14, "bold")).pack(side="left")
    ttk.Button(top, text="Log out",
               command=lambda: show_start(root, services)).pack(side="right")

    notebook = ttk.Notebook(root)
    notebook.add(TenantRepairsView(notebook, services, resident), text="My repairs")
    notebook.add(TenantDutiesView(notebook, services, resident), text="My cleaning duties")
    notebook.add(coming_soon(notebook, "My fridge slot"), text="My fridge slot")
    notebook.pack(fill="both", expand=True, padx=10, pady=10)
