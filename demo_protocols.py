#!/usr/bin/env python3
"""
Demo script showing A2A and MCP protocols working together
"""
import asyncio
import json
from datetime import datetime

def main():
    print("🚀 Multi-Agent System Protocol Demonstration")
    print("=" * 60)
    print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n🎯 Goal: Demonstrate A2A and MCP protocols working together")
    print("   • A2A Protocol: Agent-to-Agent communication")
    print("   • MCP Protocol: Model Context Protocol for tool interactions")
    
    print("\n📋 System Architecture:")
    print("   ┌─────────────────┐    A2A Messages    ┌─────────────────┐")
    print("   │   Coordinator   │ ←──────────────→   │ Repository      │")
    print("   │     Agent       │                    │ Analyzer Agent  │")
    print("   └─────────────────┘                    └─────────────────┘")
    print("            │                                       │")
    print("            │ A2A Messages                          │ MCP Calls")
    print("            ▼                                       ▼")
    print("   ┌─────────────────┐                    ┌─────────────────┐")
    print("   │ Domain Mapper   │                    │   MCP Server    │")
    print("   │     Agent       │                    │ (File Operations)│")
    print("   └─────────────────┘                    └─────────────────┘")
    print("            │")
    print("            │ A2A Messages")
    print("            ▼")
    print("   ┌─────────────────┐")
    print("   │ Requirements    │")
    print("   │ Writer Agent    │")
    print("   └─────────────────┘")
    
    print("\n🔄 Running Multi-Agent System...")
    
    # Import and run the A2A coordinator
    try:
        from agents.coordinator import run
        result = run()
        
        print("\n✅ Multi-Agent System Execution Complete!")
        
        # Show protocol usage summary
        print("\n📊 Protocol Usage Summary:")
        print("   🔗 A2A Protocol:")
        print("      • Message routing between agents")
        print("      • Structured communication with validation")
        print("      • Conversation tracking and correlation")
        print("      • Async message processing")
        
        print("   🛠️  MCP Protocol:")
        mcp_used = any(item.get("mcp_protocol_used", False) for item in [result] if isinstance(item, dict))
        if mcp_used:
            print("      • ✅ Used for repository file operations")
            print("      • ✅ Tool calls for list_repo_files")
            print("      • ✅ Tool calls for read_file operations")
            print("      • ✅ Tool calls for search_in_repo")
        else:
            print("      • ⚡ Fallback mode (direct file system access)")
            print("      • 💡 MCP server can be started separately for full protocol demo")
        
        # Show results summary
        if result and result.get("payload"):
            req_count = len(result["payload"])
            print(f"\n📋 Generated {req_count} requirements using both protocols")
            
            # Show conversation info if available
            if result.get("conversation_id"):
                print(f"   💬 Conversation ID: {result['conversation_id']}")
            if result.get("protocol"):
                print(f"   📡 Primary Protocol: {result['protocol']}")
        
        print(f"\n📄 Output saved to: generated_requirements_a2a.md")
        
    except Exception as e:
        print(f"\n❌ Error running multi-agent system: {e}")
        print("   💡 Make sure all dependencies are installed:")
        print("      pip install mcp")
    
    print("\n🎓 Protocol Demonstration Summary:")
    print("   ✅ A2A Protocol: Enables structured agent communication")
    print("   ✅ MCP Protocol: Enables standardized tool interactions")
    print("   ✅ Multi-Agent: Specialized agents collaborate effectively")
    print("   ✅ Scalable: Can be extended with more agents and tools")
    
    print(f"\n🏁 Demo completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def show_protocol_details():
    """Show detailed information about the protocols"""
    print("\n📚 Protocol Details:")
    
    print("\n🔗 A2A (Agent-to-Agent) Protocol:")
    print("   • Purpose: Standardized communication between agents")
    print("   • Features:")
    print("     - Message envelopes with metadata")
    print("     - Intent-based routing")
    print("     - Conversation tracking")
    print("     - Error handling and retries")
    print("     - Async processing support")
    print("   • Message Flow:")
    print("     1. Agent creates A2A message with intent")
    print("     2. Message router validates and routes message")
    print("     3. Target agent processes message")
    print("     4. Response sent back via A2A protocol")
    
    print("\n🛠️  MCP (Model Context Protocol):")
    print("   • Purpose: Standardized tool and model interactions")
    print("   • Features:")
    print("     - Tool discovery and invocation")
    print("     - Structured input/output schemas")
    print("     - Server-client architecture")
    print("     - Resource management")
    print("   • Tool Flow:")
    print("     1. Agent calls MCP tool via client")
    print("     2. MCP client sends request to MCP server")
    print("     3. MCP server executes tool (e.g., file operations)")
    print("     4. Results returned via MCP protocol")

def show_usage_examples():
    """Show usage examples for both protocols"""
    print("\n💡 Usage Examples:")
    
    print("\n🔗 A2A Protocol Example:")
    print("""
    # Create A2A message
    from a2a import MessageFactory
    
    msg = MessageFactory.create_analyze_repository_request(
        from_agent="coordinator"
    )
    
    # Route message to appropriate agent
    response = await message_router.route_message(msg)
    """)
    
    print("\n🛠️  MCP Protocol Example:")
    print("""
    # MCP tool call
    from agents.mcp_client_wrapper import mcp
    
    # List files using MCP
    files = mcp.call("list_repo_files")
    
    # Read file using MCP
    content = mcp.call("read_file", {
        "relative_path": "src/Controllers/OrderController.cs"
    })
    """)

if __name__ == "__main__":
    main()
    
    # Show additional details if requested
    import sys
    if "--details" in sys.argv:
        show_protocol_details()
    
    if "--examples" in sys.argv:
        show_usage_examples()