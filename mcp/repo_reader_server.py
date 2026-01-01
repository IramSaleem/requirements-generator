import sys
import os
from pathlib import Path

# Add parent directory to path so we can import repo_tools
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

from mcp.server.fastmcp import FastMCP
from repo_tools.shared_repo_tools import (
    list_repo_files as list_files,
    search_in_repo as search_files,
    read_file as read_file_content
)

mcp = FastMCP("repo-reader")

print("🚀 MCP Repository Reader Server Starting...")

@mcp.tool()
def list_repo_files() -> list[str]:
    """List all files in the repository"""
    print("📤 MCP Tool Call: list_repo_files")
    result = list_files()
    print(f"📥 MCP Response: {len(result)} files")
    return result

@mcp.tool()
def search_in_repo(keyword: str, extensions: list[str] = [".cs", ".ts", ".js", ".json"]) -> list[str]:
    """Search for keyword in repository files"""
    print(f"📤 MCP Tool Call: search_in_repo(keyword='{keyword}')")
    result = search_files(keyword, extensions)
    print(f"📥 MCP Response: {len(result)} matches")
    return result

@mcp.tool()
def read_file(relative_path: str, max_chars: int = 8000) -> str:
    """Read a file from the repository"""
    print(f"📤 MCP Tool Call: read_file(path='{relative_path}')")
    result = read_file_content(relative_path, max_chars)
    print(f"📥 MCP Response: {len(result)} characters")
    return result

if __name__ == "__main__":
    print("✅ MCP Server ready - listening for tool calls...")
    mcp.run()
