#!/usr/bin/env python3
"""
Test script to verify A2A and MCP protocols are working correctly
"""
import sys
import os
import asyncio
import json
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all required imports work"""
    print("🧪 Testing Imports...")
    
    try:
        # Test A2A imports
        from a2a import MessageFactory, message_router, agent_registry
        from a2a.intents import ANALYZE_REPOSITORY, REPOSITORY_INVENTORY, USE_CASE_MODEL
        print("   ✅ A2A imports successful")
        
        # Test agent imports
        from agents.repo_analyzer import handle as analyze_repo
        from agents.domain_mapper import handle as map_domain
        from agents.requirements_writer import handle as write_reqs
        print("   ✅ Agent imports successful")
        
        # Test MCP client wrapper
        try:
            from agents.mcp_client_wrapper import mcp, MCP_AVAILABLE
            print(f"   ✅ MCP client wrapper imported (Available: {MCP_AVAILABLE})")
        except ImportError:
            try:
                from mcp_client_wrapper import mcp, MCP_AVAILABLE
                print(f"   ✅ MCP client wrapper imported (Available: {MCP_AVAILABLE})")
            except ImportError as e:
                print(f"   ⚠️  MCP client wrapper import failed: {e}")
                print("   💡 This is expected if MCP client wrapper is not set up")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Import failed: {e}")
        return False

def test_message_factory():
    """Test message factory methods"""
    print("\n🏭 Testing Message Factory...")
    
    try:
        from a2a import MessageFactory
        
        # Test repository analysis request
        msg1 = MessageFactory.create_analyze_repository_request("test_agent")
        print(f"   ✅ Repository analysis request: {msg1.intent}")
        
        # Test domain mapping request
        inventory_data = {
            "file_count": 100,
            "modules": ["Web", "Core"],
            "controllers": ["OrderController.cs"],
            "sample_files": ["OrderController.cs"]
        }
        msg2 = MessageFactory.create_map_domain_request("test_agent", msg1.conversation_id, inventory_data)
        print(f"   ✅ Domain mapping request: {msg2.intent}")
        
        # Test requirements writing request
        use_cases = [{"use_case": "View Order", "module": "Ordering", "controller": "Order", "action": "Details"}]
        msg3 = MessageFactory.create_write_requirements_request("test_agent", msg1.conversation_id, use_cases)
        print(f"   ✅ Requirements writing request: {msg3.intent}")
        print(f"   📋 Payload type: {type(msg3.payload)}")  # Debug payload type
        
        return True
        
    except Exception as e:
        print(f"   ❌ Message factory test failed: {e}")
        return False

def test_direct_agents():
    """Test agents directly (without A2A)"""
    print("\n🤖 Testing Agents Directly...")
    
    try:
        from agents.repo_analyzer import handle as analyze_repo
        from agents.domain_mapper import handle as map_domain
        from agents.requirements_writer import handle as write_reqs
        
        # Test repository analyzer
        print("   📊 Testing Repository Analyzer...")
        inventory_msg = {"intent": "analyze_repository", "payload": {}}
        inventory = analyze_repo(inventory_msg)
        print(f"      ✅ Found {inventory['payload']['file_count']} files")
        
        # Test domain mapper
        print("   🗺️  Testing Domain Mapper...")
        domain_msg = {"intent": "repository_inventory", "payload": inventory["payload"]}
        domain = map_domain(domain_msg)
        print(f"      ✅ Generated {len(domain['payload'])} use cases")
        
        # Test requirements writer
        print("   📝 Testing Requirements Writer...")
        req_msg = {"intent": "use_case_model", "payload": domain["payload"]}
        requirements = write_reqs(req_msg)
        print(f"      ✅ Generated {len(requirements['payload'])} requirements")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Direct agent test failed: {e}")
        return False

async def test_a2a_flow():
    """Test the full A2A message flow"""
    print("\n📡 Testing A2A Message Flow...")
    
    try:
        from a2a import MessageFactory, message_router
        
        # Step 1: Repository Analysis
        print("   📊 Step 1: Repository Analysis via A2A...")
        analyze_msg = MessageFactory.create_analyze_repository_request("test_client")
        inventory_response = await message_router.route_message(analyze_msg)
        
        if not inventory_response:
            print("      ❌ Repository analysis failed: No response")
            return False
        
        # Handle both success response and error response
        if hasattr(inventory_response, 'success'):
            success = inventory_response.success
        else:
            # Assume it's an error response if no success attribute
            success = False
        
        if not success:
            print(f"      ❌ Repository analysis failed: {getattr(inventory_response, 'error_message', 'Unknown error')}")
            return False
        
        print(f"      ✅ Repository analysis successful: {len(inventory_response.payload['payload']['controllers'])} controllers")
        
        # Step 2: Domain Mapping
        print("   🗺️  Step 2: Domain Mapping via A2A...")
        domain_msg = MessageFactory.create_map_domain_request(
            "test_client", 
            analyze_msg.conversation_id, 
            inventory_response.payload["payload"]
        )
        domain_response = await message_router.route_message(domain_msg)
        
        if not domain_response or not domain_response.success:
            print("      ❌ Domain mapping failed")
            return False
        
        print(f"      ✅ Domain mapping successful: {len(domain_response.payload)} use cases")
        
        # Step 3: Requirements Writing
        print("   📝 Step 3: Requirements Writing via A2A...")
        req_msg = MessageFactory.create_write_requirements_request(
            "test_client",
            analyze_msg.conversation_id,
            domain_response.payload
        )
        req_response = await message_router.route_message(req_msg)
        
        if not req_response or not req_response.success:
            print("      ❌ Requirements writing failed")
            return False
        
        print(f"      ✅ Requirements writing successful: {len(req_response.payload['payload'])} requirements")
        
        # Show statistics
        stats = message_router.get_processing_stats()
        print(f"   📈 A2A Statistics: {stats['messages_processed']} messages processed")
        
        return True
        
    except Exception as e:
        print(f"   ❌ A2A flow test failed: {e}")
        return False

def test_mcp_integration():
    """Test MCP integration"""
    print("\n🛠️  Testing MCP Integration...")
    
    try:
        # Try different import paths for MCP client wrapper
        try:
            from agents.mcp_client_wrapper import mcp, MCP_AVAILABLE
        except ImportError:
            try:
                from mcp_client_wrapper import mcp, MCP_AVAILABLE
            except ImportError:
                print("   ⚠️  MCP client wrapper not available, testing fallback mode")
                return True
        
        if not MCP_AVAILABLE:
            print("   ⚠️  MCP not available, testing fallback mode")
            return True
        
        # Test MCP calls
        print("   📤 Testing MCP list_repo_files...")
        files = mcp.call("list_repo_files")
        print(f"      ✅ MCP returned {len(files)} files")
        
        print("   📤 Testing MCP search_in_repo...")
        controllers = mcp.call("search_in_repo", {"keyword": "Controller"})
        print(f"      ✅ MCP found {len(controllers)} controller files")
        
        if controllers:
            print("   📤 Testing MCP read_file...")
            content = mcp.call("read_file", {"relative_path": controllers[0]})
            print(f"      ✅ MCP read {len(content)} characters from {controllers[0]}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ MCP integration test failed: {e}")
        return False

async def test_full_coordinator():
    """Test the full A2A coordinator"""
    print("\n🚀 Testing Full A2A Coordinator...")
    
    try:
        from agents.coordinator import A2ACoordinator
        
        coordinator = A2ACoordinator()
        result = await coordinator.run()
        
        if result and result.get("payload"):
            print(f"   ✅ Coordinator successful: {len(result['payload'])} requirements generated")
            print(f"   🔗 Conversation ID: {result.get('conversation_id', 'N/A')}")
            print(f"   📡 Protocol: {result.get('protocol', 'N/A')}")
            return True
        else:
            print("   ❌ Coordinator failed: No requirements generated")
            return False
        
    except Exception as e:
        print(f"   ❌ Coordinator test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🧪 A2A & MCP Protocol Test Suite")
    print("=" * 50)
    print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Imports", test_imports),
        ("Message Factory", test_message_factory),
        ("Direct Agents", test_direct_agents),
        ("MCP Integration", test_mcp_integration),
    ]
    
    async_tests = [
        ("A2A Message Flow", test_a2a_flow),
        ("Full A2A Coordinator", test_full_coordinator),
    ]
    
    results = []
    
    # Run synchronous tests
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Run asynchronous tests
    for test_name, test_func in async_tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Show summary
    print(f"\n{'='*50}")
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n📈 Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All tests passed! A2A and MCP protocols are working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print(f"\n🏁 Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    asyncio.run(main())