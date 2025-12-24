"""
Configuration management system for the Research and Knowledge Distillation System
Provides centralized configuration management following Python best practices
"""

import configparser
import os
from pathlib import Path
from typing import Any, Optional, Dict, Union
import logging


class ConfigManager:
    """Centralized configuration manager for the application"""
    
    def __init__(self, config_file: str = None, env_prefix: str = "RKDS_"):
        """
        Initialize the configuration manager
        
        Args:
            config_file: Path to the configuration file (defaults to config/app_config.ini)
            env_prefix: Prefix for environment variables (defaults to RKDS_)
        """
        self.config_file = config_file or os.path.join("config", "app_config.ini")
        self.env_prefix = env_prefix
        self.config = configparser.ConfigParser()
        
        # Load configuration from file
        self.load_config()
        
        # Override with environment variables
        self._apply_environment_overrides()
    
    def load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            self.config.read(self.config_file)
        else:
            # Create default configuration if file doesn't exist
            self._create_default_config()
            self.save_config()
    
    def _create_default_config(self):
        """Create a default configuration"""
        self.config['project'] = {
            'name': 'Research and Knowledge Distillation System',
            'version': '1.0.0',
            'description': 'A system for progressive discovery and wisdom distillation'
        }
        
        self.config['system'] = {
            'name': 'Research and Knowledge Distillation System',
            'version': '1.0.0',
            'description': 'A system for progressive discovery and wisdom distillation'
        }
        
        self.config['research'] = {
            'materials_dir': 'data/research/materials',
            'findings_dir': 'data/research/findings',
            'discovery_depth': '3',
            'auto_verify_sources': 'true'
        }
        
        self.config['distillation'] = {
            'knowledge_dir': 'data/distillation/knowledge',
            'wisdom_dir': 'data/distillation/wisdom',
            'human_validation_required': 'true',
            'confidence_threshold': '0.8'
        }
        
        self.config['graph'] = {
            'database_type': 'in_memory',
            'storage_path': 'data/graph_data'
        }
        
        self.config['memory'] = {
            'index_path': 'data/memory_index',
            'retention_period': '365'
        }
        
        self.config['integration'] = {
            'api_enabled': 'true',
            'api_host': 'localhost',
            'api_port': '8080',
            'webhook_secret': 'changeme'
        }
        
        self.config['automation'] = {
            'auto_process_new_materials': 'true',
            'scheduled_discovery': 'false',
            'discovery_interval': '3600'
        }
        
        self.config['modules'] = {
            'active_modules': 'research, distillation, graph',
            'module_directory': 'src/modules'
        }
        
        self.config['logging'] = {
            'level': 'INFO',
            'file': 'logs/app.log',
            'max_size': '10MB',
            'backup_count': '5'
        }
        
        self.config['paths'] = {
            'data_dir': 'data',
            'logs_dir': 'logs',
            'temp_dir': 'temp'
        }
    
    def save_config(self):
        """Save configuration to file"""
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        
        with open(self.config_file, 'w') as configfile:
            self.config.write(configfile)
    
    def _apply_environment_overrides(self):
        """Apply environment variable overrides to configuration"""
        for section_name in self.config.sections():
            for key, value in self.config.items(section_name):
                env_key = f"{self.env_prefix}{section_name.upper()}_{key.upper()}"
                env_value = os.environ.get(env_key)
                if env_value is not None:
                    self.config.set(section_name, key, env_value)
    
    def get(self, section: str, key: str, fallback: Any = None) -> Any:
        """
        Get a configuration value
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Fallback value if key doesn't exist
            
        Returns:
            Configuration value or fallback
        """
        return self.config.get(section, key, fallback=fallback)
    
    def getint(self, section: str, key: str, fallback: int = 0) -> int:
        """
        Get an integer configuration value
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Fallback value if key doesn't exist
            
        Returns:
            Configuration value as integer or fallback
        """
        return self.config.getint(section, key, fallback=fallback)
    
    def getfloat(self, section: str, key: str, fallback: float = 0.0) -> float:
        """
        Get a float configuration value
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Fallback value if key doesn't exist
            
        Returns:
            Configuration value as float or fallback
        """
        return self.config.getfloat(section, key, fallback=fallback)
    
    def getboolean(self, section: str, key: str, fallback: bool = False) -> bool:
        """
        Get a boolean configuration value
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Fallback value if key doesn't exist
            
        Returns:
            Configuration value as boolean or fallback
        """
        return self.config.getboolean(section, key, fallback=fallback)
    
    def set(self, section: str, key: str, value: str):
        """
        Set a configuration value
        
        Args:
            section: Configuration section name
            key: Configuration key name
            value: Configuration value to set
        """
        if not self.config.has_section(section):
            self.config.add_section(section)
        
        self.config.set(section, key, str(value))
    
    def has_section(self, section: str) -> bool:
        """
        Check if a section exists in the configuration
        
        Args:
            section: Configuration section name
            
        Returns:
            True if section exists, False otherwise
        """
        return self.config.has_section(section)
    
    def has_option(self, section: str, option: str) -> bool:
        """
        Check if an option exists in a section
        
        Args:
            section: Configuration section name
            option: Configuration option name
            
        Returns:
            True if option exists, False otherwise
        """
        return self.config.has_option(section, option)
    
    def sections(self) -> list:
        """
        Get all section names in the configuration
        
        Returns:
            List of section names
        """
        return self.config.sections()
    
    def items(self, section: str) -> list:
        """
        Get all items in a section
        
        Args:
            section: Configuration section name
            
        Returns:
            List of (key, value) tuples
        """
        return self.config.items(section)
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """
        Get all values in a section as a dictionary
        
        Args:
            section: Configuration section name
            
        Returns:
            Dictionary of configuration values
        """
        if not self.has_section(section):
            return {}
        
        return dict(self.items(section))
    
    def update_section(self, section: str, values: Dict[str, Any]):
        """
        Update multiple values in a section
        
        Args:
            section: Configuration section name
            values: Dictionary of key-value pairs to update
        """
        if not self.config.has_section(section):
            self.config.add_section(section)
        
        for key, value in values.items():
            self.set(section, key, str(value))


