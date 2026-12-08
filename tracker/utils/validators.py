# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, drafting code structure); reviewed, edited and tested by Usman Sajid.


def is_valid_email(email):
    """True if email has one @, text before it, and a dot after it."""
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    return bool(local) and "." in domain.strip(".")

