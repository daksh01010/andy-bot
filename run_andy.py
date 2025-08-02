#!/usr/bin/env python3
"""
Runner script for ANDY AI Video Content Creator
This script sets up the Python path correctly and runs the main application.
"""
import sys
import os

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Now import and run the main application
if __name__ == "__main__":
    from main import main
    main()
