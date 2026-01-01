"""
Domain Mapper Agent - Uses MCP Protocol for file operations
"""
from repo_tools.shared_repo_tools import read_file
import re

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
    assert message["intent"] == "repository_inventory"

    print("🗺️  Domain Mapper Agent")
    print(f"📡 MCP Protocol Available: {MCP_AVAILABLE}")

    controllers = message["payload"]["controllers"]
    use_cases = []

    for controller_path in controllers:
        controller_name = extract_controller_name(controller_path)
        controller_type = classify_controller(controller_name)

        if controller_type != "domain":
            continue

        module = infer_module(controller_name)
        
        # Use MCP protocol for file reading when available
        if MCP_AVAILABLE:
            print(f"   📤 MCP Call: read_file for {controller_path}")
            actions = extract_actions_mcp(controller_path)
        else:
            print(f"   ⚡ Direct file read for {controller_path}")
            actions = extract_actions_direct(controller_path)

        for action in actions:
            use_case = action_to_use_case(action, controller_name)
            if use_case:
                use_cases.append({
                    "use_case": use_case,
                    "module": module,
                    "controller": controller_name,
                    "action": action,
                    "source": controller_path
                })

    # Remove duplicates while preserving order
    unique_use_cases = []
    seen = set()
    for uc in use_cases:
        key = (uc['use_case'], uc['module'])
        if key not in seen:
            seen.add(key)
            unique_use_cases.append(uc)

    print(f"   ✅ Generated {len(unique_use_cases)} unique use cases")
    
    return {
        "intent": "use_case_model",
        "payload": unique_use_cases
    }

def extract_actions_mcp(controller_path: str) -> list[str]:
    """Extract actions using MCP protocol"""
    source = mcp.call("read_file", {"relative_path": controller_path})
    print(f"   📥 MCP Response: {len(source)} characters read")
    
    if not source:
        return []
    
    return parse_actions_from_source(source, controller_path)

def extract_actions_direct(controller_path: str) -> list[str]:
    """Extract actions using direct file access"""
    source = read_file(controller_path)
    if not source:
        return []
    
    return parse_actions_from_source(source, controller_path)

def parse_actions_from_source(source: str, controller_path: str) -> list[str]:
    """Parse action methods from controller source code"""
    # Enhanced regex to capture various method signatures
    patterns = [
        # Standard action methods
        r'public\s+(?:async\s+)?(?:Task<.*?>|IActionResult|ActionResult<.*?>|JsonResult|ViewResult)\s+(\w+)\s*\(',
        # HTTP attribute methods
        r'\[Http(?:Get|Post|Put|Delete|Patch)\][\s\S]*?public\s+(?:async\s+)?(?:Task<.*?>|IActionResult|ActionResult<.*?>)\s+(\w+)\s*\(',
        # Simple public methods
        r'public\s+(?:async\s+)?(?:Task<.*?>|.*?)\s+(\w+)\s*\([^)]*\)\s*{',
    ]
    
    actions = set()
    for pattern in patterns:
        matches = re.findall(pattern, source, re.MULTILINE | re.IGNORECASE)
        actions.update(matches)
    
    # Filter out common non-action methods
    excluded_methods = {"dispose", "finalize", "gethashcode", "equals", "tostring", "configure"}
    actions = [action for action in actions if action.lower() not in excluded_methods]
    
    print(f"   🎯 Methods found in {controller_path}: {list(actions)}")
    return list(actions)

def extract_controller_name(controller_path: str) -> str:
    """Extract clean controller name from path"""
    filename = controller_path.split("/")[-1]
    return filename.replace("Controller.cs", "").replace("Controller", "")

def infer_module(controller_name: str) -> str:
    """Map controller names to business modules"""
    name_lower = controller_name.lower()
    
    # E-commerce specific mappings
    ordering_keywords = ["order", "basket", "cart", "checkout", "payment", "shipping"]
    catalog_keywords = ["catalog", "product", "item", "category", "brand"]
    identity_keywords = ["user", "account", "identity", "auth", "login", "register"]
    admin_keywords = ["manage", "admin", "dashboard"]
    
    if any(keyword in name_lower for keyword in ordering_keywords):
        return "Ordering"
    elif any(keyword in name_lower for keyword in catalog_keywords):
        return "Catalog"
    elif any(keyword in name_lower for keyword in identity_keywords):
        return "Identity"
    elif any(keyword in name_lower for keyword in admin_keywords):
        return "Administration"
    
    return "Core"

def classify_controller(controller_name: str) -> str:
    """Classify controller type for filtering"""
    name_lower = controller_name.lower()
    
    infrastructure_types = ["baseapi", "health", "config", "api"]
    identity_types = ["user", "account", "identity", "auth"]
    admin_types = ["manage", "admin"]
    
    if any(t in name_lower for t in infrastructure_types):
        return "infrastructure"
    elif any(t in name_lower for t in identity_types):
        return "identity"
    elif any(t in name_lower for t in admin_types):
        return "admin"
    
    return "domain"

def action_to_use_case(action: str, entity: str) -> str | None:
    """Convert controller action to business use case"""
    action_lower = action.lower()
    entity_clean = entity.replace("Controller", "")
    
    # CRUD operations
    if action_lower in ["create", "add", "new", "post"]:
        return f"Create {entity_clean}"
    elif action_lower in ["get", "list", "index", "all", "search", "find"]:
        return f"View {entity_clean} List"
    elif action_lower in ["details", "detail", "show", "view"]:
        return f"View {entity_clean} Details"
    elif action_lower in ["edit", "update", "put", "patch"]:
        return f"Update {entity_clean}"
    elif action_lower in ["delete", "remove", "destroy"]:
        return f"Delete {entity_clean}"
    
    # E-commerce specific actions
    elif action_lower in ["myorders", "userorders"]:
        return f"View My {entity_clean}s"
    elif action_lower in ["placeorder", "submitorder", "checkout"]:
        return f"Place {entity_clean}"
    elif action_lower in ["cancelorder", "cancel"]:
        return f"Cancel {entity_clean}"
    elif action_lower in ["addtocart", "addtobasket"]:
        return f"Add Item to {entity_clean}"
    elif action_lower in ["login", "signin"]:
        return "User Login"
    elif action_lower in ["logout", "signout"]:
        return "User Logout"
    elif action_lower in ["register", "signup"]:
        return "User Registration"
    
    # Generic fallback for unrecognized actions
    elif len(action) > 2:  # Avoid very short method names
        return f"{action.title()} {entity_clean}"
    
    return None



