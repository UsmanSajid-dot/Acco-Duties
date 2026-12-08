# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, drafting code structure); reviewed, edited and tested by Usman Sajid.
from interfaces.cli.admin_menus import run_admin
from interfaces.cli.tenant_menus import run_tenant
from interfaces.cli.helpers import header, menu, table, success, error, info

def show_menu():
    header("Welcome") 
    info("Your accommodation problems solved with a click!")
    info("Are you the Tenant or the Admin?")
    choice = menu({
        "1": "Tenant",
        "2": "Admin",
        "0": "Exit",
    })
    return choice


def run(services):
    while True:
        choice = show_menu()
        if choice == "1":
            info("Tenant selected.")
            # Add logic for Tenant
            run_tenant(services)
        elif choice == "2":
            info("Admin selected.")
            # Add logic for Admin
            run_admin(services)
        elif choice == "0":
            info("Exiting...")
            break
        else:
            error("Invalid choice. Please try again.")
