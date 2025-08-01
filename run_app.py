"""
Application Launcher Script
This script handles dependency installation and launches the main application.
"""

import subprocess
import sys
import os
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    return True


def install_dependencies():
    """Install required Python packages."""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("Error: requirements.txt not found!")
        return False
    
    try:
        print("Installing required packages...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("✓ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False


def check_gnupg():
    """Check if GnuPG is available on the system."""
    try:
        subprocess.run(["gpg", "--version"], 
                      capture_output=True, check=True)
        print("✓ GnuPG is available")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠ GnuPG not found on system PATH")
        print("Please install GnuPG:")
        print("  Windows: Download from https://gpg4win.org/")
        print("  macOS: brew install gnupg")
        print("  Linux: sudo apt-get install gnupg")
        return False


def launch_application():
    """Launch the main application."""
    main_script = Path(__file__).parent / "unified_app.py"
    
    if not main_script.exists():
        print("Error: unified_app.py not found!")
        return False
    
    try:
        print("Launching Unified File Processing & PGP Tool...")
        subprocess.run([sys.executable, str(main_script)])
        return True
    except Exception as e:
        print(f"✗ Failed to launch application: {e}")
        return False


def main():
    """Main launcher function."""
    print("File Processing & PGP Encryption Tool")
    print("=" * 45)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    # Install dependencies
    print("\n1. Checking dependencies...")
    if not install_dependencies():
        input("Press Enter to exit...")
        return
    
    # Check GnuPG availability
    print("\n2. Checking GnuPG installation...")
    gnupg_available = check_gnupg()
    
    if not gnupg_available:
        response = input("\nContinue without GnuPG? PGP features will not work. (y/N): ")
        if response.lower() != 'y':
            print("Please install GnuPG and run again.")
            input("Press Enter to exit...")
            return
    
    # Launch application
    print("\n3. Starting application...")
    launch_application()


if __name__ == "__main__":
    main()