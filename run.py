#!/usr/bin/env python3
"""
VibeNote Application Launcher
Run this script to start the VibeNote AI Meeting Assistant Platform
"""

import os
import sys
from app import app, socketio

def main():
    """Main application entry point"""
    print("=" * 60)
    print("🎤 VibeNote - AI Meeting Assistant Platform")
    print("=" * 60)
    print()
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Check if required packages are installed
    try:
        import flask
        import flask_socketio
        import numpy
        print("✅ Required packages are installed")
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("   Please run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Display startup information
    print()
    print("🚀 Starting VibeNote server...")
    print("   • Web interface: http://localhost:5000")
    print("   • WebSocket: ws://localhost:5000/socket.io/")
    print("   • Debug mode: ON")
    print()
    print("📋 Quick Start:")
    print("   1. Open http://localhost:5000 in your browser")
    print("   2. Enter any username to login")
    print("   3. Create a new meeting")
    print("   4. Click 'Start Audio' to begin recording")
    print()
    print("⚠️  Important:")
    print("   • Allow microphone access when prompted")
    print("   • Use Chrome, Firefox, or Edge for best compatibility")
    print("   • Press Ctrl+C to stop the server")
    print()
    print("=" * 60)
    
    try:
        # Start the application
        socketio.run(
            app, 
            debug=True, 
            host='0.0.0.0', 
            port=5000,
            log_output=True
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
        print("Thank you for using VibeNote! 👋")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
