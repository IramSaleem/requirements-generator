def handle(message: dict) -> dict:
    assert message["intent"] == "use_case_model"

    # Handle both direct payload and wrapped payload formats
    payload = message["payload"]
    
    # Debug: Print payload structure
    print(f"   🔍 Requirements Writer received payload type: {type(payload)}")
    print(f"   🔍 Payload keys: {list(payload.keys()) if isinstance(payload, dict) else 'Not a dict'}")
    
    # Handle case where message router passes the entire response
    if isinstance(payload, dict):
        if "payload" in payload and isinstance(payload["payload"], list):
            # This is a wrapped response from message router
            use_cases = payload["payload"]
            print(f"   📦 Unwrapped payload: {len(use_cases)} use cases")
        elif "use_cases" in payload:
            # This is a direct wrapped format
            use_cases_data = payload["use_cases"]
            print(f"   🔍 use_cases content: {use_cases_data}")
            
            # Check if use_cases_data is another response wrapper
            if isinstance(use_cases_data, dict) and "payload" in use_cases_data:
                use_cases = use_cases_data["payload"]
                print(f"   📦 Extracted from nested response: {len(use_cases)} use cases")
            else:
                use_cases = use_cases_data
                print(f"   📦 Found use_cases key: {len(use_cases)} use cases")
        elif isinstance(payload, dict) and all(key in payload for key in ["use_case", "module"]):
            # Single use case as dict
            use_cases = [payload]
        else:
            # Try to extract use cases from various formats
            use_cases = []
            # Check if the entire payload is actually the response wrapper
            if "intent" in payload and "payload" in payload:
                # This is the entire response object, extract the actual payload
                actual_payload = payload["payload"]
                if isinstance(actual_payload, list):
                    use_cases = actual_payload
                    print(f"   📦 Extracted from response wrapper: {len(use_cases)} use cases")
                else:
                    print(f"   ⚠️  Response payload is not a list: {type(actual_payload)}")
            else:
                for key, value in payload.items():
                    if key in ["intent", "payload"] and isinstance(value, list):
                        # Check if this list contains use cases
                        if len(value) > 0 and isinstance(value[0], dict) and "use_case" in value[0]:
                            use_cases = value
                            print(f"   📦 Found use cases in {key}: {len(use_cases)} use cases")
                            break
                    elif isinstance(value, list) and len(value) > 0:
                        if isinstance(value[0], dict) and "use_case" in value[0]:
                            use_cases = value
                            print(f"   📦 Found use cases in {key}: {len(use_cases)} use cases")
                            break
    elif isinstance(payload, list):
        use_cases = payload
    else:
        print(f"   ⚠️  Unexpected payload format: {payload}")
        use_cases = []

    requirements = []

    # Handle empty use cases
    if not use_cases:
        print("   ⚠️  No use cases provided")
        return {
            "intent": "draft_requirements",
            "payload": []
        }

    print(f"   📋 Processing {len(use_cases)} use cases")
    
    # Debug: Print the actual use_cases content
    for i, uc in enumerate(use_cases):
        print(f"   🔍 Use case {i}: {type(uc)} - {uc}")

    # Group use cases by module for better organization
    modules = {}
    for uc in use_cases:
        if isinstance(uc, dict) and "use_case" in uc:
            module = uc.get("module", "Core")
            if module not in modules:
                modules[module] = []
            modules[module].append(uc)
        else:
            print(f"   ⚠️  Skipping invalid use case: {uc}")

    # Generate requirements for each module
    for module_name, module_use_cases in modules.items():
        # Add module header
        requirements.append(f"\n## {module_name} Module Requirements\n")
        
        for i, uc in enumerate(module_use_cases, 1):
            use_case = uc.get("use_case", "Unknown Use Case")
            controller = uc.get("controller", "")
            action = uc.get("action", "")
            
            # Generate structured requirement
            req_id = f"{module_name.upper()}-{i:03d}"
            requirement = generate_requirement(req_id, use_case, module_name, controller, action)
            requirements.append(requirement)

    print(f"   ✅ Generated {len(requirements)} requirements from {len(use_cases)} use cases")

    return {
        "intent": "draft_requirements",
        "payload": requirements
    }

