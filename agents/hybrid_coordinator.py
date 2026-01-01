"""
Hybrid coordinator that supports both direct calls and A2A messaging
"""
import sys
import os
import json
from typing import Optional, Dict, Any

# Add the parent directory to Python path when running directly
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    sys.path.insert(0, parent_dir)

# Direct imports (current approach)
from agents.repo_analyzer import handle as analyze_repo
from agents.domain_mapper import handle as map_domain
from agents.requirements_writer import handle as write_reqs
from output_formatter import save_requirements_to_file, generate_summary_report

# A2A imports (future approach)
try:
    from a2a import MessageFactory, message_router
    A2A_AVAILABLE = True
except ImportError:
    A2A_AVAILABLE = False

class HybridCoordinator:
    """Coordinator that can use either direct calls or A2A messaging"""
    
    def __init__(self, use_a2a: bool = False):
        self.use_a2a = use_a2a and A2A_AVAILABLE
        self.conversation_id = None
        
        if self.use_a2a:
            print("🔄 Using A2A messaging mode")
        else:
            print("⚡ Using direct call mode")
    
    async def run_async(self) -> Dict[str, Any]:
        """Run using A2A messaging (async)"""
        if not self.use_a2a:
            raise ValueError("A2A mode not enabled or available")
        
        print("🚀 Starting A2A Requirements Generation Process...")
        
        # Step 1: Repository Analysis via A2A
        analyze_msg = MessageFactory.create_analyze_repository_request(
            from_agent="hybrid_coordinator"
        )
        self.conversation_id = analyze_msg.conversation_id
        
        print(f"\n📊 Step 1: Analyzing Repository (A2A)...")
        inventory_response = await message_router.route_message(analyze_msg)
        
        if not inventory_response or not inventory_response.success:
            raise Exception("Repository analysis failed")
        
        inventory = inventory_response.payload
        print(f"   Found {inventory['payload']['file_count']} files")
        
        # Step 2: Domain Mapping via A2A
        print(f"\n🗺️  Step 2: Mapping Domain Model (A2A)...")
        # Continue with A2A pattern...
        
        return {"intent": "generation_complete", "payload": []}
    
    def run_direct(self) -> Dict[str, Any]:
        """Run using direct function calls (current approach)"""
        print("🚀 Starting Direct Requirements Generation Process...")
        
        # Step 1: Analyze repository
        print("\n📊 Step 1: Analyzing Repository...")
        inventory_msg = {"intent": "analyze_repository", "payload": {}}
        inventory = analyze_repo(inventory_msg)
        
        print(f"   Found {inventory['payload']['file_count']} files")
        print(f"   Found {len(inventory['payload']['controllers'])} controllers")
        print(f"   Identified {len(inventory['payload']['modules'])} modules")
        
        # Step 2: Map domain model
        print("\n🗺️  Step 2: Mapping Domain Model...")
        domain_msg = {"intent": "repository_inventory", "payload": inventory["payload"]}
        domain = map_domain(domain_msg)
        
        use_cases_count = len(domain["payload"])
        print(f"   Generated {use_cases_count} use cases")
        
        if use_cases_count == 0:
            print("   ⚠️  No use cases generated. Check controller analysis.")
            return domain
        
        # Step 3: Write requirements
        print("\n📝 Step 3: Writing Requirements...")
        reqs_msg = {"intent": "use_case_model", "payload": domain["payload"]}
        requirements = write_reqs(reqs_msg)
        
        requirements_count = len(requirements["payload"])
        print(f"   Generated {requirements_count} requirements")
        
        print("\n✅ Requirements Generation Complete!")
        return requirements
    
    async def run(self) -> Dict[str, Any]:
        """Run the coordinator (auto-detects mode)"""
        if self.use_a2a:
            return await self.run_async()
        else:
            return self.run_direct()

def run_direct():
    """Backward compatibility function"""
    coordinator = HybridCoordinator(use_a2a=False)
    return coordinator.run_direct()

async def run_a2a():
    """New A2A function"""
    coordinator = HybridCoordinator(use_a2a=True)
    return await coordinator.run()

if __name__ == "__main__":
    import asyncio
    
    # Default to direct mode for backward compatibility
    mode = os.getenv("COORDINATOR_MODE", "direct")
    
    if mode == "a2a" and A2A_AVAILABLE:
        print("Running in A2A mode...")
        result = asyncio.run(run_a2a())
    else:
        print("Running in direct mode...")
        result = run_direct()
    
    # Save and display results
    if result["payload"]:
        save_requirements_to_file(result, "generated_requirements.md")
        summary = generate_summary_report(result)
        print(summary)
    
    print("\n" + "="*60)
    print("JSON OUTPUT")
    print("="*60)
    print(json.dumps(result, indent=2))