# run.py – Spice Garden Restaurant Billing System
# TQM Project: Q09 – Reduce Bugs
# Entry point: python run.py  →  http://127.0.0.1:5000
#
# Project Structure:
#   frontend/   ← All HTML templates, CSS, JS, images
#   backend/    ← All Python: routes, modules, DB, quality, tests
#   app/        ← Flask app package (registers blueprints, points to frontend/)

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
    print("  SPICE GARDEN - RESTAURANT BILLING SYSTEM (WEB EDITION)  ")
    print("=" * 68)
    print(f"  Web Server   : http://{host}:{port}")
    print(f"  Frontend     : frontend/templates/ + frontend/static/")
    print(f"  Backend      : backend/ (routes, modules, quality, DB)")
    print()
    print("  Role Portals (username / password):")
    print("    Developer   : developer / dev123")
    print("    Owner       : owner    / owner123")
    print("    Chef        : chef     / chef123")
    print("    Manager     : manager  / manager123")
    print("    Counter     : counter  / counter123")
    print("    Waiter      : waiter   / waiter123")
    print()
    print("  TQM Goal     : Q09 - Reduce Software Defects")
    print("  GitHub       : https://github.com/Lokesh087/RBS")
    print("=" * 68)

    app.run(host=host, port=port, debug=True)
