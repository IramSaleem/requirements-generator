"""
Message factory for creating standardized A2A messages
"""
from typing import Dict, Any, Optional
from uuid import uuid4
from datetime import datetime

from .envelope import A2AMessage, A2AResponse, A2AError, MessagePriority
from .intents import *
from .schemas import *

class MessageFactory:
    """Factory for creating standardized A2A messages"""
    
    @staticmethod
    def create_analyze_repository_request(
        from_agent: str,
        conversation_id: Optional[str] = None
    ) -> A2AMessage:
        """Create a repository analysis request"""
        return A2AMessage(
            conversation_id=conversation_id or str(uuid4()),
            from_agent=from_agent,
            to_agent="repo_analyzer",
            intent=ANALYZE_REPOSITORY,
            payload={}
        )
    
    @staticmethod
    def create_repository_inventory_response(
        from_agent: str,
        to_agent: str,
        conversation_id: str,
        inventory: RepositoryInventory,
        correlation_id: str
    ) -> A2AResponse:
        """Create a repository inventory response"""
        return A2AResponse(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent=to_agent,
            intent=REPOSITORY_INVENTORY,
            payload=inventory.dict(),
            correlation_id=correlation_id
        )
    
    @staticmethod
    def create_map_domain_request(
        from_agent: str,
        conversation_id: str,
        inventory: Dict[str, Any]  # Accept dict instead of RepositoryInventory object
    ) -> A2AMessage:
        """Create a domain mapping request"""
        return A2AMessage(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent="domain_mapper",
            intent=REPOSITORY_INVENTORY,  # Use correct intent that domain_mapper expects
            payload=inventory  # Pass inventory dict directly
        )
    
    @staticmethod
    def create_use_case_model_response(
        from_agent: str,
        to_agent: str,
        conversation_id: str,
        use_cases: List[UseCase],
        correlation_id: str
    ) -> A2AResponse:
        """Create a use case model response"""
        return A2AResponse(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent=to_agent,
            intent=USE_CASE_MODEL,
            payload=[uc.dict() for uc in use_cases],
            correlation_id=correlation_id
        )
    
    @staticmethod
    def create_write_requirements_request(
        from_agent: str,
        conversation_id: str,
        use_cases: List[Dict[str, Any]]  # Accept list of dicts instead of UseCase objects
    ) -> A2AMessage:
        """Create a requirements writing request"""
        return A2AMessage(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent="requirements_writer",
            intent=USE_CASE_MODEL,  # Use correct intent that requirements_writer expects
            payload={"use_cases": use_cases}  # Wrap in dict to satisfy A2AMessage validation
        )
    
    @staticmethod
    def create_draft_requirements_response(
        from_agent: str,
        to_agent: str,
        conversation_id: str,
        requirements: List[str],
        correlation_id: str
    ) -> A2AResponse:
        """Create a draft requirements response"""
        return A2AResponse(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent=to_agent,
            intent=DRAFT_REQUIREMENTS,
            payload={"requirements": requirements},
            correlation_id=correlation_id
        )
    
    @staticmethod
    def create_error_message(
        from_agent: str,
        to_agent: str,
        conversation_id: str,
        error_type: str,
        error_message: str,
        correlation_id: Optional[str] = None
    ) -> A2AError:
        """Create an error message"""
        return A2AError(
            conversation_id=conversation_id,
            from_agent=from_agent,
            to_agent=to_agent,
            error_type=error_type,
            error_message=error_message,
            correlation_id=correlation_id
        )
    
    @staticmethod
    def create_generation_request(
        from_agent: str,
        conversation_id: Optional[str] = None,
        repository_path: Optional[str] = None,
        output_format: str = "markdown"
    ) -> A2AMessage:
        """Create a requirements generation request"""
        return A2AMessage(
            conversation_id=conversation_id or str(uuid4()),
            from_agent=from_agent,
            to_agent="coordinator",
            intent=START_GENERATION,
            payload={
                "repository_path": repository_path,
                "output_format": output_format,
                "include_acceptance_criteria": True
            },
            priority=MessagePriority.HIGH
        )

class MessageValidator:
    """Validator for A2A messages"""
    
    @staticmethod
    def validate_message(message: A2AMessage) -> tuple[bool, Optional[str]]:
        """Validate an A2A message"""
        
        # Check required fields
        if not message.conversation_id:
            return False, "Missing conversation_id"
        
        if not message.from_agent:
            return False, "Missing from_agent"
        
        if not message.to_agent:
            return False, "Missing to_agent"
        
        if not message.intent:
            return False, "Missing intent"
        
        # Check intent validity
        valid_intents = [
            ANALYZE_REPOSITORY, REPOSITORY_INVENTORY,
            MAP_DOMAIN, USE_CASE_MODEL,
            WRITE_REQUIREMENTS, DRAFT_REQUIREMENTS,
            START_GENERATION, GENERATION_COMPLETE,
            PROCESSING_ERROR, VALIDATION_ERROR
        ]
        
        if message.intent not in valid_intents:
            return False, f"Invalid intent: {message.intent}"
        
        return True, None
    
    @staticmethod
    def validate_payload_for_intent(intent: str, payload: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate payload structure for specific intent"""
        
        if intent == ANALYZE_REPOSITORY:
            # No specific payload requirements
            return True, None
        
        elif intent == REPOSITORY_INVENTORY:
            required_fields = ["file_count", "modules", "controllers"]
            for field in required_fields:
                if field not in payload:
                    return False, f"Missing required field: {field}"
        
        elif intent == MAP_DOMAIN:
            if "inventory" not in payload:
                return False, "Missing inventory in payload"
        
        elif intent == USE_CASE_MODEL:
            if not isinstance(payload, list):
                return False, "Payload should be a list of use cases"
        
        elif intent == WRITE_REQUIREMENTS:
            if "use_cases" not in payload:
                return False, "Missing use_cases in payload"
        
        elif intent == DRAFT_REQUIREMENTS:
            if "requirements" not in payload:
                return False, "Missing requirements in payload"
        
        return True, None