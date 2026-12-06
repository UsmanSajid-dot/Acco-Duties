class RepairService:
    """Service for managing repairs."""
    
    def __init__(self, repair_repository):
        self.repair_repository = repair_repository

    def create_repair(self, repair_data):
        """Create a new repair."""
        return self.repair_repository.create(repair_data)

    def get_repair(self, repair_id):
        """Get a repair by ID."""
        return self.repair_repository.get(repair_id)

    def update_repair(self, repair_id, repair_data):
        """Update an existing repair."""
        return self.repair_repository.update(repair_id, repair_data)

    def delete_repair(self, repair_id):
        """Delete a repair by ID."""
        return self.repair_repository.delete(repair_id)
