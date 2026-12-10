# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.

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
    # column widths
    widths = []
    for column in columns:
        widths.append(len(column))
    for row in rows:
        for i in range(len(row)):
            if len(str(row[i])) > widths[i]:
                widths[i] = len(str(row[i]))

    # header
    header_line = ""
    for i in range(len(columns)):
        if i > 0:
            header_line += " | "
        header_line += columns[i].ljust(widths[i])
    print(header_line)
    print("-" * len(header_line))

    # One line per row
    for row in rows:
        line = ""
        for i in range(len(row)):
            if i > 0:
                line = line + " | "
            line = line + str(row[i]).ljust(widths[i])
        print(line)

    