"""
Example usage of the A2A communication framework
"""
import asyncio
from uuid import uuid4

from a2a import (
    MessageFactory, 
    message_router, 
    agent_registry,
    A2AMessage,
    RepositoryInventory
)
from a2a.intents import *

async def example_message_flow():
    """Example of how messages flow through the system"""
    
    print("🚀 A2A Communication Framework Example")
    print("=" * 50)
    
    # Create a conversation
    conversation_id = str(uuid4())
    print(f"📞 Starting conversation: {conversation_id}")
    
    # 1. Create repository analysis request
    print("\n📊 Step 1: Repository Analysis Request")
    analyze_request = MessageFactory.create_analyze_repository_request(
        from_agent="client",
        conversation_id=conversation_id
    )
    
    print(f"   Message ID: {analyze_request.message_id}")
    print(f"   Intent: {analyze_request.intent}")
    print(f"   From: {analyze_request.from_agent} -> To: {analyze_request.to_agent}")
    
    # Route the message
    response = await message_router.route_message(analyze_request)
    
    if response and response.success:
        print(f"   ✅ Response received: {response.intent}")
        inventory_data = response.payload
        
        # 2. Create domain mapping request
        print("\n🗺️  Step 2: Domain Mapping Request")
        inventory = RepositoryInventory(**inventory_data["payload"])
        
        domain_request = MessageFactory.create_map_domain_request(
            from_agent="client",
            conversation_id=conversation_id,
            inventory=inventory
        )
        
        print(f"   Message ID: {domain_request.message_id}")
        print(f"   Intent: {domain_request.intent}")
        
        domain_response = await message_router.route_message(domain_request)
        
        if domain_response and domain_response.success:
            print(f"   ✅ Response received: {domain_response.intent}")
            use_cases_data = domain_response.payload
            
            # 3. Create requirements writing request
            print("\n📝 Step 3: Requirements Writing Request")
            
            # Create a simple message for requirements writing
            req_message = A2AMessage(
                conversation_id=conversation_id,
                from_agent="client",
                to_agent="requirements_writer",
                intent=WRITE_REQUIREMENTS,
                payload=use_cases_data
            )
            
            req_response = await message_router.route_message(req_message)
            
            if req_response and req_response.success:
                print(f"   ✅ Response received: {req_response.intent}")
                requirements = req_response.payload
                
                print(f"\n📋 Generated {len(requirements.get('payload', []))} requirements")
            else:
                print(f"   ❌ Requirements writing failed")
        else:
            print(f"   ❌ Domain mapping failed")
    else:
        print(f"   ❌ Repository analysis failed")
    
    # Show statistics
    print("\n📈 Processing Statistics")
    stats = message_router.get_processing_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Show agent registry
    print("\n🤖 Agent Registry")
    agent_stats = agent_registry.get_agent_statistics()
    print(f"   Total agents: {agent_stats['total_agents']}")
    print(f"   Supported intents: {agent_stats['supported_intents']}")
    print(f"   Status distribution: {agent_stats['status_distribution']}")

def example_message_creation():
    """Example of creating different types of messages"""
    
    print("\n🏭 Message Factory Examples")
    print("=" * 30)
    
    conversation_id = str(uuid4())
    
    # Repository analysis request
    repo_msg = MessageFactory.create_analyze_repository_request(
        from_agent="example_client",
        conversation_id=conversation_id
    )
    print(f"Repository Analysis: {repo_msg.intent}")
    
    # Generation request
    gen_msg = MessageFactory.create_generation_request(
        from_agent="example_client",
        conversation_id=conversation_id,
        output_format="markdown"
    )
    print(f"Generation Request: {gen_msg.intent}")
    
    # Error message
    error_msg = MessageFactory.create_error_message(
        from_agent="example_agent",
        to_agent="example_client", 
        conversation_id=conversation_id,
        error_type="validation_error",
        error_message="Invalid payload format"
    )
    print(f"Error Message: {error_msg.error_type}")

def example_agent_registry():
    """Example of working with the agent registry"""
    
    print("\n🗂️  Agent Registry Examples")
    print("=" * 30)
    
    # Get all agents
    agents = agent_registry.get_all_agents()
    print(f"Registered agents: {list(agents.keys())}")
    
    # Get agent for specific intent
    analyzer_agent = agent_registry.get_agent_for_intent(ANALYZE_REPOSITORY)
    print(f"Agent for {ANALYZE_REPOSITORY}: {analyzer_agent}")
    
    # Get supported intents
    intents = agent_registry.get_supported_intents()
    print(f"Supported intents: {sorted(list(intents))}")
    
    # Validate routing
    can_route, error = agent_registry.validate_message_routing(ANALYZE_REPOSITORY)
    print(f"Can route {ANALYZE_REPOSITORY}: {can_route}")

if __name__ == "__main__":
    print("A2A Framework Examples")
    print("=" * 50)
    
    # Synchronous examples
    example_message_creation()
    example_agent_registry()
    
    # Asynchronous example
    print("\n🔄 Running async message flow...")
    asyncio.run(example_message_flow())