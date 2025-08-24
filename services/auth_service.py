"""Authentication service for the Bank Management System.

This module handles user authentication, registration, and password management.
"""

import hashlib
import os
from models import User
from services.file_service import FileService

class AuthService:
    """Service for handling user authentication and registration."""
    
    def __init__(self, file_service=None):
        """Initialize the AuthService.
        
        Args:
            file_service (FileService, optional): File service for data persistence. 
                                                 If None, a new one will be created.
        """
        self.file_service = file_service if file_service else FileService()
    
    def register_user(self, first_name, last_name, email, phone, address, password, role="customer"):
        """Register a new user.
        
        Args:
            first_name (str): User's first name
            last_name (str): User's last name
            email (str): User's email address
            phone (str): User's phone number
            address (str): User's physical address
            password (str): User's password
            role (str, optional): User's role. Defaults to "customer".
            
        Returns:
            User: The newly created user object or None if registration failed
            
        Raises:
            ValueError: If email is already registered
        """
        # Check if email is already registered
        existing_users = self.file_service.find_entities_by_field("users", "email", email)
        if existing_users:
            raise ValueError(f"Email {email} is already registered")
        
        # Generate user ID
        user_id = self.file_service.generate_id("users", "usr_")
        
        # Hash the password
        hashed_password = self._hash_password(password)
        
        # Create new user
        user = User(
            user_id=user_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=address,
            password=hashed_password,
            role=role
        )
        
        # Save user to file system
        success = self.file_service.save_entity("users", user.to_dict())
        
        return user if success else None
    
    def login(self, email, password):
        """Authenticate a user.
        
        Args:
            email (str): User's email address
            password (str): User's password
            
        Returns:
            User: The authenticated user object or None if authentication failed
        """
        # Find user by email
        users = self.file_service.find_entities_by_field("users", "email", email)
        
        if not users:
            return None
        
        user_data = users[0]
        
        # Verify password
        if self._verify_password(password, user_data["password"]):
            return User.from_dict(user_data)
        
        return None
    
    def get_user_by_id(self, user_id):
        """Get a user by ID.
        
        Args:
            user_id (str): User ID
            
        Returns:
            User: The user object or None if not found
        """
        user_data = self.file_service.load_entity("users", user_id)
        
        if user_data:
            return User.from_dict(user_data)
        
        return None
    
    def update_user(self, user):
        """Update a user's information.
        
        Args:
            user (User): User object with updated information
            
        Returns:
            bool: True if update was successful
        """
        return self.file_service.save_entity("users", user.to_dict())
    
    def change_password(self, user_id, old_password, new_password):
        """Change a user's password.
        
        Args:
            user_id (str): User ID
            old_password (str): Current password
            new_password (str): New password
            
        Returns:
            bool: True if password change was successful
            
        Raises:
            ValueError: If old password is incorrect
        """
        user_data = self.file_service.load_entity("users", user_id)
        
        if not user_data:
            return False
        
        # Verify old password
        if not self._verify_password(old_password, user_data["password"]):
            raise ValueError("Current password is incorrect")
        
        # Hash new password
        user_data["password"] = self._hash_password(new_password)
        
        # Save updated user
        return self.file_service.save_entity("users", user_data)
    
    def _hash_password(self, password):
        """Hash a password using SHA-256.
        
        Args:
            password (str): Password to hash
            
        Returns:
            str: Hashed password
        """
        # In a real application, use a more secure method with salt
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _verify_password(self, password, hashed_password):
        """Verify a password against a hash.
        
        Args:
            password (str): Password to verify
            hashed_password (str): Hashed password to compare against
            
        Returns:
            bool: True if password matches hash
        """
        return self._hash_password(password) == hashed_password