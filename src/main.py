"""
Main application entry point for the Research and Knowledge Distillation System
"""

import os
import sys
from pathlib import Path

# Add the src directory to the path so imports work correctly
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from core.modules import ModuleManager
from config.config_manager import get_config
from api.api import run_api_server
from cli.cli import main as cli_main


def main():
    """Main entry point for the application"""
    print("Research and Knowledge Distillation System")
    print("=========================================")
    
    # Initialize configuration
    config = get_config()
    
    # Check if running in API mode or CLI mode
    if len(sys.argv) > 1:
        # CLI mode
        cli_main()
    else:
        # Default to API mode if no arguments provided
        print("Starting in API mode...")
        api_config = config.get_api_config()
        if api_config['api_enabled']:
            run_api_server(
                host=api_config['api_host'],
                port=api_config['api_port']
            )
        else:
            print("API is disabled in configuration. Starting CLI interface...")
            cli_main()


if __name__ == "__main__":
    main()