# Global configuration instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """
    Get the global configuration manager instance
    
    Returns:
        ConfigManager instance
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def init_config(config_file: str = None) -> ConfigManager:
    """
    Initialize the global configuration manager with a specific config file
    
    Args:
        config_file: Path to the configuration file
        
    Returns:
        ConfigManager instance
    """
    global _config_manager
    _config_manager = ConfigManager(config_file)
    return _config_manager


# Convenience functions for common configuration access
def get_project_config() -> Dict[str, str]:
    """Get project-specific configuration"""
    config = get_config()
    return config.get_section('project')


def get_research_config() -> Dict[str, Any]:
    """Get research-specific configuration"""
    config = get_config()
    return {
        'materials_dir': config.get('research', 'materials_dir'),
        'findings_dir': config.get('research', 'findings_dir'),
        'discovery_depth': config.getint('research', 'discovery_depth'),
        'auto_verify_sources': config.getboolean('research', 'auto_verify_sources')
    }


def get_distillation_config() -> Dict[str, Any]:
    """Get distillation-specific configuration"""
    config = get_config()
    return {
        'knowledge_dir': config.get('distillation', 'knowledge_dir'),
        'wisdom_dir': config.get('distillation', 'wisdom_dir'),
        'human_validation_required': config.getboolean('distillation', 'human_validation_required'),
        'confidence_threshold': config.getfloat('distillation', 'confidence_threshold')
    }


def get_api_config() -> Dict[str, Any]:
    """Get API-specific configuration"""
    config = get_config()
    return {
        'api_enabled': config.getboolean('integration', 'api_enabled'),
        'api_host': config.get('integration', 'api_host'),
        'api_port': config.getint('integration', 'api_port')
    }


def get_graph_config() -> Dict[str, str]:
    """Get graph-specific configuration"""
    config = get_config()
    return {
        'database_type': config.get('graph', 'database_type'),
        'storage_path': config.get('graph', 'storage_path')
    }


def get_paths_config() -> Dict[str, str]:
    """Get paths configuration"""
    config = get_config()
    return {
        'data_dir': config.get('paths', 'data_dir'),
        'logs_dir': config.get('paths', 'logs_dir'),
        'temp_dir': config.get('paths', 'temp_dir')
    }


# Initialize default config on import
get_config()