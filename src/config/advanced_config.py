"""
Advanced configuration and extension APIs
Implements configuration management and extension APIs for the system
"""

from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime
import json
import importlib
import sys
import os
from enum import Enum
from abc import ABC, abstractmethod
import configparser
from graph_db import GraphDB, Node, Edge
from modules import ModuleInterface
from observability import ResearchObserver, ActivityType


class ConfigScope(Enum):
    """Scopes for configuration"""
    SYSTEM = "system"
    USER = "user"
    SESSION = "session"
    COMPONENT = "component"


class ExtensionType(Enum):
    """Types of extensions"""
    MODULE = "module"
    PLUGIN = "plugin"
    INTEGRATION = "integration"
    CUSTOM_ACTION = "custom_action"


class ConfigurationAPI:
    """API for managing system configuration"""
    
    def __init__(self, config_file: str = "config.ini"):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
        self.observers = []
        self.config_history = []
    
    def get_value(self, section: str, key: str, default: Any = None) -> Any:
        """Get a configuration value"""
        try:
            return self.config.get(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return default
    
    def set_value(self, section: str, key: str, value: Any):
        """Set a configuration value"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        
        self.config.set(section, key, str(value))
        
        # Record the change
        self.config_history.append({
            'timestamp': datetime.now().isoformat(),
            'section': section,
            'key': key,
            'value': value,
            'action': 'set'
        })
        
        # Notify observers
        self._notify_observers(section, key, value)
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get all values in a section"""
        if not self.config.has_section(section):
            return {}
        
        return dict(self.config.items(section))
    
    def set_section(self, section: str, values: Dict[str, Any]):
        """Set multiple values in a section"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        
        for key, value in values.items():
            self.config.set(section, key, str(value))
        
        # Record the changes
        for key, value in values.items():
            self.config_history.append({
                'timestamp': datetime.now().isoformat(),
                'section': section,
                'key': key,
                'value': value,
                'action': 'set'
            })
        
        # Notify observers
        for key, value in values.items():
            self._notify_observers(section, key, value)
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as configfile:
            self.config.write(configfile)
    
    def register_observer(self, callback: Callable[[str, str, Any], None]):
        """Register an observer for configuration changes"""
        self.observers.append(callback)
    
    def _notify_observers(self, section: str, key: str, value: Any):
        """Notify all observers of a configuration change"""
        for observer in self.observers:
            try:
                observer(section, key, value)
            except Exception as e:
                print(f"Error notifying observer: {e}")
    
    def get_config_history(self) -> List[Dict[str, Any]]:
        """Get the history of configuration changes"""
        return self.config_history
    
    def reset_to_defaults(self, section: str = None):
        """Reset configuration to defaults"""
        if section:
            # Reset a specific section
            if self.config.has_section(section):
                self.config.remove_section(section)
        else:
            # Reset all configuration
            self.config.clear()
            self.config.read_dict({
                'system': {
                    'name': 'Research and Knowledge Distillation System',
                    'version': '0.1.0'
                },
                'research': {
                    'auto_verify_sources': 'true',
                    'discovery_depth': '3'
                },
                'distillation': {
                    'human_validation_required': 'true',
                    'confidence_threshold': '0.8'
                },
                'graph': {
                    'database_type': 'in_memory'
                },
                'integration': {
                    'api_enabled': 'true',
                    'api_port': '8080'
                }
            })


class ExtensionAPI:
    """API for managing extensions and plugins"""
    
    def __init__(self, graph_db: GraphDB, config_api: ConfigurationAPI = None):
        self.graph_db = graph_db
        self.config_api = config_api
        self.extensions: Dict[str, Any] = {}
        self.extension_types: Dict[str, ExtensionType] = {}
        self.extension_metadata: Dict[str, Dict[str, Any]] = {}
        self.active_extensions: List[str] = []
    
    def register_extension(self, name: str, extension: Any, ext_type: ExtensionType, 
                          metadata: Dict[str, Any] = None):
        """Register an extension"""
        self.extensions[name] = extension
        self.extension_types[name] = ext_type
        self.extension_metadata[name] = metadata or {}
        
        # Store in graph if needed
        if hasattr(extension, 'to_node'):
            try:
                node = extension.to_node()
                if node:
                    self.graph_db.add_node(node)
            except:
                pass  # Extension doesn't have graph integration
    
    def load_extension_from_file(self, file_path: str, class_name: str) -> Optional[Any]:
        """Load an extension from a Python file"""
        try:
            # Add directory to path if not already there
            dir_path = os.path.dirname(file_path)
            if dir_path not in sys.path:
                sys.path.insert(0, dir_path)
            
            # Import the module
            module_name = os.path.splitext(os.path.basename(file_path))[0]
            module = importlib.import_module(module_name)
            
            # Get the class
            extension_class = getattr(module, class_name)
            
            # Create an instance
            extension = extension_class()
            
            return extension
        except Exception as e:
            print(f"Error loading extension from {file_path}: {e}")
            return None
    
    def activate_extension(self, name: str) -> bool:
        """Activate an extension"""
        if name in self.extensions and name not in self.active_extensions:
            try:
                extension = self.extensions[name]
                if hasattr(extension, 'activate'):
                    extension.activate()
                self.active_extensions.append(name)
                return True
            except Exception as e:
                print(f"Error activating extension {name}: {e}")
                return False
        return False
    
    def deactivate_extension(self, name: str) -> bool:
        """Deactivate an extension"""
        if name in self.active_extensions:
            try:
                extension = self.extensions[name]
                if hasattr(extension, 'deactivate'):
                    extension.deactivate()
                self.active_extensions.remove(name)
                return True
            except Exception as e:
                print(f"Error deactivating extension {name}: {e}")
                return False
        return False
    
    def get_extension(self, name: str) -> Optional[Any]:
        """Get an extension by name"""
        return self.extensions.get(name)
    
    def list_extensions(self) -> List[Dict[str, Any]]:
        """List all registered extensions"""
        extensions_list = []
        for name, extension in self.extensions.items():
            extensions_list.append({
                'name': name,
                'type': self.extension_types[name].value,
                'active': name in self.active_extensions,
                'metadata': self.extension_metadata[name]
            })
        return extensions_list
    
    def execute_extension(self, name: str, method: str, *args, **kwargs) -> Any:
        """Execute a method on an extension"""
        extension = self.get_extension(name)
        if extension and hasattr(extension, method):
            method_to_call = getattr(extension, method)
            return method_to_call(*args, **kwargs)
        else:
            raise AttributeError(f"Extension '{name}' does not have method '{method}'")


class ExtensionPoint(ABC):
    """Base class for extension points"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.enabled = True
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """Execute the extension point"""
        pass


class DiscoveryExtension(ExtensionPoint):
    """Extension point for discovery functionality"""
    
    def __init__(self, name: str, discovery_function: Callable):
        super().__init__(name, "Custom discovery extension")
        self.discovery_function = discovery_function
    
    def execute(self, *args, **kwargs) -> Any:
        """Execute the discovery function"""
        if self.enabled:
            return self.discovery_function(*args, **kwargs)
        return None


class ProcessingExtension(ExtensionPoint):
    """Extension point for processing functionality"""
    
    def __init__(self, name: str, processing_function: Callable):
        super().__init__(name, "Custom processing extension")
        self.processing_function = processing_function
    
    def execute(self, node: Node) -> Node:
        """Execute the processing function on a node"""
        if self.enabled:
            return self.processing_function(node)
        return node


class ValidationExtension(ExtensionPoint):
    """Extension point for validation functionality"""
    
    def __init__(self, name: str, validation_function: Callable):
        super().__init__(name, "Custom validation extension")
        self.validation_function = validation_function
    
    def execute(self, node: Node) -> Dict[str, Any]:
        """Execute the validation function on a node"""
        if self.enabled:
            return self.validation_function(node)
        return {'valid': True, 'message': 'Extension disabled'}


class APIService:
    """Service for exposing APIs"""
    
    def __init__(self, graph_db: GraphDB, config_api: ConfigurationAPI, 
                 extension_api: ExtensionAPI):
        self.graph_db = graph_db
        self.config_api = config_api
        self.extension_api = extension_api
        self.api_endpoints = {}
        self.middleware = []
    
    def add_endpoint(self, path: str, handler: Callable, methods: List[str] = None):
        """Add an API endpoint"""
        if methods is None:
            methods = ['GET', 'POST']
        
        self.api_endpoints[path] = {
            'handler': handler,
            'methods': methods
        }
    
    def add_middleware(self, middleware_func: Callable):
        """Add middleware to the API"""
        self.middleware.append(middleware_func)
    
    def handle_request(self, path: str, method: str = 'GET', data: Any = None) -> Any:
        """Handle an API request"""
        # Apply middleware
        for middleware in self.middleware:
            data = middleware(path, method, data)
        
        # Find and execute the appropriate handler
        if path in self.api_endpoints:
            endpoint = self.api_endpoints[path]
            if method in endpoint['methods']:
                return endpoint['handler'](data)
            else:
                raise ValueError(f"Method {method} not allowed for path {path}")
        else:
            raise ValueError(f"No handler for path {path}")


class ExtensionManager:
    """Manager for all extension-related functionality"""
    
    def __init__(self, graph_db: GraphDB, config_api: ConfigurationAPI = None):
        self.graph_db = graph_db
        self.config_api = config_api
        self.extension_api = ExtensionAPI(graph_db, config_api)
        self.api_service = APIService(graph_db, config_api, self.extension_api)
    
    def create_discovery_extension(self, name: str, discovery_function: Callable) -> DiscoveryExtension:
        """Create and register a discovery extension"""
        extension = DiscoveryExtension(name, discovery_function)
        self.extension_api.register_extension(
            name, 
            extension, 
            ExtensionType.CUSTOM_ACTION,
            {'category': 'discovery', 'function': discovery_function.__name__}
        )
        return extension
    
    def create_processing_extension(self, name: str, processing_function: Callable) -> ProcessingExtension:
        """Create and register a processing extension"""
        extension = ProcessingExtension(name, processing_function)
        self.extension_api.register_extension(
            name, 
            extension, 
            ExtensionType.CUSTOM_ACTION,
            {'category': 'processing', 'function': processing_function.__name__}
        )
        return extension
    
    def create_validation_extension(self, name: str, validation_function: Callable) -> ValidationExtension:
        """Create and register a validation extension"""
        extension = ValidationExtension(name, validation_function)
        self.extension_api.register_extension(
            name, 
            extension, 
            ExtensionType.CUSTOM_ACTION,
            {'category': 'validation', 'function': validation_function.__name__}
        )
        return extension
    
    def install_module_extension(self, module_name: str, module_path: str = None) -> bool:
        """Install a module as an extension"""
        try:
            # Load the module
            if module_path:
                module = self.extension_api.load_extension_from_file(module_path, module_name)
            else:
                module = importlib.import_module(module_name)
            
            if module:
                # Register as an extension
                self.extension_api.register_extension(
                    module_name,
                    module,
                    ExtensionType.MODULE,
                    {'type': 'module', 'path': module_path}
                )
                
                # Activate the module if it has an activate method
                self.extension_api.activate_extension(module_name)
                
                return True
        except Exception as e:
            print(f"Error installing module extension {module_name}: {e}")
        
        return False
    
    def get_api_service(self) -> APIService:
        """Get the API service"""
        return self.api_service


class AdvancedConfigurationSystem:
    """Main system for advanced configuration and extensions"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        
        # Initialize configuration API
        self.config_api = ConfigurationAPI()
        
        # Initialize extension manager
        self.extension_manager = ExtensionManager(graph_db, self.config_api)
        
        # Register configuration change observer
        self.config_api.register_observer(self._on_config_change)
    
    def _on_config_change(self, section: str, key: str, value: Any):
        """Handle configuration change events"""
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Configuration changed: {section}.{key} = {value}",
                metadata={'section': section, 'key': key, 'value': value}
            )
    
    def get_config_api(self) -> ConfigurationAPI:
        """Get the configuration API"""
        return self.config_api
    
    def get_extension_manager(self) -> ExtensionManager:
        """Get the extension manager"""
        return self.extension_manager
    
    def setup_default_extensions(self):
        """Setup default extensions for the system"""
        # Create a sample discovery extension
        def sample_discovery(url: str):
            # This would implement custom discovery logic
            return [{'url': url, 'title': f'Sample discovery for {url}', 'content': 'Sample content'}]
        
        discovery_ext = self.extension_manager.create_discovery_extension(
            'sample_discovery', sample_discovery
        )
        
        # Create a sample processing extension
        def sample_processing(node: Node):
            # This would implement custom processing logic
            processed_content = f"PROCESSED: {node.content}"
            node.content = processed_content
            return node
        
        processing_ext = self.extension_manager.create_processing_extension(
            'sample_processing', sample_processing
        )
        
        # Create a sample validation extension
        def sample_validation(node: Node):
            # This would implement custom validation logic
            is_valid = len(node.content) > 10
            return {
                'valid': is_valid,
                'message': 'Content length check' if is_valid else 'Content too short',
                'confidence': 0.8 if is_valid else 0.2
            }
        
        validation_ext = self.extension_manager.create_validation_extension(
            'sample_validation', sample_validation
        )
        
        # Activate the extensions
        self.extension_manager.extension_api.activate_extension('sample_discovery')
        self.extension_manager.extension_api.activate_extension('sample_processing')
        self.extension_manager.extension_api.activate_extension('sample_validation')
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        return {
            'configuration': {
                'sections': self.config_api.config.sections(),
                'history_size': len(self.config_api.config_history)
            },
            'extensions': {
                'total_registered': len(self.extension_manager.extension_api.extensions),
                'active_count': len(self.extension_manager.extension_api.active_extensions),
                'list': self.extension_manager.extension_api.list_extensions()
            },
            'graph_info': {
                'node_count': len(self.graph_db.nodes),
                'edge_count': len(self.graph_db.edges)
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def save_system_state(self, file_path: str):
        """Save the entire system state to a file"""
        system_state = {
            'configuration': {section: dict(self.config_api.config.items(section)) 
                            for section in self.config_api.config.sections()},
            'extensions': {
                'active': self.extension_manager.extension_api.active_extensions,
                'metadata': self.extension_manager.extension_api.extension_metadata
            },
            'config_history': self.config_api.config_history,
            'graph_nodes': {node_id: node.to_dict() for node_id, node in self.graph_db.nodes.items()},
            'graph_edges': [edge.to_dict() for edge in self.graph_db.edges],
            'saved_at': datetime.now().isoformat()
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(system_state, f, indent=2)
    
    def load_system_state(self, file_path: str):
        """Load the entire system state from a file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            system_state = json.load(f)
        
        # Restore configuration
        self.config_api.config.clear()
        self.config_api.config.read_dict(system_state['configuration'])
        
        # Restore config history
        self.config_api.config_history = system_state['config_history']
        
        # Note: Extensions and graph state would need special handling to restore properly
        # This is a simplified implementation


# Example extension class that could be loaded dynamically
class ExampleModule(ModuleInterface):
    """Example module that can be loaded as an extension"""
    
    def __init__(self):
        self.initialized = False
        self.name = "ExampleModule"
    
    def initialize(self, config: configparser.ConfigParser) -> bool:
        """Initialize the module"""
        print(f"{self.name} initialized")
        self.initialized = True
        return True
    
    def execute(self, *args, **kwargs) -> Any:
        """Execute the module's main function"""
        if not self.initialized:
            raise RuntimeError("Module not initialized")
        
        action = kwargs.get('action', 'default')
        if action == 'process':
            content = kwargs.get('content', '')
            return f"Processed: {content}"
        else:
            return f"{self.name} executed with args: {args}, kwargs: {kwargs}"
    
    def shutdown(self) -> bool:
        """Shutdown the module"""
        self.initialized = False
        print(f"{self.name} shut down")
        return True


# Example usage and API endpoints
def create_sample_api_endpoints(api_service: APIService, graph_db: GraphDB):
    """Create sample API endpoints for demonstration"""
    
    def get_node_handler(data):
        node_id = data.get('node_id') if isinstance(data, dict) else data
        node = graph_db.get_node(node_id)
        if node:
            return node.to_dict()
        else:
            return {'error': 'Node not found'}
    
    def search_handler(data):
        query = data.get('query', '') if isinstance(data, dict) else str(data)
        # Simple search implementation
        results = []
        for node_id, node in graph_db.nodes.items():
            if query.lower() in str(node.content).lower():
                results.append({
                    'id': node_id,
                    'type': node.type,
                    'content_preview': str(node.content)[:100]
                })
        return {'results': results, 'query': query}
    
    def config_handler(data):
        # Configuration handler would go here
        return {'message': 'Configuration endpoint', 'data': data}
    
    # Add endpoints to the API service
    api_service.add_endpoint('/api/node', get_node_handler, ['GET', 'POST'])
    api_service.add_endpoint('/api/search', search_handler, ['GET', 'POST'])
    api_service.add_endpoint('/api/config', config_handler, ['GET', 'POST'])


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample nodes
    node1 = Node(
        node_type="research_material",
        content="Artificial intelligence is a branch of computer science that aims to create software or machines that exhibit human-like intelligence.",
        metadata={"url": "https://example.com/ai", "title": "AI Introduction", "confidence": 0.85}
    )
    node1_id = graph.add_node(node1)
    
    # Create advanced configuration system
    config_system = AdvancedConfigurationSystem(graph, observer)
    
    # Setup default extensions
    config_system.setup_default_extensions()
    
    # Get the API service and create endpoints
    api_service = config_system.extension_manager.get_api_service()
    create_sample_api_endpoints(api_service, graph)
    
    # Test configuration API
    config_api = config_system.get_config_api()
    config_api.set_value('research', 'new_parameter', 'test_value')
    config_api.save_config()
    
    print(f"Configuration value: {config_api.get_value('research', 'new_parameter')}")
    
    # Test extension API
    extension_api = config_system.extension_manager.extension_api
    print(f"Registered extensions: {len(extension_api.extensions)}")
    print(f"Active extensions: {len(extension_api.active_extensions)}")
    
    # Execute an extension
    try:
        result = extension_api.execute_extension('sample_discovery', 'execute', 'https://example.com')
        print(f"Discovery extension result: {result}")
    except Exception as e:
        print(f"Error executing extension: {e}")
    
    # Get system info
    system_info = config_system.get_system_info()
    print(f"System info: {system_info}")
    
    # Test API endpoint
    try:
        api_result = api_service.handle_request('/api/node', 'POST', {'node_id': node1_id})
        print(f"API result: {api_result}")
    except Exception as e:
        print(f"API error: {e}")
    
    # Save system state
    config_system.save_system_state('system_state.json')
    print("System state saved to system_state.json")
    
    # Install a module extension
    # Note: This would require the ExampleModule to be in a separate file in practice
    # For this example, we'll skip this step to avoid import issues
    print("Configuration and extensions system initialized successfully")