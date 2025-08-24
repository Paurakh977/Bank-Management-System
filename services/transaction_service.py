"""Transaction service for the Bank Management System.

This module handles transaction operations such as retrieving transaction history and generating reports.
"""

from datetime import datetime, timedelta
from models import Transaction
from services import  AccountService
from services.file_service import FileService # cricular import probelm
class TransactionService:
    """Service for handling transaction operations."""
    
    def __init__(self, file_service=None):
        """Initialize the TransactionService.
        
        Args:
            file_service (FileService, optional): File service for data persistence. 
                                                 If None, a new one will be created.
        """
        self.file_service = file_service if file_service else FileService()
    
    def get_transaction(self, transaction_id):
        """Get a transaction by ID.
        
        Args:
            transaction_id (str): Transaction ID
            
        Returns:
            Transaction: The transaction object or None if not found
        """
        transaction_data = self.file_service.load_entity("transactions", transaction_id)
        
        if not transaction_data:
            return None
        
        return Transaction.from_dict(transaction_data)
    
    def get_user_transactions(self, user_id, account_ids=None):
        """Get all transactions for a user across all or specific accounts.
        
        Args:
            user_id (str): User ID
            account_ids (list, optional): List of account IDs to filter by. Defaults to None.
            
        Returns:
            list: List of transaction objects
        """
        # If account_ids is provided, get transactions for those accounts
        if account_ids:
            transactions = []
            for account_id in account_ids:
                account_transactions = self.get_account_transactions(account_id)
                transactions.extend(account_transactions)
            return transactions
        
        # Otherwise, get all accounts for the user and then get their transactions
        account_service = AccountService(self.file_service)
        accounts = account_service.get_user_accounts(user_id)
        account_ids = [account.account_id for account in accounts]
        
        return self.get_user_transactions(user_id, account_ids)
    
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
    
    def get_transactions_by_date_range(self, account_id, start_date, end_date):
        """Get transactions for an account within a date range.
        
        Args:
            account_id (str): Account ID
            start_date (datetime): Start date (inclusive)
            end_date (datetime): End date (inclusive)
            
        Returns:
            list: List of transaction objects
        """
        # Get all transactions for the account
        all_transactions = self.get_account_transactions(account_id)
        
        # Filter by date range
        filtered_transactions = []
        for transaction in all_transactions:
            if start_date <= transaction.timestamp <= end_date:
                filtered_transactions.append(transaction)
        
        return filtered_transactions
    
    def get_transactions_by_type(self, account_id, transaction_type):
        """Get transactions for an account by type.
        
        Args:
            account_id (str): Account ID
            transaction_type (str): Transaction type (deposit, withdrawal, transfer)
            
        Returns:
            list: List of transaction objects
        """
        # Get all transactions for the account
        all_transactions = self.get_account_transactions(account_id)
        
        # Filter by transaction type
        filtered_transactions = []
        for transaction in all_transactions:
            if transaction.transaction_type == transaction_type:
                filtered_transactions.append(transaction)
        
        return filtered_transactions
    
    def generate_account_statement(self, account_id, start_date=None, end_date=None):
        """Generate an account statement for a specific period.
        
        Args:
            account_id (str): Account ID
            start_date (datetime, optional): Start date. Defaults to 30 days ago.
            end_date (datetime, optional): End date. Defaults to today.
            
        Returns:
            dict: Account statement data
        """
        # Set default date range if not provided
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # Get account details
        account_service = AccountService(self.file_service)
        account = account_service.get_account(account_id)
        
        if not account:
            raise ValueError(f"Account {account_id} not found")
        
        # Get transactions for the period
        transactions = self.get_transactions_by_date_range(account_id, start_date, end_date)
        
        # Calculate summary statistics
        total_deposits = sum(t.amount for t in transactions if t.is_deposit and t.destination_account_id == account_id)
        total_withdrawals = sum(t.amount for t in transactions if t.is_withdrawal and t.source_account_id == account_id)
        total_transfers_in = sum(t.amount for t in transactions if t.is_transfer and t.destination_account_id == account_id)
        total_transfers_out = sum(t.amount for t in transactions if t.is_transfer and t.source_account_id == account_id)
        
        # Create statement
        statement = {
            "account_id": account_id,
            "account_number": account.account_number,
            "account_type": account.account_type,
            "balance": account.balance,
            "start_date": start_date,
            "end_date": end_date,
            "transactions": [t.to_dict() for t in transactions],
            "summary": {
                "total_deposits": total_deposits,
                "total_withdrawals": total_withdrawals,
                "total_transfers_in": total_transfers_in,
                "total_transfers_out": total_transfers_out,
                "net_change": total_deposits + total_transfers_in - total_withdrawals - total_transfers_out
            }
        }
        
        return statement
    
    def deposit(self, account_id, amount, description=""):
        """Create a deposit transaction.
        
        Args:
            account_id (str): Account ID to deposit to
            amount (float): Amount to deposit
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            Transaction: The created transaction object
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If account is not found
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        # Get account and update balance
        account_service = AccountService(self.file_service)
        
        # Create and save transaction
        transaction_id = self.file_service.generate_id("transactions", "txn_")
        
        transaction = Transaction(
            transaction_id=transaction_id,
            transaction_type="deposit",
            amount=amount,
            destination_account_id=account_id,
            description=description
        )
        
        # Update account balance first
        if not account_service.deposit(account_id, amount, description):
            raise ValueError("Failed to update account balance")
        
        # Then save transaction
        success = self.file_service.save_entity("transactions", transaction.to_dict())
        return transaction if success else None
    
    def withdraw(self, account_id, amount, description=""):
        """Create a withdrawal transaction.
        
        Args:
            account_id (str): Account ID to withdraw from
            amount (float): Amount to withdraw
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            Transaction: The created transaction object
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If account is not found
            ValueError: If insufficient funds
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        # Get account and update balance
        from services.account_service import AccountService
        account_service = AccountService(self.file_service)
        
        # Create transaction
        transaction_id = self.file_service.generate_id("transactions", "txn_")
        
        transaction = Transaction(
            transaction_id=transaction_id,
            transaction_type="withdrawal",
            amount=amount,
            source_account_id=account_id,
            description=description
        )
        
        # Update account balance first
        if not account_service.withdraw(account_id, amount, description):
            raise ValueError("Failed to update account balance")
        
        # Then save transaction
        success = self.file_service.save_entity("transactions", transaction.to_dict())
        return transaction if success else None
    
    def transfer(self, source_account_id, destination_account_id, amount, description=""):
        """Create a transfer transaction.
        
        Args:
            source_account_id (str): Account ID to transfer from
            destination_account_id (str): Account ID to transfer to
            amount (float): Amount to transfer
            description (str, optional): Transaction description. Defaults to "".
            
        Returns:
            Transaction: The created transaction object
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If either account is not found
            ValueError: If insufficient funds in source account
        """
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        
        # Get accounts and update balances
        from services.account_service import AccountService
        account_service = AccountService(self.file_service)
        
        # Create transaction
        transaction_id = self.file_service.generate_id("transactions", "txn_")
        
        transaction = Transaction(
            transaction_id=transaction_id,
            transaction_type="transfer",
            amount=amount,
            source_account_id=source_account_id,
            destination_account_id=destination_account_id,
            description=description
        )
        
        # First withdraw from source
        if not account_service.withdraw(source_account_id, amount, f"Transfer to {destination_account_id}"):
            raise ValueError("Failed to withdraw from source account")
        
        # Then deposit to destination
        if not account_service.deposit(destination_account_id, amount, f"Transfer from {source_account_id}"):
            # If deposit fails, revert the withdrawal
            account_service.deposit(source_account_id, amount, "Failed transfer refund")
            raise ValueError("Failed to deposit to destination account")
        
        # Finally save transaction
        success = self.file_service.save_entity("transactions", transaction.to_dict())
        return transaction if success else None
    
    def search_transactions(self, query, account_id=None, user_id=None):
        """Search for transactions by description.
        
        Args:
            query (str): Search query
            account_id (str, optional): Account ID to limit search to. Defaults to None.
            user_id (str, optional): User ID to limit search to. Defaults to None.
            
        Returns:
            list: List of matching transaction objects
        """
        # Get transactions to search through
        transactions = []
        if account_id:
            transactions = self.get_account_transactions(account_id)
        elif user_id:
            transactions = self.get_user_transactions(user_id)
        else:
            # Get all transactions (could be expensive)
            transaction_datas = self.file_service.list_entities("transactions")
            transactions = [Transaction.from_dict(data) for data in transaction_datas]
        
        # Filter by query
        query = query.lower()
        filtered_transactions = []
        for transaction in transactions:
            if query in transaction.description.lower():
                filtered_transactions.append(transaction)
        
        return filtered_transactions