# Phase 3: Sources and References Document

## Step 3.1: Comprehensive Sources Documentation

### UTCP Specification Sources

#### Primary UTCP Specification
- **Repository**: https://github.com/universal-tool-calling-protocol/utcp-specification
- **Version**: 1.0.2
- **Last Updated**: December 2025
- **Content**: Core UTCP specification, protocol definitions, API schemas
- **Key Files**:
  - `docs/index.md` - Main specification overview
  - `docs/api/core/utcp/data/utcp_manual.md` - UtcpManual specification
  - `docs/api/core/utcp/data/tool.md` - Tool definition specification
  - `docs/api/core/utcp/data/call_template.md` - CallTemplate specification
  - `docs/api/core/utcp/utcp_client.md` - UTCP Client specification

#### UTCP Python Implementation
- **Repository**: https://github.com/universal-tool-calling-protocol/python-utcp
- **Version**: 1.0.0+
- **Implementation Language**: Python 3.8+
- **Key Components**:
  - Core UTCP library with data models
  - HTTP protocol plugin
  - CLI protocol plugin
  - WebSocket protocol plugin
  - MCP protocol plugin

#### UTCP Agent Implementation
- **Repository**: https://github.com/universal-tool-calling-protocol/utcp-agent
- **Version**: 0.1.0+
- **Purpose**: Intelligent tool orchestration and workflow management
- **Key Features**:
  - Tool discovery and selection
  - Workflow orchestration
  - Natural language processing
  - Multi-LLM support

#### UTCP Examples and Reference Implementations
- **Repository**: https://github.com/universal-tool-calling-protocol/utcp-examples
- **Content**: Working examples of UTCP-compliant tools
- **Use Cases**:
  - Simple tool implementations
  - Multi-tool workflows
  - Protocol-specific examples
  - Integration patterns

### Package Installation Sources

#### Core UTCP Packages (PyPI)
- **Package**: `utcp`
  - **Version**: 1.0.0+
  - **Description**: Core UTCP library with base data models and interfaces
  - **Dependencies**: pydantic>=2.0, typing-extensions>=4.0
  - **Installation**: `pip install utcp`

- **Package**: `utcp-http`
  - **Version**: 1.0.0+
  - **Description**: HTTP protocol implementation for UTCP
  - **Dependencies**: utcp>=1.0.0, requests>=2.28.0
  - **Installation**: `pip install utcp-http`

- **Package**: `utcp-cli`
  - **Version**: 1.0.0+
  - **Description**: CLI protocol implementation for UTCP
  - **Dependencies**: utcp>=1.0.0
  - **Installation**: `pip install utcp-cli`

- **Package**: `utcp-agent`
  - **Version**: 0.1.0+
  - **Description**: Intelligent agent for UTCP tool orchestration
  - **Dependencies**: utcp>=1.0.0, langchain-core>=0.1.0, langgraph>=0.1.0
  - **Installation**: `pip install utcp-agent`

### Related Specification Documents

#### UTCP Manual Structure
The UtcpManual contains:
- `manual_version`: Version of the manual format
- `utcp_version`: Version of the UTCP specification
- `info`: Information about the tool provider
- `tools`: Array of Tool definitions with:
  - `name`: Unique identifier for the tool
  - `description`: Human-readable description
  - `inputs`: JSON Schema for input parameters
  - `outputs`: JSON Schema for output parameters
  - `tags`: Array of tags for categorization
  - `tool_call_template`: CallTemplate for accessing the tool

#### Tool Definition Schema
Based on UTCP specification v1.0.2:
- Name: Required string identifier
- Description: Required human-readable description
- Inputs: JSON Schema object defining parameters
- Outputs: JSON Schema object defining return structure
- Tags: Array of categorization tags
- ToolCallTemplate: Configuration for tool access

#### Call Template Types
- HTTP: For web-based tools with URL and method
- CLI: For command-line tools with command templates
- WebSocket: For real-time bidirectional communication
- Text: For file-based tool operations
- MCP: For Model Context Protocol integration

### Implementation References

