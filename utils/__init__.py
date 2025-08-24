"""Utilities package for the Bank Management System.

This package contains utility functions and helper classes used throughout the Bank Management System.
"""

# Import utility functions and classes for easy access
from .helpers import format_currency, get_user_input, display_menu
from .logger import setup_logger
from .validators import validate_email, validate_phone, validate_amount

# Define what should be imported with "from utils import *"
__all__ = [
    'format_currency',
    'get_user_input',
    'display_menu',
    'setup_logger',
    'validate_email',
    'validate_phone',
    'validate_amount'
]