def generate_requirement(req_id: str, use_case: str, module: str, controller: str, action: str) -> str:
    """Generate a structured requirement from use case information"""
    
    # Determine requirement type and priority
    req_type = determine_requirement_type(use_case)
    priority = determine_priority(use_case, module)
    
    # Generate main requirement statement
    main_statement = generate_main_statement(use_case)
    
    # Generate acceptance criteria
    acceptance_criteria = generate_acceptance_criteria(use_case, action)
    
    # Format the complete requirement
    requirement = f"""**{req_id}: {use_case}**
- **Type**: {req_type}
- **Priority**: {priority}
- **Description**: {main_statement}
- **Acceptance Criteria**:
{acceptance_criteria}
- **Source**: {controller}Controller.{action}()
"""
    
    return requirement

def determine_requirement_type(use_case: str) -> str:
    """Classify requirement type based on use case"""
    use_case_lower = use_case.lower()
    
    if any(word in use_case_lower for word in ["create", "add", "place", "submit"]):
        return "Functional - Create"
    elif any(word in use_case_lower for word in ["view", "list", "show", "display"]):
        return "Functional - Read"
    elif any(word in use_case_lower for word in ["update", "edit", "modify"]):
        return "Functional - Update"
    elif any(word in use_case_lower for word in ["delete", "remove", "cancel"]):
        return "Functional - Delete"
    elif any(word in use_case_lower for word in ["login", "logout", "register", "auth"]):
        return "Functional - Security"
    else:
        return "Functional - Business Logic"

def determine_priority(use_case: str, module: str) -> str:
    """Determine requirement priority"""
    use_case_lower = use_case.lower()
    
    # High priority for core business functions
    if module.lower() in ["ordering", "catalog"] and any(word in use_case_lower for word in ["create", "place", "view"]):
        return "High"
    # Medium priority for user management
    elif any(word in use_case_lower for word in ["login", "register", "user"]):
        return "Medium"
    # Low priority for admin functions
    elif "admin" in use_case_lower or "manage" in use_case_lower:
        return "Low"
    else:
        return "Medium"

def generate_main_statement(use_case: str) -> str:
    """Generate the main requirement statement"""
    use_case_lower = use_case.lower()
    
    if "view" in use_case_lower and "list" in use_case_lower:
        return f"The system shall allow users to {use_case.lower()} with appropriate filtering and sorting options."
    elif "view" in use_case_lower and "details" in use_case_lower:
        return f"The system shall allow users to {use_case.lower()} including all relevant information."
    elif "create" in use_case_lower or "add" in use_case_lower:
        return f"The system shall allow authorized users to {use_case.lower()} with proper validation."
    elif "update" in use_case_lower or "edit" in use_case_lower:
        return f"The system shall allow authorized users to {use_case.lower()} with data integrity checks."
    elif "delete" in use_case_lower or "cancel" in use_case_lower:
        return f"The system shall allow authorized users to {use_case.lower()} with confirmation prompts."
    else:
        return f"The system shall allow users to {use_case.lower()}."

def generate_acceptance_criteria(use_case: str, action: str) -> str:
    """Generate acceptance criteria based on use case type"""
    use_case_lower = use_case.lower()
    criteria = []
    
    if "view" in use_case_lower and "list" in use_case_lower:
        criteria = [
            "  - User can access the list view",
            "  - Data is displayed in a readable format",
            "  - Pagination is available for large datasets",
            "  - Loading states are shown during data retrieval"
        ]
    elif "view" in use_case_lower and "details" in use_case_lower:
        criteria = [
            "  - User can access detailed information",
            "  - All relevant data fields are displayed",
            "  - Navigation back to list view is available",
            "  - Error handling for non-existent items"
        ]
    elif "create" in use_case_lower or "add" in use_case_lower:
        criteria = [
            "  - User can access the creation form",
            "  - All required fields are validated",
            "  - Success confirmation is displayed",
            "  - Error messages are clear and actionable"
        ]
    elif "update" in use_case_lower or "edit" in use_case_lower:
        criteria = [
            "  - User can access the edit form with pre-populated data",
            "  - Changes are validated before saving",
            "  - Concurrent edit conflicts are handled",
            "  - Success/failure feedback is provided"
        ]
    elif "delete" in use_case_lower or "cancel" in use_case_lower:
        criteria = [
            "  - User receives confirmation prompt before action",
            "  - Action can be undone if applicable",
            "  - Related data dependencies are handled",
            "  - Success/failure feedback is provided"
        ]
    else:
        criteria = [
            "  - User can successfully complete the action",
            "  - Appropriate feedback is provided",
            "  - Error conditions are handled gracefully",
            "  - Security and authorization checks are performed"
        ]
    
    return "\n".join(criteria)
