# Bank Management System

A command-line bank management application built with Python that demonstrates fundamental programming concepts and object-oriented programming principles.

## Features

- User Authentication System
- Account Management (Create, View, Update, Close)
- Multiple Account Types (Savings, Current, Fixed Deposit)
- Transaction Processing (Deposit, Withdrawal, Transfer)
- Loan Management (Apply, View, Pay)
- Credit Card Services
- Statement Generation
- Data Persistence using File System as Database

## Python Concepts Demonstrated

- Variables and Data Types
- Conditional Statements (if-elif-else)
- Loops (for, while, nested loops)
- Functions and Parameters
- Lambda Functions
- List Comprehensions
- Exception Handling
- File I/O Operations
- Object-Oriented Programming
  - Classes and Objects
  - Inheritance
  - Encapsulation
  - Polymorphism

## Project Structure

```
bank_management_system/
├── data/                  # Directory for storing data files
│   ├── accounts/          # Account data
│   ├── users/             # User data
│   ├── transactions/      # Transaction records
│   └── loans/             # Loan records
├── models/                # Contains class definitions
│   ├── __init__.py
│   ├── user.py            # User class definition
│   ├── account.py         # Account class and subclasses
│   ├── transaction.py     # Transaction class
│   └── loan.py            # Loan class
├── services/              # Business logic layer
│   ├── __init__.py
│   ├── auth_service.py    # Authentication operations
│   ├── account_service.py # Account operations
│   ├── transaction_service.py # Transaction operations
│   ├── loan_service.py    # Loan operations
│   └── file_service.py    # File operations for persistence
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── validators.py      # Input validation
│   ├── generators.py      # ID/Number generators
│   └── helpers.py         # Helper functions
├── ui/                    # User interface layer
│   ├── __init__.py
│   ├── main_menu.py       # Main menu interface
│   ├── auth_menu.py       # Authentication menu
│   ├── account_menu.py    # Account management menu
│   └── transaction_menu.py # Transaction menu
├── main.py                # Entry point of the application
└── README.md              # Project documentation
```

# How to Run
## install uv
### windows
```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
### mac
```
curl -LsSf https://astral.sh/uv/install.sh | sh
```
## install dependencies
```
uv sync
```
## run the application
```
uv run main.py
```

## Requirements

- Python 3.6 or higher