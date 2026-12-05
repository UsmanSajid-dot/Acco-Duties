#The window, screen,admin notebook

import tkinter as tk
from tkinter import ttk, messagebox
from interfaces.gui.views.residents import ResidentsView
from interfaces.gui.views.building import BuildingView
from interfaces.gui.helpers import coming_soon
def run_gui(services):
    root = tk.Tk()
    root.title("Acco-Duties")
    root.geometry("1920x1080")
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
    for name in ("Tenancies", "Rotas", "Repairs"):
        notebook.add(coming_soon(notebook, name), text=name)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

def open_tenant_notebook(root, services):
    messagebox.showinfo("Resident", "Resident portal coming soon.")