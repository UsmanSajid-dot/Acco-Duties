# Acco-Duties: small reusable Tkinter widgets
from tkinter import ttk


def coming_soon(parent, name):
    frame = ttk.Frame(parent, padding=20)
    ttk.Label(frame, text=f"{name}: coming soon.").pack(pady=20)
    return frame