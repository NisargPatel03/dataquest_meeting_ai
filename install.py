#!/usr/bin/env python3
"""
VibeNote Installation Script
This script helps install the required dependencies for VibeNote
"""

import subprocess
import sys
import os

def run_command(command):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def install_packages():
    """Install required packages"""
    packages = [
        'Flask==2.3.3',
        'Flask-SocketIO==5.3.6',
        'python-socketio==5.9.0',
        'python-engineio==4.7.1',
        'Werkzeug==2.3.7',
        'eventlet==0.33.3',
        'numpy>=1.26.0'
    ]
    
    print("Installing required packages...")
    for package in packages:
        print(f"Installing {package}...")
        success, output = run_command(f"pip install {package}")
        if success:
            print(f"✅ {package} installed successfully")
        else:
            print(f"❌ Failed to install {package}: {output}")
            return False
    
    return True

def verify_installation():
    """Verify that all packages are installed correctly"""
    print("\nVerifying installation...")
    
    test_imports = [
        'import flask',
        'import flask_socketio',
        'import numpy',
        'import eventlet'
    ]
    
    for test_import in test_imports:
        success, output = run_command(f"python -c \"{test_import}\"")
        if success:
            print(f"✅ {test_import} - OK")
        else:
            print(f"❌ {test_import} - FAILED: {output}")
            return False
    
    return True

def main():
    """Main installation function"""
    print("=" * 60)
    print("🎤 VibeNote Installation Script")
    print("=" * 60)
    print()
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Install packages
    if not install_packages():
        print("\n❌ Installation failed. Please check the error messages above.")
        sys.exit(1)
    
    # Verify installation
    if not verify_installation():
        print("\n❌ Verification failed. Some packages may not be installed correctly.")
        sys.exit(1)
    
    print("\n🎉 Installation completed successfully!")
    print("\nTo start VibeNote, run:")
    print("   python app.py")
    print("\nOr use the launcher:")
    print("   python run.py")

if __name__ == '__main__':
    main()
