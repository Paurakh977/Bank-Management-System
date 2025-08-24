"""User Interface package for the Bank Management System.

This package contains modules for the user interface of the Bank Management System.
"""

# Import UI classes for easy access
from .cli import CLI

# Define what should be imported with "from ui import *"
__all__ = [
    'CLI'
]