from dataclasses import dataclass
from tracker.services.resident_service import ResidentService
from tracker.services.property_service import PropertyService
from tracker.services.repair_service import RepairService

@dataclass
class Services:
    """Container for all services in the application."""
    resident: ResidentService
    property: PropertyService
    repair: RepairService