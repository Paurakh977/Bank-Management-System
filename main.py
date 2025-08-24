"""Bank Management System - Main Application

This is the main entry point for the Bank Management System application.
It provides a command-line interface for users to interact with the system.
"""

import sys
from ui import BankCLI
from services.file_service import FileService

def main():
    """Main function to start the Bank Management System."""
    # Create data directories if they don't exist
    file_service = FileService()
    file_service.ensure_data_directories()
    
    # Start the CLI interface
    cli = BankCLI()
    cli.start()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting Bank Management System. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)