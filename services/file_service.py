"""File service for the Bank Management System.

This module handles data persistence using the file system as a database.
"""

import os
import json
from datetime import datetime

class FileService:
    """Service for handling file operations and data persistence."""
    
    def __init__(self, data_dir="data"):
        """Initialize the FileService.
        
        Args:
            data_dir (str, optional): Directory for data storage. Defaults to "data".
        """
        self.data_dir = data_dir
        self.ensure_data_directories()
    
    def ensure_data_directories(self):
        """Ensure that all required data directories exist."""
        directories = [
            os.path.join(self.data_dir, "users"),
            os.path.join(self.data_dir, "accounts"),
            os.path.join(self.data_dir, "transactions"),
            os.path.join(self.data_dir, "loans")
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def _get_file_path(self, entity_type, entity_id):
        """Get the file path for an entity.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            entity_id (str): ID of the entity
            
        Returns:
            str: File path for the entity
        """
        return os.path.join(self.data_dir, entity_type, f"{entity_id}.json")
    
    def save_entity(self, entity_type, entity_data):
        """Save an entity to the file system.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            entity_data (dict): Entity data to save
            
        Returns:
            bool: True if save was successful
            
        Raises:
            ValueError: If entity_data doesn't have an ID field
        """
        # Determine the ID field based on entity type
        id_field_map = {
            "users": "user_id",
            "accounts": "account_id",
            "transactions": "transaction_id",
            "loans": "loan_id"
        }
        
        id_field = id_field_map.get(entity_type)
        if not id_field or id_field not in entity_data:
            raise ValueError(f"Entity data must have a valid ID field for {entity_type}")
        
        entity_id = entity_data[id_field]
        file_path = self._get_file_path(entity_type, entity_id)
        
        # Convert datetime objects to ISO format strings for JSON serialization
        entity_data_copy = self._prepare_for_serialization(entity_data)
        
        try:
            with open(file_path, 'w') as file:
                json.dump(entity_data_copy, file, indent=2)
            return True
        except Exception as e:
            print(f"Error saving {entity_type} {entity_id}: {str(e)}")
            return False
    
    def load_entity(self, entity_type, entity_id):
        """Load an entity from the file system.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            entity_id (str): ID of the entity
            
        Returns:
            dict: Entity data or None if not found
        """
        file_path = self._get_file_path(entity_type, entity_id)
        
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r') as file:
                return json.load(file)
        except Exception as e:
            print(f"Error loading {entity_type} {entity_id}: {str(e)}")
            return None
    
    def delete_entity(self, entity_type, entity_id):
        """Delete an entity from the file system.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            entity_id (str): ID of the entity
            
        Returns:
            bool: True if deletion was successful or file didn't exist
        """
        file_path = self._get_file_path(entity_type, entity_id)
        
        if not os.path.exists(file_path):
            return True
        
        try:
            os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error deleting {entity_type} {entity_id}: {str(e)}")
            return False
    
    def list_entities(self, entity_type):
        """List all entities of a specific type.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            
        Returns:
            list: List of entity IDs
        """
        directory = os.path.join(self.data_dir, entity_type)
        
        if not os.path.exists(directory):
            return []
        
        try:
            # Get all JSON files in the directory
            files = [f for f in os.listdir(directory) if f.endswith('.json')]
            # Extract entity IDs from filenames
            entity_ids = [os.path.splitext(f)[0] for f in files]
            return entity_ids
        except Exception as e:
            print(f"Error listing {entity_type}: {str(e)}")
            return []
    
    def load_all_entities(self, entity_type):
        """Load all entities of a specific type.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            
        Returns:
            list: List of entity data dictionaries
        """
        entity_ids = self.list_entities(entity_type)
        entities = []
        
        for entity_id in entity_ids:
            entity_data = self.load_entity(entity_type, entity_id)
            if entity_data:
                entities.append(entity_data)
        
        return entities
    
    def find_entities_by_field(self, entity_type, field, value):
        """Find entities by a specific field value.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            field (str): Field to search
            value: Value to match
            
        Returns:
            list: List of matching entity data dictionaries
        """
        all_entities = self.load_all_entities(entity_type)
        return [entity for entity in all_entities if entity.get(field) == value]
    
    def _prepare_for_serialization(self, data):
        """Prepare data for JSON serialization by handling non-serializable types.
        
        Args:
            data: Data to prepare (dict, list, or other)
            
        Returns:
            Data with non-serializable types converted to serializable types
        """
        if isinstance(data, dict):
            return {k: self._prepare_for_serialization(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._prepare_for_serialization(item) for item in data]
        elif isinstance(data, datetime):
            return data.isoformat()
        else:
            return data
    
    def generate_id(self, entity_type, prefix=""):
        """Generate a unique ID for an entity.
        
        Args:
            entity_type (str): Type of entity (users, accounts, transactions, loans)
            prefix (str, optional): Prefix for the ID. Defaults to "".
            
        Returns:
            str: A unique ID
        """
        timestamp = int(datetime.now().timestamp() * 1000)
        existing_ids = self.list_entities(entity_type)
        
        # Try with timestamp first
        new_id = f"{prefix}{timestamp}"
        if new_id not in existing_ids:
            return new_id
        
        # If collision, add a random suffix
        import random
        suffix = random.randint(1000, 9999)
        return f"{prefix}{timestamp}_{suffix}"