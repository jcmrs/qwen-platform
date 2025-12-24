"""
Core package for the Research and Knowledge Distillation System

This package contains core system components including modules, observability, and feedback systems.
"""

from .modules import ModuleManager, ModuleInterface, run_with_modules
from .observability import ResearchObserver, ActivityType

__all__ = [
    'ModuleManager',
    'ModuleInterface',
    'run_with_modules',
    'ResearchObserver',
    'ActivityType'
]