from tkinter import ttk

class BuildingView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent, padding=10)
        self.services = services
        self.create_widgets()   

    def create_widgets(self):
        ttk.Label(self, text="Building", font=("Helvetica", 14, "bold")).pack(anchor="w")