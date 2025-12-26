# Phase 1: Source and Reference Acquisition

## Step 1.1: Create UPSTREAM Clones of All Relevant Repositories

### Required UTCP Repositories to Clone:
- UTCP specification: https://github.com/universal-tool-calling-protocol/utcp-specification
- UTCP Python implementation: https://github.com/universal-tool-calling-protocol/python-utcp
- UTCP agent: https://github.com/universal-tool-calling-protocol/utcp-agent
- UTCP examples: https://github.com/universal-tool-calling-protocol/utcp-examples

### Repository Clone Commands:
```bash
# Create UPSTREAM directory if it doesn't exist
mkdir -p UPSTREAM

# Clone UTCP specification
cd UPSTREAM
git clone https://github.com/universal-tool-calling-protocol/utcp-specification.git utcp-specification

# Clone UTCP Python implementation
git clone https://github.com/universal-tool-calling-protocol/python-utcp.git python-utcp

# Clone UTCP agent
git clone https://github.com/universal-tool-calling-protocol/utcp-agent.git utcp-agent

# Clone UTCP examples
git clone https://github.com/universal-tool-calling-protocol/utcp-examples.git utcp-examples

# Return to main directory
cd ..
```

### Repository Verification:
After cloning, verify that each repository contains the expected files:
- utcp-specification should contain specification documents and version information
- python-utcp should contain Python implementation files with setup.py/pyproject.toml
- utcp-agent should contain agent implementation
- utcp-examples should contain working examples

### UPSTREAM Directory Structure:
```
UPSTREAM/
├── utcp-specification/     # UTCP specification documents
├── python-utcp/            # Python implementation of UTCP
├── utcp-agent/             # UTCP agent implementation
└── utcp-examples/          # Working examples and demonstrations
```

## Step 1.2: Document Actual UTCP Package Names and Installation

### Actual UTCP Package Information:
Based on the python-utcp repository structure, the actual packages are:
- `utcp` - Core UTCP library
- `utcp-http` - HTTP protocol plugin
- `utcp-cli` - CLI protocol plugin
- `utcp-websocket` - WebSocket protocol plugin
- `utcp-text` - Text protocol plugin
- `utcp-mcp` - Model Context Protocol plugin
- `utcp-agent` - UTCP agent for orchestration

### Installation Commands:
```bash
# Install core UTCP library
pip install utcp

# Install specific protocol plugins as needed
pip install utcp-http
pip install utcp-cli
pip install utcp-agent

# For development, install from source:
cd UPSTREAM/python-utcp/core
pip install -e .

cd UPSTREAM/python-utcp/plugins/communication_protocols/http
pip install -e .
```

### Version Compatibility:
- UTCP Core: Version 1.0.0+
- UTCP HTTP Plugin: Compatible with core v1.0.0+
- UTCP Agent: Compatible with ecosystem tools
- Python: 3.8+

### Dependencies Verification:
- Verify that each package has proper setup.py or pyproject.toml
- Check that dependencies are properly specified
- Test installation in a clean virtual environment
- Document any dependency conflicts or special requirements

## Success Criteria for Phase 1:
- [ ] All four UTCP repositories successfully cloned to UPSTREAM/
- [ ] Repository structure matches expected format
- [ ] Actual package names documented accurately
- [ ] Installation procedures verified to work
- [ ] Dependencies and compatibility matrix documented
- [ ] Todo status updated to completed for P1S1
- [ ] Todo status updated to completed for P1S2