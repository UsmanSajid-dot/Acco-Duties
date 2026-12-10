# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from datetime import date, timedelta, datetime

from tracker.models.cleaning_duty import CleaningDuty
from tracker.utils.exceptions import ValidationError
from tracker.utils.queue import Queue
from tracker.models.enums import CleaningDutyStatus

MAX_WEEKS = 16


class RotaService:
    def __init__(self, duties, facilities, residents):
        self.duties = duties
        self.facilities = facilities
        self.residents = residents

    def generate_rota(self, facility_id, weeks):
        if self.facilities.get(facility_id) is None:
            raise ValidationError(f"No facility with ID {facility_id}.")
        if weeks < 1 or weeks > MAX_WEEKS:
            raise ValidationError(f"Weeks must be between 1 and {MAX_WEEKS}.")
        if len(self.duties.find(facility_id=facility_id)) > 0:
            raise ValidationError("This facility already has a rota. Clear it first.")

        residents = self.residents.list_all()
        if len(residents) == 0:
            raise ValidationError("Add residents before making a rota.")

        queue = Queue()
        for resident in residents:
            queue.enqueue(resident)

        # rotas always start on this week's Monday
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        # each week: the person at the front cleans, then goes to the back of the queue
        created = []
        for week in range(weeks):
            resident = queue.dequeue()
            duty = CleaningDuty(facility_id=facility_id,
                                resident_id=resident.resident_id,
                                week_start=week_start)
            created.append(self.duties.add(duty))
            queue.enqueue(resident)
            week_start = week_start + timedelta(weeks=1)
        return created

    def all_facilities(self):
        return self.facilities.list_all()

    def facility_name(self, facility_id):
        facility = self.facilities.get(facility_id)
        if facility is None:
            return "(removed)"
        return facility.name

    def rota_for_facility(self, facility_id):
        return self.duties.find(facility_id=facility_id)

    def duties_for_resident(self, resident_id):
        return self.duties.find(resident_id=resident_id)

    def clear_rota(self, facility_id):
        duties = self.duties.find(facility_id=facility_id)
        if len(duties) == 0:
            raise ValidationError("This facility has no rota.")
        for duty in duties:
            self.duties.remove(duty.cleaning_duty_id)
        return len(duties)

    # ---------- recording and checking duties ----------

    def get_duty(self, duty_id):
        duty = self.duties.get(duty_id)
        if duty is None:
            raise ValidationError(f"No cleaning duty with ID {duty_id}.")
        return duty

    def mark_done(self, duty_id, resident_id):
        duty = self.get_duty(duty_id)
        if duty.resident_id != resident_id:
            raise ValidationError("You can only record your own duties.")
        if duty.status != CleaningDutyStatus.PENDING:
            raise ValidationError("This duty has already been recorded.")
        if duty.week_start > date.today():
            raise ValidationError("You can only record a duty once its week has started.")
        duty.status = CleaningDutyStatus.COMPLETED
        duty.completed_at = datetime.now().replace(microsecond=0)
        return self.duties.update(duty)

    def duties_to_check(self):
        return self.duties.find(status=CleaningDutyStatus.COMPLETED)

    def verify_duty(self, duty_id): #verified by admin
        duty = self.get_duty(duty_id)
        if duty.status != CleaningDutyStatus.COMPLETED:
            raise ValidationError("Only duties recorded as done can be verified.")
        duty.status = CleaningDutyStatus.VERIFIED
        duty.verified_at = datetime.now().replace(microsecond=0)
        return self.duties.update(duty)

    def reject_duty(self, duty_id):
        duty = self.get_duty(duty_id)
        if duty.status != CleaningDutyStatus.COMPLETED:
            raise ValidationError("Only duties recorded as done can be sent back.")
        duty.status = CleaningDutyStatus.PENDING
        duty.completed_at = None
        return self.duties.update(duty)

    