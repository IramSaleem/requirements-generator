"""
Test script for the requirements generator coordinator
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.coordinator import run
import json

def test_coordinator():
    """Test the full requirements generation pipeline"""
    print("🧪 Testing Requirements Generator...")
    
    try:
        result = run()
        
        # Validate result structure
        assert "intent" in result, "Missing intent in result"
        assert "payload" in result, "Missing payload in result"
        assert result["intent"] == "draft_requirements", f"Unexpected intent: {result['intent']}"
        
        payload = result["payload"]
        if payload:
            print(f"✅ Test passed: Generated {len(payload)} requirements")
            
            # Show sample requirement
            for item in payload:
                if item.startswith("**") and ":" in item:
                    print(f"\n📋 Sample requirement:")
                    print(item[:200] + "..." if len(item) > 200 else item)
                    break
        else:
            print("⚠️  Test completed but no requirements generated")
        
        return result
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        raise

if __name__ == "__main__":
    result = test_coordinator()
    
    print("\n" + "="*50)
    print("FULL JSON OUTPUT")
    print("="*50)
    print(json.dumps(result, indent=2))
