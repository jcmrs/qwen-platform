"""
Configuration for pytest
"""

# This file can contain pytest configuration and fixtures
import sys
import os

# Add the src directory to the path so imports work correctly
src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
sys.path.insert(0, src_path)