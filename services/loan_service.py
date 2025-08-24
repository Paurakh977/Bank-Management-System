"""Loan service for the Bank Management System.

This module handles loan operations such as application, approval, disbursement, and repayment.
"""

from datetime import datetime, timedelta
from models import Loan, PersonalLoan, HomeLoan, AutoLoan, Transaction
from services import  AccountService
from services.file_service import FileService # due to circular import errors
class LoanService:
    """Service for handling loan operations."""
    
    def __init__(self, file_service=None, account_service=None):
        """Initialize the LoanService.
        
        Args:
            file_service (FileService, optional): File service for data persistence. 
                                                 If None, a new one will be created.
            account_service (AccountService, optional): Account service for account operations.
                                                      If None, a new one will be created.
        """
        self.file_service = file_service if file_service else FileService()
        self.account_service = account_service if account_service else AccountService(self.file_service)
    
    def apply_for_loan(self, user_id, account_id, loan_type, principal_amount, term_months, **kwargs):
        """Apply for a new loan.
        
        Args:
            user_id (str): ID of the user applying for the loan
            account_id (str): ID of the account to disburse the loan to
            loan_type (str): Type of loan (personal, home, auto)
            principal_amount (float): Principal amount of the loan
            term_months (int): Loan term in months
            **kwargs: Additional loan parameters
            
        Returns:
            Loan: The newly created loan object or None if creation failed
            
        Raises:
            ValueError: If loan type is invalid
            ValueError: If principal amount is negative or zero
            ValueError: If term months is negative or zero
            ValueError: If property value is less than loan amount for home loans
        """
        # Fixed interest rates by loan type
        FIXED_INTEREST_RATES = {
            'personal': 0.12,  # 12% annual
            'home': 0.08,      # 8% annual
            'auto': 0.10       # 10% annual
        }
        if principal_amount <= 0:
            raise ValueError("Principal amount must be positive")
        
        if term_months <= 0:
            raise ValueError("Loan term must be positive")
        
        # Get fixed interest rate
        if loan_type not in FIXED_INTEREST_RATES:
            raise ValueError(f"Invalid loan type: {loan_type}")
        
        interest_rate = FIXED_INTEREST_RATES[loan_type]
        
        # Generate loan ID
        loan_id = self.file_service.generate_id("loans", "loan_")
        
        # Calculate dates
        start_date = datetime.now()
        end_date = start_date + timedelta(days=30 * term_months)
        
        # Create loan based on type
        loan = None
        if loan_type == "personal":
            purpose = kwargs.get("purpose", "")
            loan = PersonalLoan(
                loan_id=loan_id,
                user_id=user_id,
                account_id=account_id,
                principal_amount=principal_amount,
                interest_rate=interest_rate,
                term_months=term_months,
                start_date=start_date,
                end_date=end_date,
                purpose=purpose
            )
        elif loan_type == "home":
            property_address = kwargs.get("property_address", "")
            property_value = kwargs.get("property_value", 0.0)
            
            # Validate property value vs loan amount
            if property_value < principal_amount:
                raise ValueError(f"Property value (${property_value:.2f}) must be greater than or equal to loan amount (${principal_amount:.2f})")
            
            loan = HomeLoan(
                loan_id=loan_id,
                user_id=user_id,
                account_id=account_id,
                principal_amount=principal_amount,
                interest_rate=interest_rate,
                term_months=term_months,
                start_date=start_date,
                end_date=end_date,
                property_address=property_address,
                property_value=property_value
            )
        elif loan_type == "auto":
            vehicle_make = kwargs.get("vehicle_make", "")
            vehicle_model = kwargs.get("vehicle_model", "")
            vehicle_year = kwargs.get("vehicle_year")
            loan = AutoLoan(
                loan_id=loan_id,
                user_id=user_id,
                account_id=account_id,
                principal_amount=principal_amount,
                interest_rate=interest_rate,
                term_months=term_months,
                start_date=start_date,
                end_date=end_date,
                vehicle_make=vehicle_make,
                vehicle_model=vehicle_model,
                vehicle_year=vehicle_year
            )
        else:
            raise ValueError(f"Invalid loan type: {loan_type}")
        
        # Save loan to file system
        success = self.file_service.save_entity("loans", loan.to_dict())
        
        return loan if success else None
    
    def get_loan(self, loan_id):
        """Get a loan by ID.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            Loan: The loan object or None if not found
        """
        loan_data = self.file_service.load_entity("loans", loan_id)
        
        if not loan_data:
            return None
        
        # Create appropriate loan type
        loan_type = loan_data.get("loan_type")
        if loan_type == "personal":
            return PersonalLoan.from_dict(loan_data)
        elif loan_type == "home":
            return HomeLoan.from_dict(loan_data)
        elif loan_type == "auto":
            return AutoLoan.from_dict(loan_data)
        else:
            return Loan.from_dict(loan_data)
    
    def get_user_loans(self, user_id):
        """Get all loans for a user.
        
        Args:
            user_id (str): User ID
            
        Returns:
            list: List of loan objects
        """
        loan_datas = self.file_service.find_entities_by_field("loans", "user_id", user_id)
        loans = []
        
        for loan_data in loan_datas:
            loan_type = loan_data.get("loan_type")
            if loan_type == "personal":
                loans.append(PersonalLoan.from_dict(loan_data))
            elif loan_type == "home":
                loans.append(HomeLoan.from_dict(loan_data))
            elif loan_type == "auto":
                loans.append(AutoLoan.from_dict(loan_data))
            else:
                loans.append(Loan.from_dict(loan_data))
        
        return loans
    
    def approve_loan(self, loan_id):
        """Approve a loan application.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            bool: True if loan was approved successfully
            
        Raises:
            ValueError: If loan is not found
            ValueError: If loan is not in pending status
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        # Approve the loan
        loan.approve_loan()
        
        # Save updated loan
        return self.file_service.save_entity("loans", loan.to_dict())
    
    def reject_loan(self, loan_id, reason=""):
        """Reject a loan application.
        
        Args:
            loan_id (str): Loan ID
            reason (str, optional): Reason for rejection. Defaults to "".
            
        Returns:
            bool: True if loan was rejected successfully
            
        Raises:
            ValueError: If loan is not found
            ValueError: If loan is not in pending status
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        # Reject the loan
        loan.reject_loan(reason)
        
        # Save updated loan
        return self.file_service.save_entity("loans", loan.to_dict())
    
    def disburse_loan(self, loan_id):
        """Disburse an approved loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            bool: True if loan was disbursed successfully
            
        Raises:
            ValueError: If loan is not found
            ValueError: If loan is not in approved status
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        # Disburse the loan
        loan.disburse_loan()
        
        # Deposit the loan amount to the account
        account_id = loan.account_id
        amount = loan.principal_amount
        description = f"Loan disbursement: {loan_id}"
        
        deposit_success = self.account_service.deposit(account_id, amount, description)
        
        # Save updated loan
        loan_updated = self.file_service.save_entity("loans", loan.to_dict())
        
        return deposit_success and loan_updated
    
    def make_payment(self, loan_id, amount, account_id):
        """Make a loan payment.
        
        Args:
            loan_id (str): Loan ID
            amount (float): Payment amount
            account_id (str): Account ID to withdraw payment from
            
        Returns:
            bool: True if payment was successful
            
        Raises:
            ValueError: If loan is not found
            ValueError: If loan is not in active status
            ValueError: If amount is negative or zero
            ValueError: If account is not found
            ValueError: If insufficient funds
        """
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        # Withdraw from account
        description = f"Loan payment: {loan_id}"
        withdrawal_success = self.account_service.withdraw(account_id, amount, description)
        
        if withdrawal_success:
            # Make loan payment
            loan.make_payment(amount)
            
            # Save updated loan
            loan_updated = self.file_service.save_entity("loans", loan.to_dict())
            
            return loan_updated
        
        return False
    
    def calculate_monthly_payment(self, loan_id):
        """Calculate the monthly payment for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            float: Monthly payment amount
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        return loan.monthly_payment
    
    def calculate_remaining_balance(self, loan_id):
        """Calculate the remaining balance for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            float: Remaining balance
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        return loan.remaining_balance
    
    def calculate_total_amount(self, loan_id):
        """Calculate the total amount to be paid for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            float: Total amount
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        return loan.total_amount
    
    def monthly_payment(self, loan_id):
        """Calculate the monthly payment amount for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            float: Monthly payment amount
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        return loan.calculate_monthly_payment()
    
    def get_loan_payments(self, loan_id):
        """Get all payments made for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            list: List of payment records for the loan
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        return loan.payments
    
    def get_payment_schedule(self, loan_id):
        """Get the payment schedule for a loan.
        
        Args:
            loan_id (str): Loan ID
            
        Returns:
            list: List of payment dictionaries
            
        Raises:
            ValueError: If loan is not found
        """
        loan = self.get_loan(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        
        # Calculate monthly payment
        monthly_payment = loan.monthly_payment
        
        # Generate payment schedule
        schedule = []
        remaining_principal = loan.principal_amount
        payment_date = loan.start_date
        
        for month in range(1, loan.term_months + 1):
            # Calculate interest for this month
            monthly_interest = remaining_principal * (loan.interest_rate / 12)
            
            # Calculate principal for this month
            if month == loan.term_months:
                # Last payment - pay all remaining principal
                principal_payment = remaining_principal
                payment_amount = principal_payment + monthly_interest
            else:
                # Regular payment
                payment_amount = monthly_payment
                principal_payment = payment_amount - monthly_interest
            
            # Update remaining principal
            remaining_principal -= principal_payment
            if remaining_principal < 0:
                remaining_principal = 0
            
            # Add to schedule
            payment = {
                "payment_number": month,
                "payment_date": payment_date + timedelta(days=30 * month),
                "payment_amount": payment_amount,
                "principal_payment": principal_payment,
                "interest_payment": monthly_interest,
                "remaining_principal": remaining_principal
            }
            schedule.append(payment)
        
        return schedule