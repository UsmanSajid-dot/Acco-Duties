# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.


def is_valid_email(email):
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain.strip(".")

#Can extend Validation Rules for email and Phone Numbers as much as we want.
#All Validators can be created in this file and can be reusable across the application.