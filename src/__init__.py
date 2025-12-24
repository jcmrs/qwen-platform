"""
Main package initialization for the Research and Knowledge Distillation System
"""

# Import main components for easy access
from .config.config_manager import get_config
from .graph.graph_db import GraphDB, Node, Edge
from .api.api import run_api_server

# Define what gets imported with "from rkds import *"
__all__ = [
    'get_config',
    'GraphDB', 
    'Node',
    'Edge',
    'run_api_server'
]

# Package version
__version__ = '1.0.0'
__author__ = 'Research and Knowledge Distillation System'