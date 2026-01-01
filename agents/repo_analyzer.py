"""
Repository Analyzer Agent - Uses MCP Protocol for repository operations
"""
import asyncio
from repo_tools.shared_repo_tools import (
    list_repo_files,
    search_in_repo,
    read_file
)
from pathlib import Path

# MCP Protocol integration
try:
    from .mcp_client_wrapper import mcp, MCP_AVAILABLE
    print(f"   📡 MCP client imported successfully")
except ImportError:
    try:
        from mcp_client_wrapper import mcp, MCP_AVAILABLE
        print(f"   📡 MCP client imported successfully")
    except ImportError:
        MCP_AVAILABLE = False
        print(f"   ⚠️  MCP client not available")

def handle(message: dict) -> dict:
    """
    Handle repository analysis using MCP protocol when available
    """
    assert message["intent"] == "analyze_repository"
    
    print("🔧 Repository Analyzer Agent")
    print(f"📡 MCP Protocol Available: {MCP_AVAILABLE}")
    
    if MCP_AVAILABLE:
        print("   🚀 Using MCP Protocol for repository operations")
        return handle_with_mcp(message)
    else:
        print("   ⚡ Using direct file system access (MCP fallback)")
        return handle_direct(message)

def handle_with_mcp(message: dict) -> dict:
    """Handle using MCP protocol"""
    
    # MCP Tool Call 1: List repository files
    print("   📤 MCP Call: list_repo_files")
    files = mcp.call("list_repo_files")
    print(f"   📥 MCP Response: {len(files)} files found")
    
    # Find all controllers
    controllers = []
    for file in files:
        if file.endswith("Controller.cs") and not any(exclude in file for exclude in ["bin/", "obj/", "Test"]):
            controllers.append(file)
    
    print(f"   🎯 Found {len(controllers)} controllers via MCP")
    
    # MCP Tool Call 2: Search for additional patterns (optional)
    if len(controllers) > 0:
        print("   📤 MCP Call: search_in_repo for 'Controller'")
        search_results = mcp.call("search_in_repo", {"keyword": "Controller"})
        print(f"   📥 MCP Response: {len(search_results)} files contain 'Controller'")
    
    # Extract modules from the project structure
    modules = set()
    for file in files:
        if "src/" in file and "/" in file:
            parts = file.split("/")
            if len(parts) > 1:
                module = parts[1]  # Get the module name after src/
                if module not in ["bin", "obj", "Properties", "wwwroot"]:
                    modules.add(module)
    
        # Also check for top-level project modules
        if file.count("/") == 0 and file.endswith(".csproj"):
            project_name = file.replace(".csproj", "")
            modules.add(project_name)
    
    # Get file statistics
    file_types = {}
    for file in files:
        ext = Path(file).suffix.lower()
        file_types[ext] = file_types.get(ext, 0) + 1
    
    result = {
        "intent": "repository_inventory",
        "payload": {
            "file_count": len(files),
            "modules": sorted(list(modules))[:10],  # Limit to top 10 modules
            "controllers": sorted(controllers),
            "sample_files": controllers[:5],  # Sample first 5 controllers
            "file_types": dict(sorted(file_types.items(), key=lambda x: x[1], reverse=True)[:10]),
            "mcp_protocol_used": True
        }
    }
    
    print(f"   ✅ MCP Analysis complete: {len(controllers)} controllers, {len(modules)} modules")
    return result

def handle_direct(message: dict) -> dict:
    """Handle using direct file system access (fallback)"""
    
    files = list_repo_files()
    
    # Find all controllers
    controllers = []
    for file in files:
        if file.endswith("Controller.cs") and not any(exclude in file for exclude in ["bin/", "obj/", "Test"]):
            controllers.append(file)
    
    # Extract modules from the project structure
    modules = set()
    for file in files:
        if "src/" in file and "/" in file:
            parts = file.split("/")
            if len(parts) > 1:
                module = parts[1]  # Get the module name after src/
                if module not in ["bin", "obj", "Properties", "wwwroot"]:
                    modules.add(module)
    
        # Also check for top-level project modules
        if file.count("/") == 0 and file.endswith(".csproj"):
            project_name = file.replace(".csproj", "")
            modules.add(project_name)
    
    # Get file statistics
    file_types = {}
    for file in files:
        ext = Path(file).suffix.lower()
        file_types[ext] = file_types.get(ext, 0) + 1
    
    return {
        "intent": "repository_inventory",
        "payload": {
            "file_count": len(files),
            "modules": sorted(list(modules))[:10],  # Limit to top 10 modules
            "controllers": sorted(controllers),
            "sample_files": controllers[:5],  # Sample first 5 controllers
            "file_types": dict(sorted(file_types.items(), key=lambda x: x[1], reverse=True)[:10]),
            "mcp_protocol_used": False
        }
    }
