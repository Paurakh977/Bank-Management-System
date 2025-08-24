"""Account service for the Bank Management System.

This module handles account operations such as creation, deposits, withdrawals, and transfers.
"""

from datetime import datetime
from models import Account, SavingsAccount, CurrentAccount, FixedDepositAccount, Transaction
from services.file_service import FileService

class AccountService:
    """Service for handling account operations."""
    
    def __init__(self, file_service=None):
        """Initialize the AccountService.
        
        Args:
            file_service (FileService, optional): File service for data persistence. 
                                                 If None, a new one will be created.
        """
        self.file_service = file_service if file_service else FileService()
    
    def create_account(self, user_id, account_type, initial_deposit=0.0, **kwargs):
        """Create a new account.
        
        Args:
            user_id (str): ID of the user who owns this account
            account_type (str): Type of account (savings, current, fixed_deposit)
            initial_deposit (float, optional): Initial deposit amount. Defaults to 0.0.
            **kwargs: Additional account parameters
            
        Returns:
            Account: The newly created account object or None if creation failed
            
        Raises:
            ValueError: If account type is invalid
            ValueError: If initial deposit is negative
        """
        if initial_deposit < 0:
            raise ValueError("Initial deposit cannot be negative")
        
        # Generate account ID and account number
        account_id = self.file_service.generate_id("accounts", "acc_")
        account_number = self._generate_account_number()
        
        # Create account based on type
        account = None
        if account_type == "savings":
            # Bank-defined savings interest rate (decimal)
            interest_rate = 0.03  
            account = SavingsAccount(
                account_id=account_id,
                user_id=user_id,
                account_number=account_number,
                balance=initial_deposit,
                interest_rate=interest_rate
            )
        elif account_type == "current":
            overdraft_limit = kwargs.get("overdraft_limit", 0.0)
            account = CurrentAccount(
                account_id=account_id,
                user_id=user_id,
                account_number=account_number,
                balance=initial_deposit,
                overdraft_limit=overdraft_limit
            )
        elif account_type == "fixed_deposit":
            interest_rate = kwargs.get("interest_rate", 0.05)  # Default 5%
            term_months = kwargs.get("term_months", 12)  # Default 12 months
            account = FixedDepositAccount(
                account_id=account_id,
                user_id=user_id,
                account_number=account_number,
                balance=initial_deposit,
                interest_rate=interest_rate,
                term_months=term_months
            )
        else:
            raise ValueError(f"Invalid account type: {account_type}")
        
        # Save account to file system
        success = self.file_service.save_entity("accounts", account.to_dict())
        
        # If initial deposit is greater than 0, create a deposit transaction
        if success and initial_deposit > 0:
            self._create_transaction("deposit", initial_deposit, None, account_id, "Initial deposit")
        
        return account if success else None
    
    def get_account(self, account_id):
        """Get an account by ID.
        
        Args:
            account_id (str): Account ID
            
        Returns:
            Account: The account object or None if not found
        """
        account_data = self.file_service.load_entity("accounts", account_id)
        
        if not account_data:
            return None
        
        # Create appropriate account type
        account_type = account_data.get("account_type")
        if account_type == "savings":
            return SavingsAccount.from_dict(account_data)
        elif account_type == "current":
            return CurrentAccount.from_dict(account_data)
        elif account_type == "fixed_deposit":
            return FixedDepositAccount.from_dict(account_data)
        else:
            return Account.from_dict(account_data)
    
    def get_user_accounts(self, user_id):
        """Get all accounts for a user.
        
        Args:
            user_id (str): User ID
            
        Returns:
            list: List of account objects
        """
        account_datas = self.file_service.find_entities_by_field("accounts", "user_id", user_id)
        accounts = []
        
        for account_data in account_datas:
            account_type = account_data.get("account_type")
            if account_type == "savings":
                accounts.append(SavingsAccount.from_dict(account_data))
            elif account_type == "current":
                accounts.append(CurrentAccount.from_dict(account_data))
            elif account_type == "fixed_deposit":
                accounts.append(FixedDepositAccount.from_dict(account_data))
            else:
                accounts.append(Account.from_dict(account_data))
        
        return accounts
    
    def deposit(self, account_id, amount, description=""):
        """Deposit money into an account.
        
        Args:
            account_id (str): Account ID
            amount (float): Amount to deposit
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            bool: True if deposit was successful
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If account is not found
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
            
        account = self.get_account(account_id)
        if not account:
            raise ValueError(f"Account {account_id} not found")
        
        # Perform deposit
        account.deposit(amount)
        
        # Save updated account
        account_updated = self.file_service.save_entity("accounts", account.to_dict())
        
        # Create transaction record
        transaction_created = self._create_transaction("deposit", amount, None, account_id, description)
        
        return account_updated and transaction_created
    
    def withdraw(self, account_id, amount, description=""):
        """Withdraw money from an account.
        
        Args:
            account_id (str): Account ID
            amount (float): Amount to withdraw
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            bool: True if withdrawal was successful
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If account is not found
            ValueError: If insufficient funds
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
            
        account = self.get_account(account_id)
        if not account:
            raise ValueError(f"Account {account_id} not found")
            
        if account.balance < amount:
            raise ValueError("Insufficient funds")
        
        # Perform withdrawal
        account.withdraw(amount)
        
        # Save updated account
        account_updated = self.file_service.save_entity("accounts", account.to_dict())
        
        # Create transaction record
        transaction_created = self._create_transaction("withdrawal", amount, account_id, None, description)
        
        return account_updated and transaction_created
    
    def transfer(self, source_account_id, destination_account_id, amount, description=""):
        """Transfer money between accounts.
        
        Args:
            source_account_id (str): Account ID to transfer from
            destination_account_id (str): Account ID to transfer to
            amount (float): Amount to transfer
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            bool: True if transfer was successful
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If either account is not found
            ValueError: If insufficient funds in source account
        """
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        
        source_account = self.get_account(source_account_id)
        if not source_account:
            raise ValueError(f"Source account {source_account_id} not found")
        
        destination_account = self.get_account(destination_account_id)
        if not destination_account:
            raise ValueError(f"Destination account {destination_account_id} not found")
        
        if source_account.balance < amount:
            raise ValueError("Insufficient funds in source account")
        
        # Perform withdrawal from source account
        source_account.withdraw(amount)
        
        # Perform deposit to destination account
        destination_account.deposit(amount)
        
        # Save updated accounts
        source_updated = self.file_service.save_entity("accounts", source_account.to_dict())
        destination_updated = self.file_service.save_entity("accounts", destination_account.to_dict())
        
        # Create transaction record
        transaction_created = self._create_transaction("transfer", amount, source_account_id, destination_account_id, description)
        
        return source_updated and destination_updated and transaction_created
    
    def close_account(self, account_id):
        """Close an account.
        
        Args:
            account_id (str): Account ID
            
        Returns:
            bool: True if account was closed successfully
            
        Raises:
            ValueError: If account is not found
            ValueError: If account balance is not zero
        """
        account = self.get_account(account_id)
        if not account:
            raise ValueError(f"Account {account_id} not found")
        
        # Close the account
        account.close_account()
        
        # Save updated account
        return self.file_service.save_entity("accounts", account.to_dict())
    
    def get_account_transactions(self, account_id):
        """Get all transactions for an account.
        
        Args:
            account_id (str): Account ID
            
        Returns:
            list: List of transaction objects
        """
        # Find transactions where account is source or destination
        source_transactions = self.file_service.find_entities_by_field("transactions", "source_account_id", account_id)
        destination_transactions = self.file_service.find_entities_by_field("transactions", "destination_account_id", account_id)
        
        # Combine and convert to Transaction objects
        transaction_datas = source_transactions + destination_transactions
        transactions = [Transaction.from_dict(data) for data in transaction_datas]
        
        # Sort by timestamp (newest first)
        transactions.sort(key=lambda t: t.timestamp, reverse=True)
        
        return transactions
    
    def _create_transaction(self, transaction_type, amount, source_account_id, destination_account_id, description=""):
        """Create a transaction record.
        
        Args:
            transaction_type (str): Type of transaction (deposit, withdrawal, transfer)
            amount (float): Transaction amount
            source_account_id (str): Source account ID (None for deposits)
            destination_account_id (str): Destination account ID (None for withdrawals)
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            bool: True if transaction was created successfully
        """
        # Generate transaction ID
        transaction_id = self.file_service.generate_id("transactions", "txn_")
        
        # Create transaction
        transaction = Transaction(
            transaction_id=transaction_id,
            transaction_type=transaction_type,
            amount=amount,
            source_account_id=source_account_id,
            destination_account_id=destination_account_id,
            description=description
        )
        
        # Save transaction to file system
        transaction_saved = self.file_service.save_entity("transactions", transaction.to_dict())
        
        # Update account transaction history
        if transaction_saved:
            if source_account_id:
                source_account = self.get_account(source_account_id)
                if source_account:
                    source_account.add_transaction(transaction_id)
                    self.file_service.save_entity("accounts", source_account.to_dict())
            
            if destination_account_id:
                destination_account = self.get_account(destination_account_id)
                if destination_account:
                    destination_account.add_transaction(transaction_id)
                    self.file_service.save_entity("accounts", destination_account.to_dict())
        
        return transaction_saved
    
    def _generate_account_number(self):
        """Generate a unique account number.
        
        Returns:
            str: A unique account number
        """
        import random
        # Generate a 10-digit account number
        while True:
            account_number = ''.join([str(random.randint(0, 9)) for _ in range(10)])
            
            # Check if account number already exists
            existing = self.file_service.find_entities_by_field("accounts", "account_number", account_number)
            if not existing:
                return account_number