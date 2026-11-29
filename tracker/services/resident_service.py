from tracker.utils.exceptions import ValidationError
from tracker.utils.validators import is_valid_email


class ResidentService:
    def __init__(self, repo):
        self.repository = repo

    def create_resident(self, name, email, phone):
        # Validate the email
        if not is_valid_email(email):
            raise ValidationError(f"Invalid email format: {email}")

        # Create a new Resident instance
        new_resident = self.repository.model_cls(name=name, email=email, phone=phone)

        # Save the new resident using the repository
        saved_resident = self.repository.add(new_resident)
        return saved_resident

    def list_residents(self):
        return self.repository.list_all()

    def get_resident_by_id(self, resident_id):
        residents = self.repository.list_all()
        for resident in residents:
            if resident.resident_id == resident_id:
                return resident
        return None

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