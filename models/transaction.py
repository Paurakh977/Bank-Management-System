"""Transaction model for the Bank Management System."""

from datetime import datetime

class Transaction:
    """Transaction class representing bank transactions."""
    
    def __init__(self, transaction_id, transaction_type, amount, timestamp=None, 
                 source_account_id=None, destination_account_id=None, description="", status="completed"):
        """Initialize a new Transaction.
        
        Args:
            transaction_id (str): Unique identifier for the transaction
            transaction_type (str): Type of transaction (deposit, withdrawal, transfer)
            amount (float): Transaction amount
            timestamp (datetime, optional): Transaction timestamp. Defaults to current time.
            source_account_id (str, optional): ID of the source account. Defaults to None.
            destination_account_id (str, optional): ID of the destination account. Defaults to None.
            description (str, optional): Transaction description. Defaults to "".
            status (str, optional): Transaction status. Defaults to "completed".
        """
        self.transaction_id = transaction_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.timestamp = timestamp if timestamp else datetime.now()
        self.source_account_id = source_account_id
        self.destination_account_id = destination_account_id
        self.description = description
        self.status = status
    
    @property
    def is_transfer(self):
        """Check if the transaction is a transfer between accounts.
        
        Returns:
            bool: True if transaction is a transfer, False otherwise
        """
        return self.transaction_type == "transfer" and self.source_account_id and self.destination_account_id
    
    @property
    def is_deposit(self):
        """Check if the transaction is a deposit.
        
        Returns:
            bool: True if transaction is a deposit, False otherwise
        """
        return self.transaction_type == "deposit"
    
    @property
    def is_withdrawal(self):
        """Check if the transaction is a withdrawal.
        
        Returns:
            bool: True if transaction is a withdrawal, False otherwise
        """
        return self.transaction_type == "withdrawal"
    
    def to_dict(self):
        """Convert the transaction object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the transaction
        """
        return {
            'transaction_id': self.transaction_id,
            'transaction_type': self.transaction_type,
            'amount': self.amount,
            'timestamp': self.timestamp.isoformat(),
            'source_account_id': self.source_account_id,
            'destination_account_id': self.destination_account_id,
            'description': self.description,
            'status': self.status
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a Transaction object from a dictionary.
        
        Args:
            data (dict): Dictionary containing transaction data
        
        Returns:
            Transaction: A new Transaction object
        """
        timestamp = datetime.fromisoformat(data['timestamp']) if isinstance(data['timestamp'], str) else data['timestamp']
        
        return cls(
            transaction_id=data['transaction_id'],
            transaction_type=data['transaction_type'],
            amount=data['amount'],
            timestamp=timestamp,
            source_account_id=data.get('source_account_id'),
            destination_account_id=data.get('destination_account_id'),
            description=data.get('description', ''),
            status=data.get('status', 'completed')
        )
    
    @property
    def transaction_date(self):
        """Alias property for timestamp for backward compatibility.
        
        Returns:
            datetime: Transaction date
        """
        return self.timestamp
    
    def __str__(self):
        """String representation of the Transaction.
        
        Returns:
            str: String representation
        """
        if self.is_transfer:
            return f"Transaction(ID: {self.transaction_id}, Type: Transfer, Amount: ${self.amount:.2f}, From: {self.source_account_id}, To: {self.destination_account_id})"
        elif self.is_deposit:
            return f"Transaction(ID: {self.transaction_id}, Type: Deposit, Amount: ${self.amount:.2f}, To: {self.destination_account_id})"
        elif self.is_withdrawal:
            return f"Transaction(ID: {self.transaction_id}, Type: Withdrawal, Amount: ${self.amount:.2f}, From: {self.source_account_id})"
        else:
            return f"Transaction(ID: {self.transaction_id}, Type: {self.transaction_type}, Amount: ${self.amount:.2f})"