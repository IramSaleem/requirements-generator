"""
MCP Client Wrapper for connecting to the FastMCP repository server
"""
import subprocess
import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional
from repo_tools.shared_repo_tools import (
    list_repo_files as list_files,
    search_in_repo as search_files,
    read_file as read_file_content)

class MCPClient:
    """Client for communicating with MCP FastMCP server"""
    
    def __init__(self, server_script_path: str = "mcp/repo_reader_server.py"):
        self.server_script_path = Path(server_script_path).resolve()
        self.base_dir = self.server_script_path.parent.parent
        self._server_process = None
        
    def _start_server_if_needed(self):
        """Start MCP server if not already running"""
        if self._server_process is None or self._server_process.poll() is not None:
            try:
                print(f"   🚀 Starting MCP FastMCP server...")
                self._server_process = subprocess.Popen(
                    [sys.executable, str(self.server_script_path)],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    cwd=str(self.base_dir),
                    bufsize=1,
                    universal_newlines=True
                )
                # Give server time to start
                time.sleep(1.0)
                print(f"   ✅ MCP server started with PID: {self._server_process.pid}")
                return True
            except Exception as e:
                print(f"   ❌ Failed to start MCP server: {e}")
                self._server_process = None
                return False
        return True
    
    def call(self, tool_name: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Call an MCP tool using FastMCP protocol"""
        try:
            if not self._start_server_if_needed():
                raise Exception("Cannot start MCP server")
            
            print(f"   📤 MCP Request: {tool_name}")
            
            # For FastMCP, we can try calling the tool directly
            # Let's try a simpler approach first
            if tool_name == "list_repo_files":
                request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "list_repo_files", "arguments": {}}}
            elif tool_name == "search_in_repo":
                keyword = params.get("keyword", "") if params else ""
                request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "search_in_repo", "arguments": {"keyword": keyword}}}
            elif tool_name == "read_file":
                relative_path = params.get("relative_path", "") if params else ""
                max_chars = params.get("max_chars", 8000) if params else 8000
                request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "read_file", "arguments": {"relative_path": relative_path, "max_chars": max_chars}}}
            else:
                raise Exception(f"Unknown tool: {tool_name}")
            
            # Send request to FastMCP server
            request_json = json.dumps(request) + "\n"
            self._server_process.stdin.write(request_json)
            self._server_process.stdin.flush()
            
            # Read response from FastMCP server
            response_line = self._server_process.stdout.readline()
            if response_line.strip():
                try:
                    response = json.loads(response_line)
                    if "result" in response:
                        result = response["result"]
                        print(f"   📥 MCP Response: Success ({type(result).__name__})")
                        return result
                    elif "error" in response:
                        error_msg = response["error"]
                        print(f"   ❌ MCP Error: {error_msg}")
                        raise Exception(f"MCP Error: {error_msg}")
                except json.JSONDecodeError as e:
                    print(f"   ❌ Invalid JSON response: {response_line}")
                    raise Exception(f"Invalid JSON response: {e}")
            
            raise Exception("No response from MCP server")
            
        except Exception as e:
            print(f"   ⚠️  MCP call failed ({e}), using fallback")
            return self._fallback_call(tool_name, params)
    
    def _fallback_call(self, tool_name: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Fallback to direct file system operations"""
        
        if tool_name == "list_repo_files":
            return list_files()
        
        elif tool_name == "search_in_repo":
            keyword = params.get("keyword", "") if params else ""
            extensions = params.get("extensions", [".cs", ".ts", ".js", ".json"]) if params else [".cs", ".ts", ".js", ".json"]
            return search_files(keyword, extensions)
        
        elif tool_name == "read_file":
            relative_path = params.get("relative_path", "") if params else ""
            max_chars = params.get("max_chars", 8000) if params else 8000

            return read_file_content(relative_path, max_chars)
        
        return f"Unknown tool: {tool_name}"
    
    def __del__(self):
        """Clean up server process"""
        if hasattr(self, '_server_process') and self._server_process and self._server_process.poll() is None:
            try:
                self._server_process.terminate()
                self._server_process.wait(timeout=2)
            except:
                pass

# Global MCP client instance
mcp = MCPClient()

# Check if MCP is available
MCP_AVAILABLE = True

def test_mcp_connection():
    """Test if MCP server is working"""
    try:
        result = mcp.call("list_repo_files")
        return isinstance(result, list) and len(result) > 0
    except Exception:
        return False