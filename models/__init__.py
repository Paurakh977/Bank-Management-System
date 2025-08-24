"""Models package for the Bank Management System.

This package contains the data models used in the Bank Management System.
"""

# Import all model classes for easy access
from .account import Account, SavingsAccount,CurrentAccount,FixedDepositAccount
from .loan import Loan, PersonalLoan, HomeLoan, AutoLoan
from .transaction import Transaction
from .user import User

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