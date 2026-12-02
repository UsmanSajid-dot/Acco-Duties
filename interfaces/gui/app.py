#The window, screen,admin notebook
def run_gui(services):
    import tkinter as tk
   # from interfaces.gui.admin_notebook import AdminNotebook
   # from interfaces.gui.tenant_notebook import TenantNotebook

    root = tk.Tk()
    root.title("Accommodation Management System")
    root.geometry("900x600")  # Set the window size

    start=tk.Frame(root)
    start.pack(expand=True, fill='both')

    label_heading = tk.Label(start, text="Welcome to the Accommodation Management System", font=("Helvetica", 16))
    label_heading.pack(pady=20)
    label_subheading = tk.Label(start, text="Your accommodation problems solved with a click!", font=("Helvetica", 12))
    label_subheading.pack(pady=10)


    admin_button = tk.Button(start, text="Are You an Admin?", command=lambda: open_admin_notebook(root, services))
    admin_button.pack(pady=30)
    resident_button = tk.Button(start, text="Are You a Resident?", command=lambda: open_tenant_notebook(root, services))
    resident_button.pack(pady=30)

    # Start the Tkinter main loop
    root.mainloop()

def open_admin_notebook(root, services):
    return

def open_tenant_notebook(root, services):
    return