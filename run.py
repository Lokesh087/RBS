# run.py – Spice Garden Restaurant Billing System (Web Application Server)
# TQM Project: Q09 – Web Migration Edition
# Start the web server: python run.py
# Access via browser: http://127.0.0.1:5000

import os
import sys

# Ensure project root is in Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app

app = create_app()

if __name__ == "__main__":
    host = "127.0.0.1"
    port = 5000

    print("=" * 68)
    print("  🍽️  SPICE GARDEN – RESTAURANT BILLING SYSTEM (WEB EDITION)  ")
    print("=" * 68)
    print(f"  * Web Server running at: http://{host}:{port}")
    print("  * Default Admin Login : admin / admin123")
    print("  * TQM Project Goal    : Q09 (Reduce Software Defects & Maintain TQM)")
    print("  * Desktop Tkinter App : python desktop_app.py (Preserved)")
    print("=" * 68)

    app.run(host=host, port=port, debug=True)
