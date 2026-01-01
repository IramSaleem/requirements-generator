# Multi-Agent Requirements Generator

An intelligent system that automatically generates functional requirements from source code analysis using a multi-agent architecture.

## Overview

This tool analyzes a software repository (specifically eShopOnWeb) and automatically generates structured business requirements by:

1. **Repository Analysis** - Scans the codebase to identify controllers, modules, and structure
2. **Domain Mapping** - Extracts business use cases from controller actions
3. **Requirements Writing** - Generates formal requirements with acceptance criteria

## Architecture

The system uses a multi-agent architecture with specialized agents and a comprehensive Agent-to-Agent (A2A) communication framework:

### Core Agents
- **Repository Analyzer** (`repo_analyzer.py`) - Analyzes codebase structure
- **Domain Mapper** (`domain_mapper.py`) - Maps code to business domains  
- **Requirements Writer** (`requirements_writer.py`) - Generates formal requirements
- **Coordinator** (`coordinator.py`) - Orchestrates the entire process

### A2A Communication Framework
- **Message Envelopes** (`a2a/envelope.py`) - Standardized message formats
- **Intent Definitions** (`a2a/intents.py`) - Supported communication intents
- **Message Schemas** (`a2a/schemas.py`) - Data structure definitions
- **Message Router** (`a2a/message_router.py`) - Routes messages between agents
- **Agent Registry** (`a2a/agent_registry.py`) - Manages agent capabilities
- **Message Factory** (`a2a/message_factory.py`) - Creates standardized messages

## Features

✅ **Automated Code Analysis** - Scans C# controllers and extracts actions  
✅ **Business Domain Mapping** - Maps technical code to business modules  
✅ **Structured Requirements** - Generates requirements with priorities and acceptance criteria  
✅ **Multiple Output Formats** - JSON and Markdown outputs  
✅ **MCP Integration** - Uses Model Context Protocol for extensibility  
✅ **Comprehensive Logging** - Detailed process feedback  

## Quick Start

### Prerequisites

- Python 3.8+
- eShopOnWeb repository in the `eshoponweb/` directory

### Installation

```bash
# Install dependencies
pip install mcp

# Clone or ensure eShopOnWeb is available
# The system expects the repository at: requirements-generator/eshoponweb/
```

### Usage

#### Run the Full Pipeline

```bash
cd requirements-generator
python3 agents/coordinator.py
```

#### Run Tests

```bash
python3 test/test_coordinator.py
```

#### Test A2A Communication

```bash
# Test the A2A framework
python3 a2a/example_usage.py

# Test message routing
python3 -c "
from a2a import MessageFactory, message_router
import asyncio

async def test():
    msg = MessageFactory.create_analyze_repository_request('test_client')
    response = await message_router.route_message(msg)
    print(f'Response: {response.intent if response else \"No response\"}')

asyncio.run(test())
"
```

## Output

The system generates:

1. **Console Output** - Real-time progress and summary
2. **generated_requirements.md** - Complete requirements document
3. **JSON Output** - Structured data for integration

### Sample Output

```markdown
## Ordering Module Requirements

**ORDERING-001: View Order Details**
- **Type**: Functional - Read
- **Priority**: High
- **Description**: The system shall allow users to view order details including all relevant information.
- **Acceptance Criteria**:
  - User can access detailed information
  - All relevant data fields are displayed
  - Navigation back to list view is available
  - Error handling for non-existent items
- **Source**: OrderController.Detail()
```

## Configuration

### Repository Path

Update the repository path in `repo_tools/shared_repo_tools.py`:

```python
REPO_ROOT = Path("your-repo-path").resolve()
```

### Supported File Types

The system analyzes these file types by default:
- `.cs` (C# files)
- `.ts` (TypeScript)
- `.js` (JavaScript)
- `.json` (Configuration)

## Project Structure

```
requirements-generator/
├── agents/                     # Core agents
│   ├── coordinator.py         # Main orchestrator
│   ├── repo_analyzer.py       # Repository analysis
│   ├── domain_mapper.py       # Business domain mapping
│   ├── requirements_writer.py # Requirements generation
│   └── mcp_client_wrapper.py  # MCP integration
├── a2a/                       # Agent-to-Agent communication
│   ├── envelope.py           # Message envelopes
│   ├── schemas.py            # Data schemas
│   ├── intents.py            # Intent definitions
│   ├── message_factory.py    # Message creation utilities
│   ├── message_router.py     # Message routing
│   ├── agent_registry.py     # Agent management
│   └── example_usage.py      # Usage examples
├── repo_tools/                # Repository utilities
│   └── shared_repo_tools.py  # File system operations
├── mcp/                       # MCP server
│   └── repo_reader_server.py # FastMCP server
├── test/                      # Test files
│   └── test_coordinator.py   # Integration tests
├── output_formatter.py       # Output formatting
└── eshoponweb/              # Target repository (not included)
```

## Extending the System

### Adding New Controller Patterns

Update `domain_mapper.py` to recognize new action patterns:

```python
def action_to_use_case(action: str, entity: str) -> str | None:
    # Add your custom mappings here
    if action.lower() in ["your_action"]:
        return f"Your Use Case for {entity}"
```

### Adding New Requirement Types

Extend `requirements_writer.py` to generate different requirement formats:

```python
def determine_requirement_type(use_case: str) -> str:
    # Add new requirement classifications
    if "your_pattern" in use_case.lower():
        return "Your Custom Type"
```

### Adding New Output Formats

Create new formatters in `output_formatter.py`:

```python
def generate_custom_format(requirements_data):
    # Implement your custom output format
    pass
```

## MCP Integration

The system includes MCP (Model Context Protocol) integration for extensibility:

- **Server**: `mcp/repo_reader_server.py` - FastMCP server for repository operations
- **Client**: `agents/mcp_client_wrapper.py` - Client wrapper with fallback

### Running MCP Server

```bash
python3 mcp/repo_reader_server.py
```

## Troubleshooting

### Common Issues

1. **Repository not found**
   - Ensure eShopOnWeb is in the correct path
   - Check `REPO_ROOT` configuration

2. **No requirements generated**
   - Verify controllers exist in the repository
   - Check file permissions
   - Review console output for errors

3. **Import errors**
   - Ensure you're running from the correct directory
   - Check Python path configuration

### Debug Mode

Enable detailed logging by modifying the coordinator:

```python
# Add debug prints in coordinator.py
print(f"Debug: {variable_name}")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is open source. See LICENSE file for details.

## Acknowledgments

- Built for eShopOnWeb repository analysis
- Uses FastMCP for extensible architecture
- Inspired by automated requirements engineering research