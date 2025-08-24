"""User model for the Bank Management System."""

from datetime import datetime

class User:
    """User class representing bank customers and employees."""
    
    def __init__(self, user_id, first_name, last_name, email, phone, address, password, role="customer", created_at=None):
        """Initialize a new User.
        
        Args:
            user_id (str): Unique identifier for the user
            first_name (str): User's first name
            last_name (str): User's last name
            email (str): User's email address
            phone (str): User's phone number
            address (str): User's physical address
            password (str): User's password (should be stored securely in real applications)
            role (str, optional): User's role (customer or employee). Defaults to "customer".
        """
        self.user_id = user_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.address = address
        self.password = password  # In a real application, this should be hashed
        self.role = role
        self.accounts = []  # List of account IDs associated with this user
        self.created_at = created_at if created_at else datetime.now()
    
    @property
    def full_name(self):
        """Get the user's full name.
        
        Returns:
            str: User's full name (first name + last name)
        """
        return f"{self.first_name} {self.last_name}"
    
    def add_account(self, account_id):
        """Add an account to the user's list of accounts.
        
        Args:
            account_id (str): The ID of the account to add
        """
        if account_id not in self.accounts:
            self.accounts.append(account_id)
    
    def remove_account(self, account_id):
        """Remove an account from the user's list of accounts.
        
        Args:
            account_id (str): The ID of the account to remove
        
        Returns:
            bool: True if the account was removed, False if it wasn't found
        """
        if account_id in self.accounts:
            self.accounts.remove(account_id)
            return True
        return False
    
    def update_personal_info(self, **kwargs):
        """Update the user's personal information.
        
        Args:
            **kwargs: Keyword arguments for the fields to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key) and key not in ['user_id', 'accounts']:
                setattr(self, key, value)
    
    def to_dict(self):
        """Convert the user object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the user
        """
        return {
            'user_id': self.user_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'password': self.password,
            'role': self.role,
            'accounts': self.accounts,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a User object from a dictionary.
        
        Args:
            data (dict): Dictionary containing user data
        
        Returns:
            User: A new User object
        """
        user = cls(
            user_id=data['user_id'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data['phone'],
            address=data['address'],
            password=data['password'],
            role=data['role'],
            created_at=datetime.fromisoformat(data['created_at']) if 'created_at' in data else None
        )
        user.accounts = data.get('accounts', [])
        return user
    
    def __str__(self):
        """String representation of the User.
        
        Returns:
            str: String representation
        """
        return f"User(ID: {self.user_id}, Name: {self.full_name}, Role: {self.role})"