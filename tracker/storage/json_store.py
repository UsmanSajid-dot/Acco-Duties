# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
import json
import os

class JsonStore:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = self.load()

    def load(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                return json.load(f)
        else:
            return {
                "schema_version" : 1,
                "last_ids" : {},
                "resident" : {}
            }

    def save(self):
        folder = os.path.dirname(self.file_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        tmp_file_path = self.file_path + ".tmp"

        with open(tmp_file_path, 'w') as f:
            json.dump(self.data, f, indent=2)
        os.replace(tmp_file_path, self.file_path)


    def insert(self, table, record):
        """Give the record a new ID, store it, save it, and return the ID."""
        new_id = self.next_id(table)
        record[f"{table}_id"] = new_id
        self.data.setdefault(table, {})[str(new_id)] = record
        self.save()
        return new_id

    def next_id(self,table):
        """Return the next id for a table and increment the counter."""
        if table not in self.data["last_ids"]:
            self.data["last_ids"][table] = 1
        else:
            self.data["last_ids"][table] += 1
        return self.data["last_ids"][table] 

    def get_all(self, table):
        """Return all records for a table."""
        return self.data.get(table, {}).values()

    def get(self, table, record_id):
        """Return a single record by ID."""
        return self.data.get(table, {}).get(str(record_id)) 

    def delete(self, table, record_id):
        """Delete a single record by ID."""
        if str(record_id) in self.data.get(table, {}):
            del self.data[table][str(record_id)]
            self.save()
            return True
        return False

    def update(self, table, record_id, record):
        """Replace an existing record and save. Returns False if it doesn't exist."""
        key = str(record_id)
        if key not in self.data.get(table, {}):
            return False
        self.data[table][key] = record
        self.save()
        return True