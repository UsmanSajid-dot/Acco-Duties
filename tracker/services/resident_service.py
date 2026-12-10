# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from tracker.utils.exceptions import ValidationError
from tracker.utils.validators import is_valid_email
from tracker.utils.search import linear_search

class ResidentService:
    def __init__(self, repo):
        self.repository = repo

    def _email_taken(self, email, ignore_id=None):
        """True if another resident already uses this email (case-insensitive)."""
        for other in self.list_residents():
            if other.resident_id != ignore_id and other.email.lower() == email.lower():
                return True
        return False

    def create_resident(self, name, email, phone):
        name, email, phone = name.strip(), email.strip(), phone.strip()

        if not name:
            raise ValidationError("Name cannot be empty.")

        #Validate name
        if not name.strip():
            raise ValidationError("Name cannot be empty.")

        # Validate the email
        if not is_valid_email(email):
            raise ValidationError(f"Invalid email format: {email}")

        if self._email_taken(email):
            raise ValidationError("That email is already used by another resident.")

        # Create a new Resident instance
        new_resident = self.repository.model_cls(name=name, email=email, phone=phone)

        # Save the new resident using the repository
        saved_resident = self.repository.add(new_resident)
        return saved_resident

    def list_residents(self):
        return self.repository.list_all()

    def get_resident_by_id(self, resident_id):
        return self.repository.get(resident_id)

    def delete_resident(self, resident_id):
        resident = self.get_resident_by_id(resident_id)
        if resident:
            self.repository.remove(resident_id)
            return True
        return False

    def update_resident(self, resident_id, name="", email="", phone=""):
        """Update a resident. Empty values keep the current ones. Returns None if not found."""
        resident = self.get_resident_by_id(resident_id)
        if resident is None:
            return None

        name, email, phone = name.strip(), email.strip(), phone.strip()

        if name:
            resident.name = name

        if email:
            if not is_valid_email(email):
                raise ValidationError(f"Invalid email format: {email}")
            for other in self.list_residents():
                if other.resident_id != resident_id and other.email.lower() == email.lower():
                    raise ValidationError("That email is already used by another resident.")
            resident.email = email

        if phone:
            resident.phone = phone

        return self.repository.update(resident)

    def search_residents(self, text):
        """Find residents by exact ID or part of a name (any case)."""
        text = text.strip().lower()
        if text == "":
            return []

        def is_match(resident):
            if text.isdigit():
                return resident.resident_id == int(text)
            return text in resident.name.lower()

        return linear_search(self.repository.list_all(), is_match)