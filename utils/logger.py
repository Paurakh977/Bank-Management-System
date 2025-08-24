"""Logging utility for the Bank Management System.

This module provides logging functionality for the application.
"""

import os
import logging
from datetime import datetime

class Logger:
    """Logger class for the Bank Management System."""
    
    def __init__(self, log_file=None):
        """Initialize the logger.
        
        Args:
            log_file (str, optional): Path to log file. If None, logs will be written to
                                      'logs/bank_system_{date}.log'. Defaults to None.
        """
        # Creating logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        # Set default log file if not provided
        if log_file is None:
            date_str = datetime.now().strftime("%Y%m%d")
            log_file = f"logs/bank_system_{date_str}.log"
        
        # Configure logger
        self.logger = logging.getLogger('bank_system')
        self.logger.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.ERROR)  # Only errors to console
        
        # Create formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message):
        """Log an info message.
        
        Args:
            message (str): Message to log
        """
        self.logger.info(message)
    
    def warning(self, message):
        """Log a warning message.
        
        Args:
            message (str): Message to log
        """
        self.logger.warning(message)
    
    def error(self, message):
        """Log an error message.
        
        Args:
            message (str): Message to log
        """
        self.logger.error(message)
    
    def critical(self, message):
        """Log a critical message.
        
        Args:
            message (str): Message to log
        """
        self.logger.critical(message)
    
    def debug(self, message):
        """Log a debug message.
        
        Args:
            message (str): Message to log
        """
        self.logger.debug(message)
    
    def log_transaction(self, transaction_type, amount, source=None, destination=None, status="success"):
        """Log a transaction.
        
        Args:
            transaction_type (str): Type of transaction
            amount (float): Transaction amount
            source (str, optional): Source account. Defaults to None.
            destination (str, optional): Destination account. Defaults to None.
            status (str, optional): Transaction status. Defaults to "success".
        """
        message = f"Transaction: {transaction_type}, Amount: ${amount:.2f}, Status: {status}"
        
        if source:
            message += f", Source: {source}"
        
        if destination:
            message += f", Destination: {destination}"
        
        self.info(message)
    
    def log_login(self, user_id, status="success"):
        """Log a login attempt.
        
        Args:
            user_id (str): User ID
            status (str, optional): Login status. Defaults to "success".
        """
        self.info(f"Login: {user_id}, Status: {status}")
    
    def log_account_creation(self, account_id, account_type, user_id):
        """Log account creation.
        
        Args:
            account_id (str): Account ID
            account_type (str): Account type
            user_id (str): User ID
        """
        self.info(f"Account Created: {account_id}, Type: {account_type}, User: {user_id}")
    
    def log_loan_application(self, loan_id, loan_type, amount, user_id):
        """Log loan application.
        
        Args:
            loan_id (str): Loan ID
            loan_type (str): Loan type
            amount (float): Loan amount
            user_id (str): User ID
        """
        self.info(f"Loan Application: {loan_id}, Type: {loan_type}, Amount: ${amount:.2f}, User: {user_id}")
    
    def log_error(self, error_type, details):
        """Log an error.
        
        Args:
            error_type (str): Type of error
            details (str): Error details
        """
        self.error(f"Error: {error_type}, Details: {details}")