# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
#The window, screen,admin notebook

import tkinter as tk
from tkinter import ttk, messagebox
from interfaces.gui.views.residents import ResidentsView
from interfaces.gui.views.building import BuildingView
from interfaces.gui.views.tenant import TenantRepairsView
from interfaces.gui.views.repairs import RepairsView
from interfaces.gui.views.rotas import RotasView
from interfaces.gui.views.tenant import TenantDutiesView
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
    notebook.add(RotasView(notebook, services), text="Rotas")    
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

def open_tenant_notebook(root, services):
    # step 1: the resident searches for themselves by name or resident ID (no passwords, same as the CLI)
    if len(services.resident.list_residents()) == 0:
        messagebox.showinfo("Resident", "No residents yet. Ask the admin to add you first.")
        return

    clear(root)
    frame = ttk.Frame(root, padding=40)
    frame.pack(expand=True)
    ttk.Label(frame, text="Who are you?", font=("Helvetica", 16)).pack(pady=(0, 10))
    ttk.Label(frame, text="Type your name or resident ID, then press Search").pack(pady=(0, 6))

    search_entry = ttk.Entry(frame, width=32)
    search_entry.pack(pady=5)

    matches = []  # the residents currently shown in the dropdown
    name_box = ttk.Combobox(frame, state="readonly", width=30)

    # small functions for the buttons; they can use the variables above
    def search(event=None):
        tenant_search(services, search_entry, name_box, matches)

    def log_in():
        tenant_log_in(root, services, matches, name_box)

    def back():
        show_start(root, services)

    ttk.Button(frame, text="Search", width=20, command=search).pack(pady=5)
    search_entry.bind("<Return>", search)   # pressing Enter searches too
    name_box.pack(pady=5)
    ttk.Button(frame, text="Log in", width=20, command=log_in).pack(pady=5)
    ttk.Button(frame, text="Back", width=20, command=back).pack(pady=5)

    search()  # fill the dropdown with everyone when the screen opens


def tenant_search(services, search_entry, name_box, matches):
    text = search_entry.get().strip()
    if text == "":
        found = services.resident.list_residents()   # empty search: show everyone
    else:
        found = services.resident.search_residents(text)

    # refill the shared list so Log in knows which resident each dropdown line is
    matches.clear()
    labels = []
    for resident in found:
        matches.append(resident)
        labels.append(f"{resident.resident_id} - {resident.name}")
    name_box["values"] = labels

    if len(matches) == 0:
        name_box.set("")
        messagebox.showinfo("Search", "No resident found. Try another name or ID.")
    else:
        name_box.current(0)


def tenant_log_in(root, services, matches, name_box):
    index = name_box.current()
    if index == -1:
        messagebox.showwarning("Log in", "Search for your name or ID first.")
        return
    open_tenant_screen(root, services, matches[index])


def open_tenant_screen(root, services, resident):
    # step 2: the resident's own tabs
    clear(root)

    def log_out():
        show_start(root, services)

    top = ttk.Frame(root, padding=(10, 10, 10, 0))
    top.pack(fill="x")
    ttk.Label(top, text=f"Resident: {resident.name}", font=("Helvetica", 14, "bold")).pack(side="left")
    ttk.Button(top, text="Log out", command=log_out).pack(side="right")

    notebook = ttk.Notebook(root)
    notebook.add(TenantRepairsView(notebook, services, resident), text="My repairs")
    notebook.add(TenantDutiesView(notebook, services, resident), text="My cleaning duties")
    notebook.pack(fill="both", expand=True, padx=10, pady=10)