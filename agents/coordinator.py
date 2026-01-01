import sys
import os
import json
import asyncio

# Add the parent directory to Python path when running directly
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    sys.path.insert(0, parent_dir)

# A2A Protocol imports
from a2a import MessageFactory, message_router, agent_registry
from a2a.intents import *
from output_formatter import save_requirements_to_file, generate_summary_report

class A2ACoordinator:
    """Coordinator using A2A protocol for agent communication"""
    
    def __init__(self):
        self.conversation_id = None
        
    async def run(self):
        """
        Orchestrate multi-agent requirements generation using A2A protocol
        
        Flow: A2A Messages -> Repository Analysis -> Domain Mapping -> Requirements Writing
        """
        print("🚀 Starting A2A Multi-Agent Requirements Generation...")
        print("📡 Using Agent-to-Agent (A2A) Protocol")
        
        # Step 1: Repository Analysis via A2A
        print("\n📊 Step 1: Repository Analysis (A2A Message)")
        analyze_msg = MessageFactory.create_analyze_repository_request(
            from_agent="a2a_coordinator"
        )
        self.conversation_id = analyze_msg.conversation_id
        
        print(f"   📤 Sending A2A message: {analyze_msg.intent}")
        print(f"   🆔 Message ID: {analyze_msg.message_id}")
        print(f"   💬 Conversation: {self.conversation_id}")
        
        inventory_response = await message_router.route_message(analyze_msg)
        
        if not inventory_response or not inventory_response.success:
            print("   ❌ Repository analysis failed")
            return {"intent": "processing_error", "payload": []}
        
        print(f"   ✅ A2A Response received: {inventory_response.intent}")
        inventory_data = inventory_response.payload
        
        print(f"   📊 Found {inventory_data['payload']['file_count']} files")
        print(f"   🎯 Found {len(inventory_data['payload']['controllers'])} controllers")
        print(f"   📁 Identified {len(inventory_data['payload']['modules'])} modules")
        
        # Step 2: Domain Mapping via A2A
        print("\n🗺️  Step 2: Domain Mapping (A2A Message)")
        domain_msg = MessageFactory.create_map_domain_request(
            from_agent="a2a_coordinator",
            conversation_id=self.conversation_id,
            inventory=inventory_data["payload"]
        )
        
        print(f"   📤 Sending A2A message: {domain_msg.intent}")
        print(f"   🆔 Message ID: {domain_msg.message_id}")
        
        domain_response = await message_router.route_message(domain_msg)
        
        if not domain_response or not domain_response.success:
            print("   ❌ Domain mapping failed")
            return {"intent": "processing_error", "payload": []}
        
        print(f"   ✅ A2A Response received: {domain_response.intent}")
        use_cases_data = domain_response.payload
        
        use_cases_count = len(use_cases_data)
        print(f"   🎯 Generated {use_cases_count} use cases")
        
        if use_cases_count == 0:
            print("   ⚠️  No use cases generated")
            return {"intent": "use_case_model", "payload": []}
        
        # Step 3: Requirements Writing via A2A
        print("\n📝 Step 3: Requirements Writing (A2A Message)")
        req_msg = MessageFactory.create_write_requirements_request(
            from_agent="a2a_coordinator",
            conversation_id=self.conversation_id,
            use_cases=use_cases_data  # Pass the use_cases_data directly
        )
        
        print(f"   📤 Sending A2A message: {req_msg.intent}")
        print(f"   🆔 Message ID: {req_msg.message_id}")
        
        req_response = await message_router.route_message(req_msg)
        
        if not req_response or not req_response.success:
            print("   ❌ Requirements writing failed")
            return {"intent": "processing_error", "payload": []}
        
        print(f"   ✅ A2A Response received: {req_response.intent}")
        requirements_data = req_response.payload
        
        requirements_count = len(requirements_data.get("payload", []))
        print(f"   📋 Generated {requirements_count} requirements")
        
        print("\n✅ A2A Multi-Agent Process Complete!")
        
        # Show A2A statistics
        print(f"\n📈 A2A Protocol Statistics:")
        stats = message_router.get_processing_stats()
        print(f"   Messages processed: {stats['messages_processed']}")
        print(f"   Average processing time: {stats['average_processing_time']:.2f}ms")
        
        return {
            "intent": "draft_requirements",
            "payload": requirements_data.get("payload", []),
            "conversation_id": self.conversation_id,
            "protocol": "A2A"
        }

# Backward compatibility function
def run():
    """Run A2A coordinator (async wrapper for compatibility)"""
    coordinator = A2ACoordinator()
    return asyncio.run(coordinator.run())

if __name__ == "__main__":
    print("🔄 Multi-Agent System with A2A Protocol")
    print("=" * 50)
    
    result = run()
    
    # Save to file
    if result["payload"]:
        save_requirements_to_file(result, "generated_requirements_a2a.md")
        
        # Generate and display summary
        summary = generate_summary_report(result)
        print(summary)
        
        print(f"\n📄 Requirements saved to: generated_requirements_a2a.md")
        print(f"🔗 Conversation ID: {result.get('conversation_id', 'N/A')}")
        print(f"📡 Protocol Used: {result.get('protocol', 'A2A')}")
    else:
        print("\n❌ No requirements were generated.")
    
    # Show JSON output
    print("\n" + "="*60)
    print("A2A PROTOCOL JSON OUTPUT")
    print("="*60)
    print(json.dumps(result, indent=2))
