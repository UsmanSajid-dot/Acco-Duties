from tracker.utils.exceptions import ValidationError
from tracker.utils.validators import is_valid_email

def show_admin_menu(): 
    print("==Admin Menu:")    
    print("     1. Accommodations, floors, rooms & facilities")
    print("     2. Residents & tenancies")
    print("     3. Cleaning rotas")
    print("     4. Fridge slots")
    print("     5. Repairs")
    print("     6. Dashboard")
    print("     0. Log out")

    choice = input("Please select an option: ")
    return choice

def show_admin_residents_menu():
    print("==Admin Residents Menu:")
    print("     1. Residents")
    print("     2. Tenancies")
    print("     0. Back to Admin Menu")

    choice = input("Please select an option: ")
    return choice
def show_admin_residents_selected_menu():
    print("==Admin Residents Selected Menu:")
    print("     1. Show Residents")
    print("     2. Add a new Resident")
    print("     3. Edit a Resident")
    print("     4. Delete a Resident")
    print("     0. Back to Admin Residents Menu")

    choice = input("Please select an option: ")
    return choice


def run_admin(services):
    while True:
        choice = show_admin_menu()
        if choice == "1":
            print("Accommodations, floors, rooms & facilities selected.")
            # Add logic for this option
        elif choice == "2":
            print("Residents & tenancies selected.")
            # Add logic for this option  
            run_residents(services)
        elif choice == "3":
            print("Cleaning rotas selected.")
            # Add logic for this option
        elif choice == "4":
            print("Fridge slots selected.")
            # Add logic for this option
        elif choice == "5":
            print("Repairs selected.")
            # Add logic for this option
        elif choice == "6":
            print("Dashboard selected.")
            # Add logic for this option
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

def run_residents(services):
    while True:
        choice = show_admin_residents_menu()
        if choice == "1":
            print("Residents selected.")
            # Add logic for this option
            run_residents_selected(services)
        elif choice == "2":
            print("Tenancies selected.")
            # Add logic for this option  
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

def run_residents_selected(services):
    while True:
        choice = show_admin_residents_selected_menu()
        if choice == "1":
            print("Showing Residents")
            # Add logic for this option
            print_residents(services)  # Example of calling a service method
        elif choice == "2":
            print("Adding a new Resident")
            # Add logic for this option
            name = input("Enter resident's name: ")
            email = input("Enter resident's email: ")
            phone = input("Enter resident's phone: ")
            try:
                is_valid_email(email)
                new_resident = services.resident.create_resident(name, email, phone)
                print(f"Resident added: {new_resident.name},\nEmail: {new_resident.email},\nPhone: {new_resident.phone},\nID: {new_resident.resident_id}")
            except ValidationError as e:
                print(f"Error: {e}")
        elif choice == "3":
            print_residents(services)
            try:
                resident_id = int(input("\nEnter the ID of the resident to edit: ").strip())
            except ValueError:
                print("Please enter a number.")
                continue

            resident = services.resident.get_resident_by_id(resident_id)
            if resident is None:
                print(f"No resident found with ID {resident_id}.")
                continue

            print("Press Enter to keep the current value.")
            new_name = input(f"Name [{resident.name}]: ")
            new_email = input(f"Email [{resident.email}]: ")
            new_phone = input(f"Phone [{resident.phone}]: ")

            try:
                updated = services.resident.update_resident(resident_id, new_name, new_email, new_phone)
                print(f"Updated {updated.name} (ID {updated.resident_id}).")
            except ValidationError as e:
                print(f"Error: {e}")
        elif choice == "4":
            print_residents(services)
            try:
                resident_id = int(input("\nEnter the ID of the resident to delete: ").strip())
            except ValueError:
                print("Please enter a number.")
                continue

            resident = services.resident.get_resident_by_id(resident_id)
            if resident is None:
                print(f"No resident found with ID {resident_id}.")
                continue

            answer = input(f"Delete {resident.name}? This can't be undone. (y/n): ").strip().lower()
            if answer != "y":
                print("Cancelled.")
                continue

            services.resident.delete_resident(resident_id)
            print(f"Deleted {resident.name}.") 

        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")
    print("Press any key to return to the previous menu.")
    return

def print_residents(services):
    residents = services.resident.list_residents()
    if not residents:
        print("No residents found.")
    else:
        print(f"{'ID':<4} {'Name':<20} {'Email':<28} {'Phone':<12}")
        print(f"{'-'*4} {'-'*20} {'-'*28} {'-'*12}")
        for resident in residents:
            print(f"{resident.resident_id:<4} {resident.name:<20} {resident.email:<28} {resident.phone:<12}")