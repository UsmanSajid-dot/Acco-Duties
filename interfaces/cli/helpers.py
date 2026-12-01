
WIDTH = 50

def header(*args):
    """Print a header with the provided arguments."""
    print("\n" + "=" * WIDTH)
    for arg in args:
        print(f" ACCO-DUTIES  ·  {arg}")
    print("=" * WIDTH + "\n")

def menu(options):
    """Display a menu with the provided options and return the user's choice."""
    for key, value in options.items():
        print(f"     {key}. {value}")
    choice = input("Please select an option: ")
    return choice


def ask(prompt):
    """Prompt the user for input and return the response."""
    return input(f"{prompt}: ")


def ask_int(prompt):
    """Prompt the user for an integer input and return the response."""
    while True:
        try:
            return int(input(f"{prompt}: "))
        except ValueError:
            print("Please enter a valid number.")

def confirm(prompt):
    """Ask the user for a yes/no confirmation and return True/False."""
    while True:
        response = input(f"{prompt} (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'.")


def success(msg):
    print(f"  ✓  {msg}")


def error(msg):
    print(f"  ✗  {msg}")


def warning(msg):
    print(f"  ⚠  {msg}")

def info(msg):
    print(f"  ℹ  {msg}")  


def table(columns, rows):
    """Display a table with the provided columns and rows."""
    # Calculate column widths
    col_widths = [len(col) for col in columns]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # Print header
    header_line = " | ".join(f"{col:<{col_widths[i]}}" for i, col in enumerate(columns))
    print(header_line)
    print("-" * len(header_line))

    # Print rows
    for row in rows:
        row_line = " | ".join(f"{str(cell):<{col_widths[i]}}" for i, cell in enumerate(row))
        print(row_line)

    