# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
# Acco-Duties: small reusable Tkinter widgets
from tkinter import ttk


def make_tree(parent, columns):
    """A table. columns is a list of (key, heading, width). Click a heading to sort by it."""
    keys = []
    for key, heading, width in columns:
        keys.append(key)

    tree = ttk.Treeview(parent, columns=keys, show="headings", selectmode="browse", height=15)
    tree.heading_text = {}       # column key -> heading words, so arrows can be added and removed
    tree.sort_column = None      # the column the table is sorted by (None = not sorted)
    tree.sort_descending = False

    for key, heading, width in columns:
        tree.heading_text[key] = heading
        tree.heading(key, text=heading)
        tree.column(key, width=width, anchor="w")

    # every click on the table goes to heading_clicked, which ignores clicks on rows
    tree.bind("<Button-1>", heading_clicked)
    return tree


def heading_clicked(event):
    tree = event.widget                                   # the table that was clicked
    if tree.identify_region(event.x, event.y) != "heading":
        return                                            # a click on a row: normal selection
    column_id = tree.identify_column(event.x)             # "#1" for the first column, "#2" for the second...
    position = int(column_id[1:]) - 1                     # "#2" -> 1
    key = tree["columns"][position]                       # the column's key, e.g. "name"

    # first click sorts ascending; clicking the same heading again flips the direction
    if tree.sort_column == key:
        tree.sort_descending = not tree.sort_descending
    else:
        tree.sort_column = key
        tree.sort_descending = False
    resort(tree)


def resort(tree):
    """Sort the rows by the chosen column. Views call this at the end of refresh()."""
    key = tree.sort_column
    if key is None:
        return
    rows = tree.get_children()

    # a column of whole numbers (like ID) sorts as numbers, anything else as text
    all_numbers = True
    for row in rows:
        if not str(tree.set(row, key)).isdigit():
            all_numbers = False

    pairs = []
    for row in rows:
        value = tree.set(row, key)
        if all_numbers:
            value = int(value)
        else:
            value = str(value).lower()
        pairs.append([value, row])
    pairs.sort(reverse=tree.sort_descending)

    for position in range(len(pairs)):
        tree.move(pairs[position][1], "", position)

    # show an arrow on the sorted column only
    for column in tree.heading_text:
        tree.heading(column, text=tree.heading_text[column])
    if tree.sort_descending:
        arrow = " ▼"
    else:
        arrow = " ▲"
    tree.heading(key, text=tree.heading_text[key] + arrow)