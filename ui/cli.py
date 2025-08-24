"""Command Line Interface for the Bank Management System."""

import os,sys
import getpass
from datetime import datetime
from colorama import Fore, Back, Style, init

from services import AuthService, AccountService, TransactionService, LoanService 
from services.file_service import FileService # ciruclar import fixage import

init(autoreset=True)

class BankCLI:
    """Command Line Interface for the Bank Management System."""
    
    # Color schemes
    TITLE_COLOR = Fore.CYAN + Style.BRIGHT
    HEADER_COLOR = Back.BLUE + Fore.WHITE + Style.BRIGHT
    MENU_COLOR = Fore.YELLOW + Style.BRIGHT
    INPUT_COLOR = Fore.GREEN
    INFO_COLOR = Fore.CYAN
    SUCCESS_COLOR = Fore.GREEN + Style.BRIGHT
    ERROR_COLOR = Fore.RED + Style.BRIGHT
    AMOUNT_COLOR = Fore.YELLOW
    
    def __init__(self):
        """Initialize the Bank CLI and its services"""
        self.file_service = FileService()
        self.auth_service = AuthService()
        self.account_service = AccountService()
        self.transaction_service = TransactionService()
        self.loan_service = LoanService()
        self.current_user = None
        self.running = True
    
    def start(self):
        """Start the CLI interface."""
        while self.running:
            self._clear_screen()
            self._show_welcome()
            
            if self.current_user:
                self._show_main_menu()
            else:
                self._show_auth_menu()
    
    def _clear_screen(self):
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    

    def _show_welcome(self):
        """Display welcome message."""
        
        banner = [
            "██████╗  █████╗ ███╗   ██╗██╗  ██╗    ███████╗██╗   ██╗███████╗████████╗███████╗███╗   ███╗",
            "██╔══██╗██╔══██╗████╗  ██║██║ ██╔╝    ██╔════╝╚██╗ ██╔╝██╔════╝╚══██╔══╝██╔════╝████╗ ████║",
            "██████╔╝███████║██╔██╗ ██║█████╔╝     ███████╗ ╚████╔╝ ███████╗   ██║   █████╗  ██╔████╔██║",
            "██╔══██╗██╔══██║██║╚██╗██║██╔═██╗     ╚════██║  ╚██╔╝  ╚════██║   ██║   ██╔══╝  ██║╚██╔╝██║",
            "██████╔╝██║  ██║██║ ╚████║██║  ██╗    ███████║   ██║   ███████║   ██║   ███████╗██║ ╚═╝ ██║",
            "╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝    ╚══════╝   ╚═╝   ╚══════╝   ╚═╝   ╚══════╝╚═╝     ╚═╝"
        ]
        
        # Apply gradient to custom banner
        max_length = max(len(line) for line in banner)
        r1, g1, b1 = (0, 102, 255)  # Blue
        r2, g2, b2 = (255, 0, 153)  # Pink
        
        print()  
        
        for line in banner:
            for i, char in enumerate(line):
                if char == " ":
                    sys.stdout.write(" ")
                    continue
                
                # Calculate gradient color
                if max_length > 1:
                    ratio = i / (max_length - 1)
                else:
                    ratio = 0
                    
                r = int(r1 + (r2 - r1) * ratio)
                g = int(g1 + (g2 - g1) * ratio)
                b = int(b1 + (b2 - b1) * ratio)
                
                # Print char with color
                sys.stdout.write(f"\033[38;2;{r};{g};{b}m{char}\033[0m")
            sys.stdout.write("\n")
        
        #  to ensure it displays immediately flush display
        sys.stdout.flush()
        
        if self.current_user:
            print(f"\nLogged in as: {self.SUCCESS_COLOR}{self.current_user.first_name} {self.current_user.last_name}{Style.RESET_ALL}")
        print()  
        
        
    def _show_auth_menu(self):
        """Display authentication menu."""
        print("\n" + self.MENU_COLOR + "===== Authentication Menu =====")
        print("1. Login")
        print("2. Register")
        print("0. Exit")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._login()
        elif choice == "2":
            self._register()
        elif choice == "0":
            self._exit()
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _show_main_menu(self):
        """Display main menu."""
        print("\n" + self.MENU_COLOR + "===== Main Menu =====")
        print("1. Account Management")
        print("2. Transaction Management")
        print("3. Loan Management")
        print("4. User Profile")
        print("5. Logout")
        print("0. Exit")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._show_account_menu()
        elif choice == "2":
            self._show_transaction_menu()
        elif choice == "3":
            self._show_loan_menu()
        elif choice == "4":
            self._show_profile_menu()
        elif choice == "5":
            self._logout()
        elif choice == "0":
            self._exit()
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _show_account_menu(self):
        """Display account management menu."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Account Management =====" + Style.RESET_ALL)
        print("1. View Accounts")
        print("2. Create New Account")
        print("3. View Account Details")
        print("4. Close Account")
        print("0. Back to Main Menu")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._view_accounts()
        elif choice == "2":
            self._create_account()
        elif choice == "3":
            self._view_account_details()
        elif choice == "4":
            self._close_account()
        elif choice == "0":
            return
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
            self._show_account_menu()
    
    def _show_transaction_menu(self):
        """Display transaction management menu."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Transaction Management =====" + Style.RESET_ALL)
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Transfer")
        print("4. View Transaction History")
        print("0. Back to Main Menu")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._deposit()
        elif choice == "2":
            self._withdraw()
        elif choice == "3":
            self._transfer()
        elif choice == "4":
            self._view_transaction_history()
        elif choice == "0":
            return
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
            self._show_transaction_menu()
    
    def _show_loan_menu(self):
        """Display loan management menu."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Loan Management =====" + Style.RESET_ALL)
        print("1. Apply for Loan")
        print("2. View Loans")
        print("3. View Loan Details")
        print("4. Make Loan Payment")
        print("5. View Payment Schedule")
        print("0. Back to Main Menu")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._apply_for_loan()
        elif choice == "2":
            self._view_loans()
        elif choice == "3":
            self._view_loan_details()
        elif choice == "4":
            self._make_loan_payment()
        elif choice == "5":
            self._view_payment_schedule()
        elif choice == "0":
            return
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
            self._show_loan_menu()
    
    def _show_profile_menu(self):
        """Display user profile menu."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== User Profile =====" + Style.RESET_ALL)
        print("1. View Profile")
        print("2. Update Profile")
        print("3. Change Password")
        print("0. Back to Main Menu")
        
        choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
        
        if choice == "1":
            self._view_profile()
        elif choice == "2":
            self._update_user()
        elif choice == "3":
            self._change_password()
        elif choice == "0":
            return
        else:
            print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
            self._show_profile_menu()
    
    def _login(self):
        """Handle user login."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Login =====" + Style.RESET_ALL)
        
        email = input(self.INPUT_COLOR + "Email: " + Style.RESET_ALL)
        password = getpass.getpass(self.INPUT_COLOR + "Password: " + Style.RESET_ALL)
        
        try:
            user = self.auth_service.login(email, password)
            self.current_user = user
            print("\n" + self.SUCCESS_COLOR + f"Welcome back, {user.first_name}!" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Login failed: {str(e)}" + Style.RESET_ALL)
        
        input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _register(self):
        """Handle user registration."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Register =====" + Style.RESET_ALL)
        
        try:
            first_name = input(self.INPUT_COLOR + "First Name: " + Style.RESET_ALL)
            last_name = input(self.INPUT_COLOR + "Last Name: " + Style.RESET_ALL)
            email = input(self.INPUT_COLOR + "Email: " + Style.RESET_ALL)
            phone = input(self.INPUT_COLOR + "Phone: " + Style.RESET_ALL)
            address = input(self.INPUT_COLOR + "Address: " + Style.RESET_ALL)
            password = getpass.getpass(self.INPUT_COLOR + "Password: " + Style.RESET_ALL)
            confirm_password = getpass.getpass(self.INPUT_COLOR + "Confirm Password: " + Style.RESET_ALL)
            
            if password != confirm_password:
                raise ValueError("Passwords do not match!")
            
            user = self.auth_service.register_user(first_name, last_name, email, phone, address, password)
            print("\n" + self.SUCCESS_COLOR + f"Registration successful! Welcome, {user.first_name}!" + Style.RESET_ALL)
            
            # Auto-login after registration
            self.current_user = user
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Registration failed: {str(e)}" + Style.RESET_ALL)
        
        input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _logout(self):
        """Handle user logout."""
        self.current_user = None
        print("\n" + self.SUCCESS_COLOR + "Logged out successfully!" + Style.RESET_ALL)
        input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _exit(self):
        """Exit the application."""
        self.running = False
        print("\n" + self.SUCCESS_COLOR + "Thank you for using the Bank Management System!" + Style.RESET_ALL)
    
    def _view_accounts(self):
        """View all accounts for the current user."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Your Accounts =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts yet." + Style.RESET_ALL)
            else:
                print(f"{self.INFO_COLOR}{'Account Number':<20} {'Type':<15} {'Balance':<15} {'Status':<10}{Style.RESET_ALL}")
                print("-" * 60)
                
                for account in accounts:
                    print(f"{account.account_number:<20} {account.account_type.capitalize():<15} {self.AMOUNT_COLOR}${account.balance:.2f}{Style.RESET_ALL:<15} {account.status.capitalize():<10}")
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _create_account(self):
        """Create a new account for the current user."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Create New Account =====" + Style.RESET_ALL)
        
        try:
            print(self.MENU_COLOR + "Select Account Type:")
            print("1. Current Account")
            print("2. Savings Account")
            print("3. Fixed Deposit Account")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            account_type = ""
            if choice == "1":
                account_type = "current"
            elif choice == "2":
                account_type = "savings"
            elif choice == "3":
                account_type = "fixed_deposit"
            else:
                print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            initial_deposit = float(input(self.INPUT_COLOR + "Initial Deposit Amount: $" + Style.RESET_ALL))
            
            if initial_deposit < 0:
                raise ValueError("Initial deposit cannot be negative.")
            
            # Additional details based on account type
            additional_details = {}
            
            if account_type == "savings":
                # Bank-defined savings interest rate is applied automatically; no input required
                pass
            elif account_type == "fixed_deposit":
                fd_rate_percent = float(input(self.INPUT_COLOR + "Interest Rate (%): " + Style.RESET_ALL))
                additional_details["interest_rate"] = fd_rate_percent / 100.0
                additional_details["term_months"] = int(input(self.INPUT_COLOR + "Term (months): " + Style.RESET_ALL))
            
            account = self.account_service.create_account(
                user_id=self.current_user.user_id,
                account_type=account_type,
                initial_deposit=initial_deposit,
                **additional_details
            )
            
            print("\n" + self.SUCCESS_COLOR + f"Account created successfully! Account Number: {account.account_number}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _view_account_details(self):
        """View details of a specific account."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Account Details =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Account:")
            for i, account in enumerate(accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()})")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                account_index = int(choice) - 1
                if account_index < 0 or account_index >= len(accounts):
                    raise ValueError("Invalid account selection.")
                
                selected_account = accounts[account_index]
                
                self._clear_screen()
                print("\n" + self.HEADER_COLOR + f" Account Details for {selected_account.account_number} " + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}Type:{Style.RESET_ALL} {selected_account.account_type.capitalize()}")
                print(f"{self.INFO_COLOR}Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${selected_account.balance:.2f}{Style.RESET_ALL}")
                print(f"{self.INFO_COLOR}Status:{Style.RESET_ALL} {selected_account.status.capitalize()}")
                print(f"{self.INFO_COLOR}Created:{Style.RESET_ALL} {selected_account.created_at.strftime('%Y-%m-%d')}")
                
                # Additional details based on account type
                if selected_account.account_type == "savings" and hasattr(selected_account, 'interest_rate'):
                    print(f"{self.INFO_COLOR}Interest Rate:{Style.RESET_ALL} {selected_account.interest_rate * 100:.2f}%")
                elif selected_account.account_type == "fixed_deposit":
                    if hasattr(selected_account, 'interest_rate'):
                        print(f"{self.INFO_COLOR}Interest Rate:{Style.RESET_ALL} {selected_account.interest_rate * 100:.2f}%")
                    if hasattr(selected_account, 'term_months'):
                        print(f"{self.INFO_COLOR}Term:{Style.RESET_ALL} {selected_account.term_months} months")
                    if hasattr(selected_account, 'maturity_date'):
                        print(f"{self.INFO_COLOR}Maturity Date:{Style.RESET_ALL} {selected_account.maturity_date.strftime('%Y-%m-%d')}")
                
                # Recent transactions
                transactions = self.transaction_service.get_account_transactions(selected_account.account_id)
                recent_transactions = transactions[:5] if transactions else []
                
                if recent_transactions:
                    print("\n" + self.HEADER_COLOR + " Recent Transactions " + Style.RESET_ALL)
                    print(f"{self.INFO_COLOR}{'Date':<12} {'Type':<12} {'Amount':<15} {'Description':<30}{Style.RESET_ALL}")
                    print("-" * 70)
                    
                    for transaction in recent_transactions:
                        date_str = transaction.transaction_date.strftime("%Y-%m-%d")
                        type_str = transaction.transaction_type.capitalize()
                        sign = ""
                        # Determine sign based on perspective of the selected account
                        if transaction.transaction_type == "withdrawal" and transaction.source_account_id == selected_account.account_id:
                            sign = "-"
                        elif transaction.transaction_type == "deposit" and transaction.destination_account_id == selected_account.account_id:
                            sign = "+"
                        elif transaction.transaction_type == "transfer":
                            if transaction.source_account_id == selected_account.account_id:
                                sign = "-"
                            elif transaction.destination_account_id == selected_account.account_id:
                                sign = "+"
                        amount_str = f"{sign}${transaction.amount:.2f}"
                        
                        print(f"{date_str:<12} {type_str:<12} {self.AMOUNT_COLOR}{amount_str:<15}{Style.RESET_ALL} {transaction.description:<30}")
                else:
                    print("\n" + self.INFO_COLOR + "No recent transactions." + Style.RESET_ALL)
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _close_account(self):
        """Close an existing account."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Close Account =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts to close." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter active accounts
            active_accounts = [account for account in accounts if account.status.lower() == "active"]
            
            if not active_accounts:
                print("\n" + self.INFO_COLOR + "You don't have any active accounts to close." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Account to Close:")
            for i, account in enumerate(active_accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                account_index = int(choice) - 1
                if account_index < 0 or account_index >= len(active_accounts):
                    raise ValueError("Invalid account selection.")
                
                selected_account = active_accounts[account_index]
                
                if selected_account.balance > 0:
                    print("\n" + self.INFO_COLOR + f"This account has a balance of ${selected_account.balance:.2f}." + Style.RESET_ALL)
                    print(self.INFO_COLOR + "You need to withdraw or transfer this balance before closing the account." + Style.RESET_ALL)
                    
                    print("\n" + self.MENU_COLOR + "Select an option:")
                    print("1. Withdraw all funds")
                    print("2. Transfer to another account")
                    print("0. Cancel")
                    
                    fund_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
                    
                    if fund_choice == "0":
                        return
                    elif fund_choice == "1":
                        # Withdraw all funds
                        self.transaction_service.withdraw(selected_account.account_id, selected_account.balance, "Account closing withdrawal")
                        print("\n" + self.SUCCESS_COLOR + f"${selected_account.balance:.2f} has been withdrawn from the account." + Style.RESET_ALL)
                    elif fund_choice == "2":
                        # Transfer to another account
                        other_accounts = [acc for acc in active_accounts if acc.account_id != selected_account.account_id]
                        
                        if not other_accounts:
                            print("\n" + self.ERROR_COLOR + "You don't have any other active accounts to transfer to." + Style.RESET_ALL)
                            input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                            return
                        
                        print("\n" + self.MENU_COLOR + "Select destination account:")
                        for i, account in enumerate(other_accounts, 1):
                            print(f"{i}. {account.account_number} ({account.account_type.capitalize()})")
                        print("0. Cancel")
                        
                        dest_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
                        
                        if dest_choice == "0":
                            return
                        
                        dest_index = int(dest_choice) - 1
                        if dest_index < 0 or dest_index >= len(other_accounts):
                            raise ValueError("Invalid account selection.")
                        
                        destination_account = other_accounts[dest_index]
                        
                        self.transaction_service.transfer(
                            selected_account.account_id,
                            destination_account.account_id,
                            selected_account.balance,
                            "Account closing transfer"
                        )
                        
                        print("\n" + self.SUCCESS_COLOR + f"${selected_account.balance:.2f} has been transferred to account {destination_account.account_number}." + Style.RESET_ALL)
                    else:
                        print("\n" + self.ERROR_COLOR + "Invalid choice." + Style.RESET_ALL)
                        input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                        return
                
                # Close the account
                self.account_service.close_account(selected_account.account_id)
                print("\n" + self.SUCCESS_COLOR + f"Account {selected_account.account_number} has been closed successfully." + Style.RESET_ALL)
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _deposit(self):
        """Deposit money into an account."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Deposit =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter active accounts
            active_accounts = [account for account in accounts if account.status.lower() == "active"]
            
            if not active_accounts:
                print("\n" + self.INFO_COLOR + "You don't have any active accounts to deposit into." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Account:")
            for i, account in enumerate(active_accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                account_index = int(choice) - 1
                if account_index < 0 or account_index >= len(active_accounts):
                    raise ValueError("Invalid account selection.")
                
                selected_account = active_accounts[account_index]
                
                amount = float(input(self.INPUT_COLOR + "Deposit Amount: $" + Style.RESET_ALL))
                
                if amount <= 0:
                    raise ValueError("Deposit amount must be greater than zero.")
                
                description = input(self.INPUT_COLOR + "Description (optional): " + Style.RESET_ALL) or "Deposit"
                
                self.transaction_service.deposit(selected_account.account_id, amount, description)
                
                # Reload to show accurate updated balance
                updated_account = self.account_service.get_account(selected_account.account_id)
                
                print("\n" + self.SUCCESS_COLOR + f"${amount:.2f} has been deposited into account {selected_account.account_number}." + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}New Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${updated_account.balance:.2f}{Style.RESET_ALL}")
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _withdraw(self):
        """Withdraw money from an account."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Withdraw =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter active accounts
            active_accounts = [account for account in accounts if account.status.lower() == "active"]
            
            if not active_accounts:
                print("\n" + self.INFO_COLOR + "You don't have any active accounts to withdraw from." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Account:")
            for i, account in enumerate(active_accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                account_index = int(choice) - 1
                if account_index < 0 or account_index >= len(active_accounts):
                    raise ValueError("Invalid account selection.")
                
                selected_account = active_accounts[account_index]
                
                amount = float(input(self.INPUT_COLOR + "Withdrawal Amount: $" + Style.RESET_ALL))
                
                if amount <= 0:
                    raise ValueError("Withdrawal amount must be greater than zero.")
                
                if amount > selected_account.balance:
                    raise ValueError("Insufficient funds.")
                
                description = input(self.INPUT_COLOR + "Description (optional): " + Style.RESET_ALL) or "Withdrawal"
                
                self.transaction_service.withdraw(selected_account.account_id, amount, description)
                
                print("\n" + self.SUCCESS_COLOR + f"${amount:.2f} has been withdrawn from account {selected_account.account_number}." + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}New Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${selected_account.balance - amount:.2f}{Style.RESET_ALL}")
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _transfer(self):
        """Transfer money between accounts."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Transfer =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts or len(accounts) < 2:
                print("\n" + self.INFO_COLOR + "You need at least two accounts to make a transfer." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter active accounts
            active_accounts = [account for account in accounts if account.status.lower() == "active"]
            
            if len(active_accounts) < 2:
                print("\n" + self.INFO_COLOR + "You need at least two active accounts to make a transfer." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Source Account:")
            for i, account in enumerate(active_accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
            print("0. Cancel")
            
            source_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if source_choice == "0":
                return
            
            try:
                source_index = int(source_choice) - 1
                if source_index < 0 or source_index >= len(active_accounts):
                    raise ValueError("Invalid account selection.")
                
                source_account = active_accounts[source_index]
                
                # Filter out the source account
                destination_accounts = [acc for acc in active_accounts if acc.account_id != source_account.account_id]
                
                print("\n" + self.MENU_COLOR + "Select Destination Account:")
                for i, account in enumerate(destination_accounts, 1):
                    print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
                print("0. Cancel")
                
                dest_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
                
                if dest_choice == "0":
                    return
                
                dest_index = int(dest_choice) - 1
                if dest_index < 0 or dest_index >= len(destination_accounts):
                    raise ValueError("Invalid account selection.")
                
                destination_account = destination_accounts[dest_index]
                
                amount = float(input(self.INPUT_COLOR + "Transfer Amount: $" + Style.RESET_ALL))
                
                if amount <= 0:
                    raise ValueError("Transfer amount must be greater than zero.")
                
                if amount > source_account.balance:
                    raise ValueError("Insufficient funds.")
                
                description = input(self.INPUT_COLOR + "Description (optional): " + Style.RESET_ALL) or "Transfer"
                
                self.transaction_service.transfer(source_account.account_id, destination_account.account_id, amount, description)
                
                print("\n" + self.SUCCESS_COLOR + f"${amount:.2f} has been transferred from account {source_account.account_number} to account {destination_account.account_number}." + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}Source Account New Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${source_account.balance - amount:.2f}{Style.RESET_ALL}")
                print(f"{self.INFO_COLOR}Destination Account New Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${destination_account.balance + amount:.2f}{Style.RESET_ALL}")
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _view_transaction_history(self):
        """View transaction history for an account."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Transaction History =====" + Style.RESET_ALL)
        
        try:
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You don't have any accounts yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Account:")
            for i, account in enumerate(accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()})")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                account_index = int(choice) - 1
                if account_index < 0 or account_index >= len(accounts):
                    raise ValueError("Invalid account selection.")
                
                selected_account = accounts[account_index]
                
                # Get transaction history
                transactions = self.transaction_service.get_account_transactions(selected_account.account_id)
                
                self._clear_screen()
                print("\n" + self.HEADER_COLOR + f" Transaction History for Account {selected_account.account_number} " + Style.RESET_ALL)
                
                if not transactions:
                    print("\n" + self.INFO_COLOR + "No transactions found for this account." + Style.RESET_ALL)
                else:
                    # Sort transactions chronologically (oldest first) for balance calculation
                    transactions_sorted = sorted(transactions, key=lambda t: t.timestamp)
                    
                    # Calculate running balance
                    running_balance = selected_account.balance
                    transaction_balances = {}
                    
                    # Process transactions in reverse to calculate balance at each step
                    for transaction in reversed(transactions_sorted):
                        amount = transaction.amount
                        
                        if transaction.transaction_type == "deposit" and transaction.destination_account_id == selected_account.account_id:
                            running_balance -= amount
                        elif transaction.transaction_type == "withdrawal" and transaction.source_account_id == selected_account.account_id:
                            running_balance += amount
                        elif transaction.transaction_type == "transfer":
                            if transaction.source_account_id == selected_account.account_id:
                                running_balance += amount
                            elif transaction.destination_account_id == selected_account.account_id:
                                running_balance -= amount
                        
                        transaction_balances[transaction.transaction_id] = running_balance
                    
                    print(f"{self.INFO_COLOR}{'Date':<12} {'Type':<15} {'Amount':<15} {'Balance':<15} {'Description':<30}{Style.RESET_ALL}")
                    print("-" * 90)
                    
                    # Display transactions in reverse chronological order (newest first)
                    for transaction in sorted(transactions, key=lambda t: t.timestamp, reverse=True):
                        date_str = transaction.timestamp.strftime("%Y-%m-%d")
                        type_str = transaction.transaction_type.capitalize()
                        amount_str = f"${transaction.amount:.2f}"
                        balance_after = transaction_balances.get(transaction.transaction_id, selected_account.balance)
                        balance_str = f"${balance_after:.2f}"
                        
                        if transaction.transaction_type in ["withdrawal", "transfer"] and transaction.source_account_id == selected_account.account_id:
                            amount_str = f"-{amount_str}"
                        
                        print(f"{date_str:<12} {type_str:<15} {self.AMOUNT_COLOR}{amount_str:<15}{Style.RESET_ALL} {balance_str:<15} {transaction.description:<30}")
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _apply_for_loan(self):
        """Apply for a new loan."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Apply for Loan =====" + Style.RESET_ALL)
        
        try:
            # Check if user has an account
            accounts = self.account_service.get_user_accounts(self.current_user.user_id)
            
            if not accounts:
                print("\n" + self.INFO_COLOR + "You need to have an account before applying for a loan." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter active accounts
            active_accounts = [account for account in accounts if account.status.lower() == "active"]
            
            if not active_accounts:
                print("\n" + self.INFO_COLOR + "You need to have an active account before applying for a loan." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Loan Type:")
            print("1. Personal Loan")
            print("2. Home Loan")
            print("3. Auto Loan")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            loan_type = ""
            if choice == "1":
                loan_type = "personal"
            elif choice == "2":
                loan_type = "home"
            elif choice == "3":
                loan_type = "auto"
            else:
                print("\n" + self.ERROR_COLOR + "Invalid choice. Please try again." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Get loan details
            principal_amount = float(input(self.INPUT_COLOR + "Loan Amount: $" + Style.RESET_ALL))
            
            if principal_amount <= 0:
                raise ValueError("Loan amount must be greater than zero.")
            
            term_months = int(input(self.INPUT_COLOR + "Term (months): " + Style.RESET_ALL))
            
            # Additional details based on loan type
            additional_details = {}
            
            if loan_type == "personal":
                additional_details["purpose"] = input(self.INPUT_COLOR + "Purpose of Loan: " + Style.RESET_ALL)
            elif loan_type == "home":
                additional_details["property_address"] = input(self.INPUT_COLOR + "Property Address: " + Style.RESET_ALL)
                additional_details["property_value"] = float(input(self.INPUT_COLOR + "Property Value: $" + Style.RESET_ALL))
            elif loan_type == "auto":
                additional_details["vehicle_make"] = input(self.INPUT_COLOR + "Vehicle Make: " + Style.RESET_ALL)
                additional_details["vehicle_model"] = input(self.INPUT_COLOR + "Vehicle Model: " + Style.RESET_ALL)
                additional_details["vehicle_year"] = int(input(self.INPUT_COLOR + "Vehicle Year: " + Style.RESET_ALL))
            
            # Select account for loan disbursement
            print("\n" + self.MENU_COLOR + "Select Account for Loan Disbursement:")
            for i, account in enumerate(active_accounts, 1):
                print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
            print("0. Cancel")
            
            account_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if account_choice == "0":
                return
            
            account_index = int(account_choice) - 1
            if account_index < 0 or account_index >= len(active_accounts):
                raise ValueError("Invalid account selection.")
            
            selected_account = active_accounts[account_index]
            
            # Apply for the loan
            loan = self.loan_service.apply_for_loan(
                self.current_user.user_id,
                selected_account.account_id,
                loan_type,
                principal_amount,
                term_months,
                **additional_details
            )
            
            print("\n" + self.SUCCESS_COLOR + f"Loan application successful! Loan ID: {loan.loan_id}" + Style.RESET_ALL)
            print(f"{self.INFO_COLOR}Monthly Payment:{Style.RESET_ALL} {self.AMOUNT_COLOR}${self.loan_service.monthly_payment(loan.loan_id):.2f}{Style.RESET_ALL}")
            print(f"{self.INFO_COLOR}Total Interest:{Style.RESET_ALL} {self.AMOUNT_COLOR}${(self.loan_service.monthly_payment(loan.loan_id) * term_months) - principal_amount:.2f}{Style.RESET_ALL}")
            print(f"{self.INFO_COLOR}Total Repayment:{Style.RESET_ALL} {self.AMOUNT_COLOR}${self.loan_service.monthly_payment(loan.loan_id) * term_months:.2f}{Style.RESET_ALL}")
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _view_loans(self):
        """View all loans for the current user."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Your Loans =====" + Style.RESET_ALL)
        
        try:
            loans = self.loan_service.get_user_loans(self.current_user.user_id)
            
            if not loans:
                print("\n" + self.INFO_COLOR + "You don't have any loans yet." + Style.RESET_ALL)
            else:
                print(f"{self.INFO_COLOR}{'Loan ID':<15} {'Type':<15} {'Amount':<15} {'Interest':<10} {'Term':<10} {'Status':<10}{Style.RESET_ALL}")
                print("-" * 75)
                
                for loan in loans:
                    print(
                    f"{loan.loan_id:<15}"
                    f"{loan.loan_type.capitalize():<15}"
                    f"{self.AMOUNT_COLOR}${loan.principal_amount:<15.2f}{Style.RESET_ALL}"
                    f"{loan.interest_rate:<10}%"
                    f"{loan.term_months:<10} mo"
                    f"{loan.status.capitalize():<10}"
                )
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _view_loan_details(self):
        """View details of a specific loan."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Loan Details =====" + Style.RESET_ALL)
        
        try:
            loans = self.loan_service.get_user_loans(self.current_user.user_id)
            
            if not loans:
                print("\n" + self.INFO_COLOR + "You don't have any loans yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Loan:")
            for i, loan in enumerate(loans, 1):
                print(f"{i}. {loan.loan_id} ({loan.loan_type.capitalize()}) - ${loan.principal_amount:.2f}")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                loan_index = int(choice) - 1
                if loan_index < 0 or loan_index >= len(loans):
                    raise ValueError("Invalid loan selection.")
                
                selected_loan = loans[loan_index]
                
                # Get payment history
                payments = self.loan_service.get_loan_payments(selected_loan.loan_id)
                
                self._clear_screen()
                print("\n" + self.HEADER_COLOR + f" Loan Details for Loan ID: {selected_loan.loan_id} " + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}Type:{Style.RESET_ALL} {selected_loan.loan_type.capitalize()}")
                print(f"{self.INFO_COLOR}Principal Amount:{Style.RESET_ALL} {self.AMOUNT_COLOR}${selected_loan.principal_amount:.2f}{Style.RESET_ALL}")
                print(f"{self.INFO_COLOR}Interest Rate:{Style.RESET_ALL} {selected_loan.interest_rate}%")
                print(f"{self.INFO_COLOR}Term:{Style.RESET_ALL} {selected_loan.term_months} months")
                print(f"{self.INFO_COLOR}Start Date:{Style.RESET_ALL} {selected_loan.start_date.strftime('%Y-%m-%d')}")
                print(f"{self.INFO_COLOR}End Date:{Style.RESET_ALL} {selected_loan.end_date.strftime('%Y-%m-%d')}")
                print(f"{self.INFO_COLOR}Status:{Style.RESET_ALL} {selected_loan.status.capitalize()}")
                
                remaining = self.loan_service.calculate_remaining_balance(selected_loan.loan_id)
                print(f"{self.INFO_COLOR}Remaining Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${remaining:.2f}{Style.RESET_ALL}")
                
                monthly_payment = self.loan_service.monthly_payment(selected_loan.loan_id)
                print(f"{self.INFO_COLOR}Monthly Payment:{Style.RESET_ALL} {self.AMOUNT_COLOR}${monthly_payment:.2f}{Style.RESET_ALL}")
                
                # Additional loan details based on type
                if selected_loan.loan_type == "personal" and hasattr(selected_loan, 'purpose'):
                    print(f"{self.INFO_COLOR}Purpose:{Style.RESET_ALL} {selected_loan.purpose}")
                elif selected_loan.loan_type == "home":
                    if hasattr(selected_loan, 'property_address'):
                        print(f"{self.INFO_COLOR}Property Address:{Style.RESET_ALL} {selected_loan.property_address}")
                    if hasattr(selected_loan, 'property_value'):
                        print(f"{self.INFO_COLOR}Property Value:{Style.RESET_ALL} {self.AMOUNT_COLOR}${selected_loan.property_value:.2f}{Style.RESET_ALL}")
                
                # Payment history
                if payments:
                    print("\n" + self.HEADER_COLOR + " Payment History " + Style.RESET_ALL)
                    print(f"{self.INFO_COLOR}{'Date':<12} {'Amount':<12} {'Principal':<12} {'Interest':<12} {'Remaining':<12}{Style.RESET_ALL}")
                    print("-" * 60)
                    
                    for payment in payments:
                        date_str = payment.payment_date.strftime("%Y-%m-%d")
                        amount_str = f"${payment.amount:.2f}"
                        principal_str = f"${payment.principal_amount:.2f}"
                        interest_str = f"${payment.interest_amount:.2f}"
                        remaining_str = f"${payment.remaining_principal:.2f}"
                        
                        print(f"{date_str:<12} {self.AMOUNT_COLOR}{amount_str:<12}{Style.RESET_ALL} {principal_str:<12} {interest_str:<12} {remaining_str:<12}")
                else:
                    print("\n" + self.INFO_COLOR + "No payment history available." + Style.RESET_ALL)
            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
    
    def _make_loan_payment(self):
        """Make a payment on a loan."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Make Loan Payment =====" + Style.RESET_ALL)
        
        try:
            loans = self.loan_service.get_user_loans(self.current_user.user_id)
            
            if not loans:
                print("\n" + self.INFO_COLOR + "You don't have any loans yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            # Filter loans that can accept payments (active, approved, or pending)
            payable_loans = [loan for loan in loans if loan.status.lower() in ["active", "approved", "pending"]]
            
            if not payable_loans:
                print("\n" + self.INFO_COLOR + "You don't have any loans to make payments on." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return
            
            print(self.MENU_COLOR + "Select Loan:")
            for i, loan in enumerate(payable_loans, 1):
                remaining = self.loan_service.calculate_remaining_balance(loan.loan_id)
                monthly = self.loan_service.monthly_payment(loan.loan_id)
                print(f"{i}. {loan.loan_id} ({loan.loan_type.capitalize()}) - Remaining: ${remaining:.2f}, Monthly Payment: ${monthly:.2f}")
            print("0. Cancel")
            
            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
            
            if choice == "0":
                return
            
            try:
                loan_index = int(choice) - 1
                if loan_index < 0 or loan_index >= len(payable_loans):
                    raise ValueError("Invalid loan selection.")
                
                selected_loan = payable_loans[loan_index]
                monthly_payment = self.loan_service.monthly_payment(selected_loan.loan_id)
                
                print("\n" + self.MENU_COLOR + "Select Payment Option:")
                print(f"1. Regular Monthly Payment (${monthly_payment:.2f})")
                print("2. Custom Payment Amount")
                print("0. Cancel")
                
                payment_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)
                
                if payment_choice == "0":
                    return
                elif payment_choice == "1":
                    payment_amount = monthly_payment
                elif payment_choice == "2":
                    payment_amount = float(input(self.INPUT_COLOR + "Enter payment amount: $" + Style.RESET_ALL))
                else:
                    print("\n" + self.ERROR_COLOR + "Invalid choice." + Style.RESET_ALL)
                    input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                    return

                if payment_amount <= 0:
                    raise ValueError("Payment amount must be greater than zero.")

                # Select source account
                accounts = self.account_service.get_user_accounts(self.current_user.user_id)
                active_accounts = [account for account in accounts if account.status.lower() == "active"]

                if not active_accounts:
                    print("\n" + self.ERROR_COLOR + "You don't have any active accounts to make a payment from." + Style.RESET_ALL)
                    input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                    return

                print("\n" + self.MENU_COLOR + "Select Source Account for Payment:")
                for i, account in enumerate(active_accounts, 1):
                    print(f"{i}. {account.account_number} ({account.account_type.capitalize()}) - Balance: ${account.balance:.2f}")
                print("0. Cancel")

                source_choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)

                if source_choice == "0":
                    return

                source_index = int(source_choice) - 1
                if source_index < 0 or source_index >= len(active_accounts):
                    raise ValueError("Invalid account selection.")

                source_account = active_accounts[source_index]

                if source_account.balance < payment_amount:
                    raise ValueError("Insufficient funds in the selected account.")

                # Make payment
                self.loan_service.make_payment(selected_loan.loan_id, payment_amount, source_account.account_id)

                print("\n" + self.SUCCESS_COLOR + f"Payment of ${payment_amount:.2f} for loan {selected_loan.loan_id} was successful." + Style.RESET_ALL)
                
                remaining_balance = self.loan_service.calculate_remaining_balance(selected_loan.loan_id)
                print(f"{self.INFO_COLOR}Remaining Loan Balance:{Style.RESET_ALL} {self.AMOUNT_COLOR}${remaining_balance:.2f}{Style.RESET_ALL}")

            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)

    def _view_payment_schedule(self):
        """View the payment schedule for a loan."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Loan Payment Schedule ======" + Style.RESET_ALL)

        try:
            loans = self.loan_service.get_user_loans(self.current_user.user_id)

            if not loans:
                print("\n" + self.INFO_COLOR + "You don't have any loans yet." + Style.RESET_ALL)
                input(self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
                return

            print(self.MENU_COLOR + "Select Loan:")
            for i, loan in enumerate(loans, 1):
                print(f"{i}. {loan.loan_id} ({loan.loan_type.capitalize()})")
            print("0. Cancel")

            choice = input("\n" + self.INPUT_COLOR + "Enter your choice: " + Style.RESET_ALL)

            if choice == "0":
                return

            try:
                loan_index = int(choice) - 1
                if loan_index < 0 or loan_index >= len(loans):
                    raise ValueError("Invalid loan selection.")

                selected_loan = loans[loan_index]
                schedule = self.loan_service.get_payment_schedule(selected_loan.loan_id)

                self._clear_screen()
                print("\n" + self.HEADER_COLOR + f" Payment Schedule for Loan ID: {selected_loan.loan_id} " + Style.RESET_ALL)
                print(f"{self.INFO_COLOR}{'Payment #':<12} {'Due Date':<15} {'Payment':<15} {'Principal':<15} {'Interest':<15} {'Remaining':<15}{Style.RESET_ALL}")
                print("-" * 90)

                for item in schedule:
                    print(f"{item['payment_number']:<12} {item['payment_date'].strftime('%Y-%m-%d'):<15} {self.AMOUNT_COLOR}${item['payment_amount']:.2f}{Style.RESET_ALL:<15} ${item['principal_payment']:.2f}{' ':<15} ${item['interest_payment']:.2f}{' ':<15} ${item['remaining_principal']:.2f}")

            except ValueError as e:
                print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)

        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)

    def _view_profile(self):
        """View the current user's profile."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Your Profile ======" + Style.RESET_ALL)
        
        user = self.current_user
        print(f"{self.INFO_COLOR}Name:{Style.RESET_ALL} {user.first_name} {user.last_name}")
        print(f"{self.INFO_COLOR}Email:{Style.RESET_ALL} {user.email}")
        print(f"{self.INFO_COLOR}Phone:{Style.RESET_ALL} {user.phone}")
        print(f"{self.INFO_COLOR}Address:{Style.RESET_ALL} {user.address}")
        print(f"{self.INFO_COLOR}Member Since:{Style.RESET_ALL} {user.created_at.strftime('%Y-%m-%d')}")
        
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)

    def _update_user(self):
        """Update the current user's profile."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Update Profile ======" + Style.RESET_ALL)
        
        try:
            user = self.current_user
            
            print(f"{self.INFO_COLOR}Enter new information (leave blank to keep current value):{Style.RESET_ALL}")
            
            first_name = input(f"First Name ({user.first_name}): ") or user.first_name
            last_name = input(f"Last Name ({user.last_name}): ") or user.last_name
            phone = input(f"Phone ({user.phone}): ") or user.phone
            address = input(f"Address ({user.address}): ") or user.address
            
            # Update user object with new information
            user.update_personal_info(
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                address=address
            )
            
            # Save updated user through auth service
            if self.auth_service.update_user(user):
                print("\n" + self.SUCCESS_COLOR + "Profile updated successfully!" + Style.RESET_ALL)
            else:
                raise Exception("Failed to update profile")
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
            
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)

    def _change_password(self):
        """Change the current user's password."""
        self._clear_screen()
        print("\n" + self.TITLE_COLOR + "===== Change Password ======" + Style.RESET_ALL)
        
        try:
            current_password = getpass.getpass(self.INPUT_COLOR + "Current Password: " + Style.RESET_ALL)
            new_password = getpass.getpass(self.INPUT_COLOR + "New Password: " + Style.RESET_ALL)
            confirm_password = getpass.getpass(self.INPUT_COLOR + "Confirm New Password: " + Style.RESET_ALL)
            
            if new_password != confirm_password:
                raise ValueError("New passwords do not match.")
            
            self.auth_service.change_password(self.current_user.user_id, current_password, new_password)
            
            print("\n" + self.SUCCESS_COLOR + "Password changed successfully!" + Style.RESET_ALL)
        except Exception as e:
            print("\n" + self.ERROR_COLOR + f"Error: {str(e)}" + Style.RESET_ALL)
            
        input("\n" + self.INPUT_COLOR + "Press Enter to continue..." + Style.RESET_ALL)
