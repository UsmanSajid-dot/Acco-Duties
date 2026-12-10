# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
from dataclasses import dataclass
from tracker.services.resident_service import ResidentService
from tracker.services.property_service import PropertyService
from tracker.services.repair_service import RepairService
from tracker.services.rota_service import RotaService

@dataclass
class Services:
    """Container for all services in the application."""
    resident: ResidentService
    property: PropertyService
    repair: RepairService
    rota: RotaService
