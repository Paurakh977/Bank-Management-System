"""Helper utilities for the Bank Management System.

This module provides common utility functions used across the application.
"""

import os
import re
import json
from datetime import datetime

def validate_email(email):
    """Validate email format.
    
    Args:
        email (str): Email address to validate
        
    Returns:
        bool: True if email is valid, False otherwise
    """
    pattern = r'^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_phone(phone):
    """Validate phone number format.
    
    Args:
        phone (str): Phone number to validate
        
    Returns:
        bool: True if phone number is valid, False otherwise
    """
    # Remove any non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    # Check if the result has 10-15 digits
    return 10 <= len(digits_only) <= 15

def format_currency(amount):
    """Format amount as currency.
    
    Args:
        amount (float): Amount to format
        
    Returns:
        str: Formatted currency string
    """
    return f"${amount:.2f}"

def format_date(date):
    """Format date as string.
    
    Args:
        date (datetime): Date to format
        
    Returns:
        str: Formatted date string
    """
    return date.strftime("%Y-%m-%d")

def parse_date(date_str):
    """Parse date string to datetime object.
    
    Args:
        date_str (str): Date string in format YYYY-MM-DD
        
    Returns:
        datetime: Parsed datetime object
        
    Raises:
        ValueError: If date string is invalid
    """
    return datetime.strptime(date_str, "%Y-%m-%d")

def calculate_interest(principal, rate, time_years):
    """Calculate simple interest.
    
    Args:
        principal (float): Principal amount
        rate (float): Annual interest rate (decimal)
        time_years (float): Time in years
        
    Returns:
        float: Interest amount
    """
    return principal * rate * time_years

def calculate_compound_interest(principal, rate, time_years, compounds_per_year=12):
    """Calculate compound interest.
    
    Args:
        principal (float): Principal amount
        rate (float): Annual interest rate (decimal)
        time_years (float): Time in years
        compounds_per_year (int, optional): Number of times interest is compounded per year. Defaults to 12.
        
    Returns:
        float: Final amount after compound interest
    """
    return principal * (1 + rate / compounds_per_year) ** (compounds_per_year * time_years)

def calculate_monthly_payment(principal, rate, term_months):
    """Calculate monthly payment for a loan.
    
    Args:
        principal (float): Principal amount
        rate (float): Annual interest rate (decimal)
        term_months (int): Loan term in months
        
    Returns:
        float: Monthly payment amount
    """
    # Convert annual rate to monthly
    monthly_rate = rate / 12
    
    # If rate is zero, simple division
    if rate == 0:
        return principal / term_months
    
    # Otherwise use the loan payment formula
    return principal * (monthly_rate * (1 + monthly_rate) ** term_months) / ((1 + monthly_rate) ** term_months - 1)

def generate_random_string(length=10):
    """Generate a random alphanumeric string.
    
    Args:
        length (int, optional): Length of the string. Defaults to 10.
        
    Returns:
        str: Random string
    """
    import random
    import string
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def serialize_datetime(obj):
    """JSON serializer for datetime objects.
    
    Args:
        obj: Object to serialize
        
    Returns:
        str: ISO format string if obj is datetime, otherwise raises TypeError
    """
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

def save_json(data, filepath):
    """Save data to JSON file.
    
    Args:
        data: Data to save
        filepath (str): Path to save file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, default=serialize_datetime, indent=2)
        return True
    except Exception as e:
        print(f"Error saving JSON: {e}")
        return False

def load_json(filepath):
    """Load data from JSON file.
    
    Args:
        filepath (str): Path to load file from
        
    Returns:
        dict: Loaded data or None if file doesn't exist
    """
    if not os.path.exists(filepath):
        return None
    
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON: {e}")
        return None