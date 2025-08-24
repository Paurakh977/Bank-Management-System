"""Loan model for the Bank Management System."""

from datetime import datetime

class Loan:
    """Loan class representing bank loans."""
    
    def __init__(self, loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                 start_date=None, end_date=None, loan_type="personal", status="pending", payments=None):
        """Initialize a new Loan.
        
        Args:
            loan_id (str): Unique identifier for the loan
            user_id (str): ID of the user who owns this loan
            account_id (str): ID of the account associated with this loan
            principal_amount (float): Principal loan amount
            interest_rate (float): Annual interest rate (e.g., 0.05 for 5%)
            term_months (int): Loan term in months
            start_date (datetime, optional): Loan start date. Defaults to current date.
            end_date (datetime, optional): Loan end date. Calculated if not provided.
            loan_type (str, optional): Type of loan. Defaults to "personal".
            status (str, optional): Loan status. Defaults to "pending".
            payments (list, optional): List of payment records. Defaults to empty list.
        """
        self.loan_id = loan_id
        self.user_id = user_id
        self.account_id = account_id
        self.principal_amount = principal_amount
        self.interest_rate = interest_rate
        self.term_months = term_months
        self.start_date = start_date if start_date else datetime.now()
        
        # Calculate end date if not provided
        if end_date is None:
            # Simple calculation - in real app would be more precise
            self.end_date = datetime.fromtimestamp(
                self.start_date.timestamp() + (term_months * 30 * 24 * 60 * 60)  # Approximate months to seconds
            )
        else:
            self.end_date = end_date
            
        self.loan_type = loan_type
        self.status = status
        self.payments = payments if payments else []
        self.amount_paid = sum(payment['amount'] for payment in self.payments) if self.payments else 0.0
    
    @property
    def remaining_balance(self):
        """Calculate the remaining loan balance.
        
        Returns:
            float: Remaining balance including interest
        """
        total_amount = self.calculate_total_amount()
        return total_amount - self.amount_paid
    
    def calculate_total_amount(self):
        """Calculate the total loan amount including interest.
        
        Returns:
            float: Total loan amount with interest
        """
        # Simple interest calculation (in real app would use compound interest or amortization)
        interest = self.principal_amount * self.interest_rate * (self.term_months / 12)
        return self.principal_amount + interest
    
    def calculate_monthly_payment(self):
        """Calculate the monthly payment amount.
        
        Returns:
            float: Monthly payment amount
        """
        total_amount = self.calculate_total_amount()
        return total_amount / self.term_months

    @property
    def monthly_payment(self):
        """Alias property for monthly payment to avoid attribute errors in services/UI."""
        return self.calculate_monthly_payment()

    @property
    def total_amount(self):
        """Alias property for total amount to avoid attribute errors in services/UI."""
        return self.calculate_total_amount()
    
    def make_payment(self, amount, payment_date=None):
        """Make a loan payment.
        
        Args:
            amount (float): Payment amount
            payment_date (datetime, optional): Payment date. Defaults to current date.
            
        Returns:
            bool: True if payment was successful
            
        Raises:
            ValueError: If amount is negative or zero
            ValueError: If amount exceeds remaining balance
        """
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        
        if amount > self.remaining_balance:
            raise ValueError("Payment amount exceeds remaining balance")
        
        payment_date = payment_date if payment_date else datetime.now()
        
        payment = {
            'payment_id': f"pmt_{len(self.payments) + 1}_{self.loan_id}",
            'amount': amount,
            'date': payment_date,
        }
        
        self.payments.append(payment)
        self.amount_paid += amount
        
        # Update loan status if fully paid
        if self.remaining_balance <= 0.01:  # Small threshold to handle floating point errors
            self.status = "paid"
        elif self.status == "pending":
            self.status = "active"
            
        return True
    
    def approve_loan(self):
        """Approve the loan application.
        
        Returns:
            bool: True if loan was approved
            
        Raises:
            ValueError: If loan is not in pending status
        """
        if self.status != "pending":
            raise ValueError(f"Cannot approve loan with status '{self.status}'")
        
        self.status = "approved"
        return True
    
    def disburse_loan(self):
        """Disburse the loan amount to the associated account.
        
        Returns:
            bool: True if loan was disbursed
            
        Raises:
            ValueError: If loan is not in approved status
        """
        if self.status != "approved":
            raise ValueError(f"Cannot disburse loan with status '{self.status}'")
        
        self.status = "active"
        return True
    
    def reject_loan(self, reason=""):
        """Reject the loan application.
        
        Args:
            reason (str, optional): Reason for rejection. Defaults to "".
            
        Returns:
            bool: True if loan was rejected
            
        Raises:
            ValueError: If loan is not in pending status
        """
        if self.status != "pending":
            raise ValueError(f"Cannot reject loan with status '{self.status}'")
        
        self.status = "rejected"
        self.rejection_reason = reason
        return True
    
    def to_dict(self):
        """Convert the loan object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the loan
        """
        return {
            'loan_id': self.loan_id,
            'user_id': self.user_id,
            'account_id': self.account_id,
            'principal_amount': self.principal_amount,
            'interest_rate': self.interest_rate,
            'term_months': self.term_months,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'loan_type': self.loan_type,
            'status': self.status,
            'payments': self.payments,
            'amount_paid': self.amount_paid,
            'rejection_reason': getattr(self, 'rejection_reason', '')
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a Loan object from a dictionary.
        
        Args:
            data (dict): Dictionary containing loan data
        
        Returns:
            Loan: A new Loan object
        """
        start_date = datetime.fromisoformat(data['start_date']) if isinstance(data['start_date'], str) else data['start_date']
        end_date = datetime.fromisoformat(data['end_date']) if isinstance(data['end_date'], str) else data['end_date']
        
        loan = cls(
            loan_id=data['loan_id'],
            user_id=data['user_id'],
            account_id=data['account_id'],
            principal_amount=data['principal_amount'],
            interest_rate=data['interest_rate'],
            term_months=data['term_months'],
            start_date=start_date,
            end_date=end_date,
            loan_type=data['loan_type'],
            status=data['status'],
            payments=data.get('payments', [])
        )
        
        loan.amount_paid = data.get('amount_paid', 0.0)
        if 'rejection_reason' in data:
            loan.rejection_reason = data['rejection_reason']
            
        return loan
    
    def __str__(self):
        """String representation of the Loan.
        
        Returns:
            str: String representation
        """
        return f"Loan(ID: {self.loan_id}, Type: {self.loan_type}, Amount: ${self.principal_amount:.2f}, Status: {self.status})"


class PersonalLoan(Loan):
    """Personal Loan class that extends the base Loan class."""
    
    def __init__(self, loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                 purpose="", start_date=None, end_date=None, status="pending", payments=None):
        """Initialize a new Personal Loan.
        
        Args:
            loan_id (str): Unique identifier for the loan
            user_id (str): ID of the user who owns this loan
            account_id (str): ID of the account associated with this loan
            principal_amount (float): Principal loan amount
            interest_rate (float): Annual interest rate (e.g., 0.05 for 5%)
            term_months (int): Loan term in months
            purpose (str, optional): Purpose of the loan. Defaults to "".
            start_date (datetime, optional): Loan start date. Defaults to current date.
            end_date (datetime, optional): Loan end date. Calculated if not provided.
            status (str, optional): Loan status. Defaults to "pending".
            payments (list, optional): List of payment records. Defaults to empty list.
        """
        super().__init__(loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                        start_date, end_date, "personal", status, payments)
        self.purpose = purpose
    
    def to_dict(self):
        """Convert the personal loan object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the personal loan
        """
        data = super().to_dict()
        data['purpose'] = self.purpose
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Create a PersonalLoan object from a dictionary.
        
        Args:
            data (dict): Dictionary containing personal loan data
        
        Returns:
            PersonalLoan: A new PersonalLoan object
        """
        start_date = datetime.fromisoformat(data['start_date']) if isinstance(data['start_date'], str) else data['start_date']
        end_date = datetime.fromisoformat(data['end_date']) if isinstance(data['end_date'], str) else data['end_date']
        
        loan = cls(
            loan_id=data['loan_id'],
            user_id=data['user_id'],
            account_id=data['account_id'],
            principal_amount=data['principal_amount'],
            interest_rate=data['interest_rate'],
            term_months=data['term_months'],
            purpose=data.get('purpose', ''),
            start_date=start_date,
            end_date=end_date,
            status=data['status'],
            payments=data.get('payments', [])
        )
        
        loan.amount_paid = data.get('amount_paid', 0.0)
        if 'rejection_reason' in data:
            loan.rejection_reason = data['rejection_reason']
            
        return loan


class HomeLoan(Loan):
    """Home Loan class that extends the base Loan class."""
    
    def __init__(self, loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                 property_address="", property_value=0.0, start_date=None, end_date=None, 
                 status="pending", payments=None):
        """Initialize a new Home Loan.
        
        Args:
            loan_id (str): Unique identifier for the loan
            user_id (str): ID of the user who owns this loan
            account_id (str): ID of the account associated with this loan
            principal_amount (float): Principal loan amount
            interest_rate (float): Annual interest rate (e.g., 0.05 for 5%)
            term_months (int): Loan term in months
            property_address (str, optional): Address of the property. Defaults to "".
            property_value (float, optional): Value of the property. Defaults to 0.0.
            start_date (datetime, optional): Loan start date. Defaults to current date.
            end_date (datetime, optional): Loan end date. Calculated if not provided.
            status (str, optional): Loan status. Defaults to "pending".
            payments (list, optional): List of payment records. Defaults to empty list.
        """
        super().__init__(loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                        start_date, end_date, "home", status, payments)
        self.property_address = property_address
        self.property_value = property_value
    
    @property
    def loan_to_value_ratio(self):
        """Calculate the loan-to-value ratio.
        
        Returns:
            float: Loan-to-value ratio as a decimal
        """
        if self.property_value <= 0:
            return 0.0
        return self.principal_amount / self.property_value
    
    def to_dict(self):
        """Convert the home loan object to a dictionary for storage.
        
        Returns:
            dict: Dictionary representation of the home loan
        """
        data = super().to_dict()
        data['property_address'] = self.property_address
        data['property_value'] = self.property_value
        return data
    
    @classmethod
    def from_dict(cls, data):
        """Create a HomeLoan object from a dictionary.
        
        Args:
            data (dict): Dictionary containing home loan data
        
        Returns:
            HomeLoan: A new HomeLoan object
        """
        start_date = datetime.fromisoformat(data['start_date']) if isinstance(data['start_date'], str) else data['start_date']
        end_date = datetime.fromisoformat(data['end_date']) if isinstance(data['end_date'], str) else data['end_date']
        
        loan = cls(
            loan_id=data['loan_id'],
            user_id=data['user_id'],
            account_id=data['account_id'],
            principal_amount=data['principal_amount'],
            interest_rate=data['interest_rate'],
            term_months=data['term_months'],
            property_address=data.get('property_address', ''),
            property_value=data.get('property_value', 0.0),
            start_date=start_date,
            end_date=end_date,
            status=data['status'],
            payments=data.get('payments', [])
        )
        
        loan.amount_paid = data.get('amount_paid', 0.0)
        if 'rejection_reason' in data:
            loan.rejection_reason = data['rejection_reason']
            
        return loan


class AutoLoan(Loan):
    """Auto Loan class that extends the base Loan class."""

    def __init__(self, loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                 vehicle_make="", vehicle_model="", vehicle_year=None,
                 start_date=None, end_date=None, status="pending", payments=None):
        """Initialize a new Auto Loan."""
        super().__init__(loan_id, user_id, account_id, principal_amount, interest_rate, term_months,
                         start_date, end_date, "auto", status, payments)
        self.vehicle_make = vehicle_make
        self.vehicle_model = vehicle_model
        self.vehicle_year = vehicle_year

    def to_dict(self):
        data = super().to_dict()
        data['vehicle_make'] = self.vehicle_make
        data['vehicle_model'] = self.vehicle_model
        data['vehicle_year'] = self.vehicle_year
        return data

    @classmethod
    def from_dict(cls, data):
        start_date = datetime.fromisoformat(data['start_date']) if isinstance(data['start_date'], str) else data['start_date']
        end_date = datetime.fromisoformat(data['end_date']) if isinstance(data['end_date'], str) else data['end_date']
        loan = cls(
            loan_id=data['loan_id'],
            user_id=data['user_id'],
            account_id=data['account_id'],
            principal_amount=data['principal_amount'],
            interest_rate=data['interest_rate'],
            term_months=data['term_months'],
            vehicle_make=data.get('vehicle_make', ''),
            vehicle_model=data.get('vehicle_model', ''),
            vehicle_year=data.get('vehicle_year'),
            start_date=start_date,
            end_date=end_date,
            status=data['status'],
            payments=data.get('payments', [])
        )
        loan.amount_paid = data.get('amount_paid', 0.0)
        if 'rejection_reason' in data:
            loan.rejection_reason = data['rejection_reason']
        return loan