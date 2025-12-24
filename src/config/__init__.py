"""
Configuration package for the Research and Knowledge Distillation System

This package provides centralized configuration management for the entire system.
"""

from .config_manager import (
    ConfigManager,
    get_config,
    init_config,
    get_project_config,
    get_research_config,
    get_distillation_config,
    get_api_config,
    get_graph_config,
    get_paths_config
)

__all__ = [
    'ConfigManager',
    'get_config',
    'init_config',
    'get_project_config',
    'get_research_config',
    'get_distillation_config',
    'get_api_config',
    'get_graph_config',
    'get_paths_config'
]