"""Input validation utilities for the Bank Management System.

This module provides functions for validating user input.
"""

import re
from datetime import datetime

def validate_required(value, field_name):
    """Validate that a required field is not empty.
    
    Args:
        value: Value to validate
        field_name (str): Name of the field for error message
        
    Raises:
        ValueError: If value is empty
    """
    if not value:
        raise ValueError(f"{field_name} is required")
    return value

def validate_email(email):
    """Validate email format.
    
    Args:
        email (str): Email address to validate
        
    Raises:
        ValueError: If email is invalid
    """
    pattern = r'^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValueError("Invalid email format")
    return email

def validate_phone(phone):
    """Validate phone number format.
    
    Args:
        phone (str): Phone number to validate
        
    Raises:
        ValueError: If phone number is invalid
    """
    # Remove any non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    # Check if the result has 10-15 digits
    if not (10 <= len(digits_only) <= 15):
        raise ValueError("Phone number must have 10-15 digits")
    return phone

def validate_password(password):
    """Validate password strength.
    
    Args:
        password (str): Password to validate
        
    Raises:
        ValueError: If password is too weak
    """
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    
    # Check for at least one uppercase letter, one lowercase letter, and one digit
    if not (re.search(r'[A-Z]', password) and 
            re.search(r'[a-z]', password) and 
            re.search(r'[0-9]', password)):
        raise ValueError("Password must contain at least one uppercase letter, one lowercase letter, and one digit")
    
    return password

def validate_amount(amount, min_value=0):
    """Validate that an amount is a positive number.
    
    Args:
        amount: Amount to validate
        min_value (float, optional): Minimum allowed value. Defaults to 0.
        
    Raises:
        ValueError: If amount is not a number or is less than min_value
    """
    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Amount must be a number")
    
    if amount < min_value:
        raise ValueError(f"Amount must be at least {min_value}")
    
    return amount

def validate_date(date_str):
    """Validate date string format.
    
    Args:
        date_str (str): Date string in format YYYY-MM-DD
        
    Raises:
        ValueError: If date string is invalid
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Invalid date format. Use YYYY-MM-DD")
    
    return date_str

def validate_account_number(account_number):
    """Validate account number format.
    
    Args:
        account_number (str): Account number to validate
        
    Raises:
        ValueError: If account number is invalid
    """
    if not account_number.isdigit() or len(account_number) != 10:
        raise ValueError("Account number must be 10 digits")
    
    return account_number

def validate_interest_rate(rate):
    """Validate interest rate.
    
    Args:
        rate (float): Interest rate to validate
        
    Raises:
        ValueError: If interest rate is invalid
    """
    try:
        rate = float(rate)
    except (ValueError, TypeError):
        raise ValueError("Interest rate must be a number")
    
    if not (0 <= rate <= 1):
        raise ValueError("Interest rate must be between 0 and 1 (0% to 100%)")
    
    return rate

def validate_term_months(term):
    """Validate loan term in months.
    
    Args:
        term (int): Term to validate
        
    Raises:
        ValueError: If term is invalid
    """
    try:
        term = int(term)
    except (ValueError, TypeError):
        raise ValueError("Term must be a whole number")
    
    if term <= 0:
        raise ValueError("Term must be positive")
    
    return term