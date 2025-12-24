"""
Unit tests for the configuration management system
"""

import unittest
import tempfile
import os
from src.config.config_manager import ConfigManager


class TestConfigManager(unittest.TestCase):
    """Test the ConfigManager class"""
    
    def setUp(self):
        """Set up a temporary config file for testing"""
        # Create a temporary config file
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.ini')
        self.temp_config.write("""
[project]
name = Test Project
version = 1.0.0

[research]
materials_dir = test/materials
findings_dir = test/findings
discovery_depth = 5

[distillation]
confidence_threshold = 0.75
human_validation_required = false
""")
        self.temp_config.close()
    
    def tearDown(self):
        """Clean up the temporary config file"""
        os.unlink(self.temp_config.name)
    
    def test_config_loading(self):
        """Test loading configuration from file"""
        config = ConfigManager(self.temp_config.name)
        
        # Test getting string values
        project_name = config.get('project', 'name')
        self.assertEqual(project_name, 'Test Project')
        
        # Test getting int values
        discovery_depth = config.getint('research', 'discovery_depth')
        self.assertEqual(discovery_depth, 5)
        
        # Test getting float values
        confidence_threshold = config.getfloat('distillation', 'confidence_threshold')
        self.assertEqual(confidence_threshold, 0.75)
        
        # Test getting boolean values
        human_validation = config.getboolean('distillation', 'human_validation_required')
        self.assertFalse(human_validation)
    
    def test_config_setting(self):
        """Test setting configuration values"""
        config = ConfigManager(self.temp_config.name)
        
        # Set a new value
        config.set('research', 'new_param', 'new_value')
        
        # Retrieve the new value
        new_value = config.get('research', 'new_param')
        self.assertEqual(new_value, 'new_value')
    
    def test_config_fallback(self):
        """Test fallback values"""
        config = ConfigManager(self.temp_config.name)
        
        # Test fallback for non-existent key
        fallback_value = config.get('nonexistent', 'key', fallback='default')
        self.assertEqual(fallback_value, 'default')
    
    def test_has_section_and_option(self):
        """Test checking for sections and options"""
        config = ConfigManager(self.temp_config.name)
        
        # Test existing section
        self.assertTrue(config.has_section('project'))
        self.assertFalse(config.has_section('nonexistent'))
        
        # Test existing option
        self.assertTrue(config.has_option('project', 'name'))
        self.assertFalse(config.has_option('project', 'nonexistent'))
    
    def test_sections_and_items(self):
        """Test getting all sections and items"""
        config = ConfigManager(self.temp_config.name)
        
        sections = config.sections()
        self.assertIn('project', sections)
        self.assertIn('research', sections)
        self.assertIn('distillation', sections)
        
        project_items = config.items('project')
        self.assertIn(('name', 'Test Project'), project_items)
        self.assertIn(('version', '1.0.0'), project_items)


if __name__ == '__main__':
    unittest.main()