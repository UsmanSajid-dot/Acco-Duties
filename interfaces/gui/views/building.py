from tkinter import ttk

class BuildingView(ttk.Frame):
    def __init__(self, parent, services):
        super().__init__(parent)
        self.services = services
        self.create_widgets()   
