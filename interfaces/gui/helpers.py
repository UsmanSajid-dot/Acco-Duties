# Acco-Duties: small reusable Tkinter widgets
from tkinter import ttk


def coming_soon(parent, name):
    frame = ttk.Frame(parent, padding=20)
    ttk.Label(frame, text=f"{name}: coming soon.").pack(pady=20)
    return frame

def make_tree(parent, columns):
    tree = ttk.Treeview(parent, columns=[key for key, _, _ in columns],
                        show="headings", selectmode="browse", height=15)
    for key, heading, width in columns:
        tree.heading(key, text=heading)
        tree.column(key, width=width, anchor="w")
    return tree