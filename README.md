# Acco-Duties
Acco-Duties is a Python application that helps students in university accommodation manage shared duties, such as kitchen and bathroom cleaning rotas, and report repairs. The landlord (admin) manages residents, buildings, repairs and rotas, and residents log in to report repairs and record their cleaning duties. The system has two interfaces with the same features: a CLI and a GUI.

## Features
### Admin
- Residents: add, view, edit and delete (name required, email must be valid and unique, phone number optional)
- Property: accommodations, floors, rooms (en-suite or non en-suite), kitchens and bathrooms
- Repairs: a list of reported repairs sorted by urgency (High, Medium, Low), with status (Open, In progress, Resolved)
- Cleaning rotas: make a fair weekly rota (1-16 weeks) for a kitchen or bathroom, view or clear it, and verify recorded duties or send them back
### Resident
- Log in by searching for your name or ID
- Report a repair and view your repairs
- See your cleaning duties and record a duty as done, saving the date and time
### GUI extra
- Click any table header to sort the rows by that column, alphabetically or numerically. Click again to reverse.

## Requirements
- Python 3.10 or later
- Tkinter, which is included with the standard installers for Windows and macOS
- pytest (only for running the tests)

## Installation and run
    git clone https://github.com/UsmanSajid-dot/Acco-Duties.git
    cd Acco-Duties
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

    python main.py                   # command-line version
    python main.py --gui             # graphical version
    python -m pytest                 # run the 19 tests

The data file data/accommodation.json is created on the first run.

### Demo data
data/sample_large.json has 5 halls, 220 residents, 136 rooms, 90 repairs and 6 rotas. To use it, copy it over the data file before running:

    cp data/sample_large.json data/accommodation.json        # Windows: copy data\sample_large.json data\accommodation.json

## Project structure
    main.py                  starts the CLI, or the GUI with --gui
    interfaces/cli/          menus for admin and tenant, and shared helpers
    interfaces/gui/          Tkinter window, tabs and views
    tracker/models/          dataclasses: resident, accommodation, floor, room,
                             facility, repair, cleaning duty, enums
    tracker/services/        every business rule lives here
    tracker/storage/         JsonStore (one JSON file) and Repository
    tracker/utils/           ValidationError, email validator, Queue,
                             linear search, insertion sort
    tests/test_app.py        automated tests (pytest)
    data/sample_large.json   demo data (220 residents)

Both interfaces call the same services, so the same rules and data handling are applied to both versions (CLI and GUI).

## Algorithms and data structures
- Insertion sort (utils/sorting.py): repairs are ordered by priority, and then by date.
- Linear search (utils/search.py): residents are found at login by name or ID.
- Queue (utils/queue.py): a rota gives each resident one turn a week and moves to the next resident the following week, so nobody gets a second turn until everyone has had one.
- Dictionaries keyed by ID in the JSON store. IDs are never reused, so they stay unique.

## Limitations and future work
- No passwords or authentication: residents log in by searching for their name or ID.
- One JSON file, for one user at a time. A database would fix this in the future.
- Residents are not yet assigned to rooms, so rotas use all residents.
- Planned: room assignment, fridge slots, passwords, a database, notifications, and a social app for floormates (noticeboard, duty swaps, shared shopping list).

## Acknowledgements
Developed with help from Anthropic's Claude, used as an AI reviewer and instructor for planning of the system architecture, code review, class systems learning and documentation formats learning; all code was reviewed, tested and committed by the author. See GenAI acknowledgement in the report for details.