"""Account models for the Bank Management System."""

from datetime import datetime

class Account:
    """Base Account class representing a bank account."""
    
    def __init__(self, account_id, user_id, account_number, balance=0.0, account_type="standard", status="active", created_at=None):
        """Initialize a new Account.
        
        Args:
            account_id (str): Unique identifier for the account
            user_id (str): ID of the user who owns this account
            account_number (str): Unique account number
            balance (float, optional): Initial balance. Defaults to 0.0.
            account_type (str, optional): Type of account. Defaults to "standard".
            status (str, optional): Account status. Defaults to "active".
            created_at (datetime, optional): Account creation date. Defaults to current time.
        """
        self.account_id = account_id
        self.user_id = user_id
        self.account_number = account_number
        self.balance = balance
        self.account_type = account_type
        self.status = status
        self.created_at = created_at if created_at else datetime.now()
        self.transaction_history = []  # List of transaction IDs
    
    def deposit(self, amount):
        """Deposit money into the account.
        
        Args:
            amount (float): Amount to deposit
            
        Returns:
            bool: True if deposit was successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        self.balance += amount
        return True
    
    def withdraw(self, amount):
        """Withdraw money from the account.
        
        Args:
            amount (float): Amount to withdraw
            
        Returns:
            bool: True if withdrawal was successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If insufficient funds
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        
        self.balance -= amount
        return True
    
    def add_transaction(self, transaction_id):
        """Add a transaction to the account's history.
        
        Args:
            transaction_id (str): ID of the transaction to add
        """
        self.transaction_history.append(transaction_id)
    
    def close_account(self):
        """Close the account.
        
        Returns:
            bool: True if account was closed successfully
            
        Raises:
            ValueError: If account balance is not zero
        """
        if self.balance != 0:
            raise ValueError("Cannot close account with non-zero balance")
        
        self.status = "closed"
        return True
    
    def to_dict(self):
        """Convert the account object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the account
        """
        return {
            'account_id': self.account_id,
            'user_id': self.user_id,
            'account_number': self.account_number,
            'balance': self.balance,
            'account_type': self.account_type,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'transaction_history': self.transaction_history
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create an Account object from a dictionary.
        
        Args:
            data (dict): Dictionary containing account data
        
        Returns:
            Account: A new Account object
        """
        created_at = datetime.fromisoformat(data['created_at']) if isinstance(data['created_at'], str) else data['created_at']
        
        account = cls(
            account_id=data['account_id'],
            user_id=data['user_id'],
            account_number=data['account_number'],
            balance=data['balance'],
            account_type=data['account_type'],
            status=data['status'],
            created_at=created_at
        )
        account.transaction_history = data.get('transaction_history', [])
        return account
    
    def __str__(self):
        """String representation of the Account.
        
        Returns:
            str: String representation
        """
        return f"Account(ID: {self.account_id}, Number: {self.account_number}, Balance: ${self.balance:.2f}, Type: {self.account_type})"


class SavingsAccount(Account):
    """Savings Account class that extends the base Account class."""
    
    def __init__(self, account_id, user_id, account_number, balance=0.0, interest_rate=0.01, status="active", created_at=None):
        """Initialize a new Savings Account.
        
        Args:
            account_id (str): Unique identifier for the account
            user_id (str): ID of the user who owns this account
            account_number (str): Unique account number
            balance (float, optional): Initial balance. Defaults to 0.0.
            interest_rate (float, optional): Annual interest rate. Defaults to 0.01 (1%).
            status (str, optional): Account status. Defaults to "active".
            created_at (datetime, optional): Account creation date. Defaults to current time.
        """
        super().__init__(account_id, user_id, account_number, balance, "savings", status, created_at)
        self.interest_rate = interest_rate
        self.minimum_balance = 100.0  # Minimum balance requirement
    
    def withdraw(self, amount):
        """Withdraw money from the savings account with minimum balance check.
        
        Args:
            amount (float): Amount to withdraw
            
        Returns:
            bool: True if withdrawal was successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If withdrawal would bring balance below minimum
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if self.balance - amount < self.minimum_balance:
            raise ValueError(f"Cannot withdraw: Balance would fall below minimum requirement of ${self.minimum_balance:.2f}")
        
        self.balance -= amount
        return True
    
    def apply_interest(self):
        """Apply interest to the savings account.
        
        Returns:
            float: Amount of interest added
        """
        interest_amount = self.balance * self.interest_rate
        self.balance += interest_amount
        return interest_amount
    
    def to_dict(self):
        """Convert the savings account object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the savings account
        """
        data = super().to_dict()
        data['interest_rate'] = self.interest_rate
        data['minimum_balance'] = self.minimum_balance
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Create a SavingsAccount object from a dictionary.
        
        Args:
            data (dict): Dictionary containing savings account data
        
        Returns:
            SavingsAccount: A new SavingsAccount object
        """
        created_at = datetime.fromisoformat(data['created_at']) if isinstance(data['created_at'], str) else data['created_at']
        
        # Normalize legacy interest rates stored as percentages (e.g., 2.0 for 2%)
        ir = data['interest_rate']
        if ir > 1:
            ir = ir / 100.0
        
        account = cls(
            account_id=data['account_id'],
            user_id=data['user_id'],
            account_number=data['account_number'],
            balance=data['balance'],
            interest_rate=ir,
            status=data['status'],
            created_at=created_at
        )
        account.minimum_balance = data.get('minimum_balance', 100.0)
        account.transaction_history = data.get('transaction_history', [])
        return account


class CurrentAccount(Account):
    """Current Account class that extends the base Account class."""
    
    def __init__(self, account_id, user_id, account_number, balance=0.0, overdraft_limit=0.0, status="active", created_at=None):
        """Initialize a new Current Account.
        
        Args:
            account_id (str): Unique identifier for the account
            user_id (str): ID of the user who owns this account
            account_number (str): Unique account number
            balance (float, optional): Initial balance. Defaults to 0.0.
            overdraft_limit (float, optional): Maximum overdraft allowed. Defaults to 0.0.
            status (str, optional): Account status. Defaults to "active".
            created_at (datetime, optional): Account creation date. Defaults to current time.
        """
        super().__init__(account_id, user_id, account_number, balance, "current", status, created_at)
        self.overdraft_limit = overdraft_limit
    
    def withdraw(self, amount):
        """Withdraw money from the current account with overdraft support.
        
        Args:
            amount (float): Amount to withdraw
            
        Returns:
            bool: True if withdrawal was successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If withdrawal would exceed overdraft limit
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > (self.balance + self.overdraft_limit):
            raise ValueError(f"Cannot withdraw: Would exceed overdraft limit of ${self.overdraft_limit:.2f}")
        
        self.balance -= amount
        return True
    
    def to_dict(self):
        """Convert the current account object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the current account
        """
        data = super().to_dict()
        data['overdraft_limit'] = self.overdraft_limit
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Create a CurrentAccount object from a dictionary.
        
        Args:
            data (dict): Dictionary containing current account data
        
        Returns:
            CurrentAccount: A new CurrentAccount object
        """
        created_at = datetime.fromisoformat(data['created_at']) if isinstance(data['created_at'], str) else data['created_at']
        
        account = cls(
            account_id=data['account_id'],
            user_id=data['user_id'],
            account_number=data['account_number'],
            balance=data['balance'],
            overdraft_limit=data['overdraft_limit'],
            status=data['status'],
            created_at=created_at
        )
        account.transaction_history = data.get('transaction_history', [])
        return account


class FixedDepositAccount(Account):
    """Fixed Deposit Account class that extends the base Account class."""
    
    def __init__(self, account_id, user_id, account_number, balance=0.0, interest_rate=0.05, term_months=12, 
                 maturity_date=None, status="active", created_at=None):
        """Initialize a new Fixed Deposit Account.
        
        Args:
            account_id (str): Unique identifier for the account
            user_id (str): ID of the user who owns this account
            account_number (str): Unique account number
            balance (float, optional): Initial balance. Defaults to 0.0.
            interest_rate (float, optional): Annual interest rate. Defaults to 0.05 (5%).
            term_months (int, optional): Term length in months. Defaults to 12.
            maturity_date (datetime, optional): Date when the FD matures. Defaults to None.
            status (str, optional): Account status. Defaults to "active".
            created_at (datetime, optional): Account creation date. Defaults to current time.
        """
        super().__init__(account_id, user_id, account_number, balance, "fixed_deposit", status, created_at)
        self.interest_rate = interest_rate
        self.term_months = term_months
        
        # Calculate maturity date if not provided
        if maturity_date is None and created_at is not None:
            # Simple calculation - in real app would be more precise
            self.maturity_date = datetime.fromtimestamp(
                created_at.timestamp() + (term_months * 30 * 24 * 60 * 60)  # Approximate months to seconds
            )
        else:
            self.maturity_date = maturity_date
    
    def withdraw(self, amount):
        """Withdraw money from the fixed deposit account.
        
        Args:
            amount (float): Amount to withdraw
            
        Returns:
            bool: True if withdrawal was successful, False otherwise
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If trying to withdraw before maturity date
        """
        if datetime.now() < self.maturity_date:
            raise ValueError("Cannot withdraw from fixed deposit before maturity date")
        
        return super().withdraw(amount)
    
    def calculate_maturity_amount(self):
        """Calculate the maturity amount based on principal, interest rate, and term.
        
        Returns:
            float: The estimated maturity amount
        """
        # Simple interest calculation (in real app would use compound interest)
        interest = self.balance * self.interest_rate * (self.term_months / 12)
        return self.balance + interest
    
    def to_dict(self):
        """Convert the fixed deposit account object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the fixed deposit account
        """
        data = super().to_dict()
        data['interest_rate'] = self.interest_rate
        data['term_months'] = self.term_months
        data['maturity_date'] = self.maturity_date.isoformat() if self.maturity_date else None
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Create a FixedDepositAccount object from a dictionary.
        
        Args:
            data (dict): Dictionary containing fixed deposit account data
        
        Returns:
            FixedDepositAccount: A new FixedDepositAccount object
        """
        created_at = datetime.fromisoformat(data['created_at']) if isinstance(data['created_at'], str) else data['created_at']
        
        # Normalize legacy interest rates stored as percentages
        ir = data['interest_rate']
        if ir > 1:
            ir = ir / 100.0
        
        account = cls(
            account_id=data['account_id'],
            user_id=data['user_id'],
            account_number=data['account_number'],
            balance=data['balance'],
            interest_rate=ir,
            term_months=data['term_months'],
            status=data['status'],
            created_at=created_at
        )
        account.maturity_date = datetime.fromisoformat(data['maturity_date']) if data.get('maturity_date') else None
        account.transaction_history = data.get('transaction_history', [])
        return account