#### Graph Database Specifications
- **NetworkX**: Graph algorithms and operations (https://networkx.org/)
- **Neo4j**: Production graph database (https://neo4j.com/)
- **JSON-LD**: Linked data representation (https://json-ld.org/)

#### Web Framework References
- **FastAPI**: Modern Python web framework (https://fastapi.tiangolo.com/)
- **Pydantic**: Data validation and parsing (https://docs.pydantic.dev/)
- **Starlette**: ASGI toolkit and test client (https://www.starlette.io/)

#### AI and ML Frameworks
- **LangChain**: LLM application development (https://python.langchain.com/)
- **LangGraph**: Stateful graph applications (https://langchain-ai.github.io/langgraph/)
- **OpenAI API**: Language model integration (https://platform.openai.com/docs/)

## Step 3.2: Dependency and Integration Map

### Dependency Hierarchy

#### Core Dependencies (Required by All)
```
Python 3.8+
├── utcp (core library)
│   ├── pydantic>=2.0
│   └── typing-extensions>=4.0
└── utcp-http (for HTTP tools)
    ├── utcp>=1.0.0
    ├── requests>=2.28.0
    └── pydantic>=2.0
```

#### Optional Dependencies (Based on Use Case)
```
AI Integration
├── utcp-agent
│   ├── langchain-core>=0.1.0
│   ├── langgraph>=0.1.0
│   └── openai>=1.0.0 (or other LLM providers)

Web Services
├── fastapi>=0.100.0
├── uvicorn>=0.20.0
└── python-multipart>=0.0.6

Data Processing
├── networkx>=3.0
├── beautifulsoup4>=4.10.0
└── lxml>=4.9.0

Testing
├── pytest>=7.0
├── pytest-asyncio>=0.21.0
└── httpx>=0.24.0

Configuration
└── python-dotenv>=1.0.0
```

### Integration Points

#### UTCP Client Integration
- **Discovery Endpoint**: `/utcp` returns UtcpManual with available tools
- **Tool Calling**: POST requests to tool endpoints with parameters
- **Authentication**: Bearer tokens, API keys, or OAuth2 as specified in CallTemplate
- **Error Handling**: Standardized error responses following UTCP specification

#### Graph Database Integration
- **Node Storage**: All information stored as nodes in shared graph
- **Relationship Mapping**: Connections between nodes represent relationships
- **Provenance Tracking**: All transformations recorded as graph relationships
- **Cross-Tool Communication**: Tools share information through graph

#### Agent Integration
- **Tool Discovery**: Agent queries `/utcp` endpoints to find available tools
- **Workflow Orchestration**: Agent coordinates multi-tool workflows
- **Natural Language Processing**: Agent interprets user queries and selects tools
- **Context Management**: Agent maintains conversation context and state

### Compatibility Matrix

#### UTCP Version Compatibility
| UTCP Core | HTTP Plugin | CLI Plugin | Agent | Compatibility Notes |
|-----------|-------------|------------|-------|-------------------|
| 1.0.0+    | 1.0.0+      | 1.0.0+     | 0.1.0+ | Full compatibility |
| 1.1.0+    | 1.1.0+      | 1.1.0+     | 0.2.0+ | Enhanced features  |
| 1.2.0+    | 1.2.0+      | 1.2.0+     | 0.3.0+ | Future features    |

#### Python Version Support
- **Minimum**: Python 3.8
- **Recommended**: Python 3.9+
- **Tested**: Python 3.8, 3.9, 3.10, 3.11, 3.12
- **Features Used**: Async/await, Type hints, Dataclasses, Context managers

#### Platform Support
- **Linux**: Full support
- **macOS**: Full support
- **Windows**: Full support (tested on Windows 10/11)

### Installation Procedures

#### From PyPI (Recommended)
```bash
# Install core UTCP libraries
pip install utcp
pip install utcp-http
pip install utcp-agent

# Install additional plugins as needed
pip install utcp-cli
pip install utcp-websocket
```

#### From Source (Development)
```bash
# Clone repositories
git clone https://github.com/universal-tool-calling-protocol/python-utcp.git
cd python-utcp

# Install in development mode
pip install -e core/
pip install -e plugins/communication_protocols/http/
pip install -e plugins/agent/
```

#### Virtual Environment Setup
```bash
# Create virtual environment
python -m venv ecosystem_env
source ecosystem_env/bin/activate  # On Windows: ecosystem_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### External API Dependencies

#### Web APIs Used by Research Tool
- **DuckDuckGo Search API**: For web discovery (if available) or web scraping
- **Wikipedia API**: For encyclopedic information
- **ArXiv API**: For academic paper discovery
- **Open Library API**: For book information

#### Authentication Requirements
- **API Keys**: For commercial APIs (OpenAI, etc.)
- **OAuth**: For services requiring user authentication
- **Basic Auth**: For internal services (if applicable)
- **Bearer Tokens**: For UTCP-compliant authentication

## Step 3.3: Verification Procedures

### Source Verification
- Verify all repository URLs are accessible
- Confirm that specification versions match implementation versions
- Check that examples in utcp-examples work with current libraries
- Validate that package names and versions are accurate

### Dependency Verification
- Test installation in clean virtual environment
- Verify that all dependencies resolve correctly
- Check for version conflicts or compatibility issues
- Confirm that optional dependencies are truly optional

### Integration Verification
- Test UTCP discovery endpoint functionality
- Verify tool calling works as expected
- Confirm that agent can discover and call tools
- Validate that graph integration works properly

## Success Criteria for Phase 3:
- [ ] All UTCP specification sources documented with URLs and versions
- [ ] Actual package names and installation procedures verified
- [ ] Dependency hierarchy and compatibility matrix created
- [ ] Integration points clearly mapped
- [ ] External API dependencies documented
- [ ] Verification procedures established
- [ ] Todo status updated to completed for P3S1
- [ ] Todo status updated to completed for P3S2