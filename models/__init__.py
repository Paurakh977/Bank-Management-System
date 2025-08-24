"""Models package for the Bank Management System.

This package contains the data models used in the Bank Management System.
"""

# Import all model classes for easy access
from .account import Account, CheckingAccount, SavingsAccount
from .loan import Loan, PersonalLoan, HomeLoan, AutoLoan
from .transaction import Transaction
from .user import User

# Define what should be imported with "from models import *"
__all__ = [
    'Account',
    'CheckingAccount',
    'SavingsAccount',
    'Loan',
    'PersonalLoan',
    'HomeLoan',
    'AutoLoan',
    'Transaction',
    'User'
]