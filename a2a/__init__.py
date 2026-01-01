"""
Agent-to-Agent (A2A) Communication Framework

This package provides a comprehensive framework for agent communication
in the requirements generation system.

Key Components:
- Message envelopes and schemas
- Intent definitions
- Message routing and processing
- Agent registry and capabilities
- Message factories for easy creation

Usage:
    from a2a import MessageFactory, message_router, agent_registry
    from a2a.intents import ANALYZE_REPOSITORY
    from a2a.schemas import RepositoryInventory
"""

# Core components
from .envelope import (
    A2AMessage,
    A2AResponse, 
    A2AError,
    MessageBatch,
    ConversationContext,
    MessagePriority,
    MessageStatus
)

from .schemas import (
    RepositoryInventory,
    UseCase,
    UseCaseModel,
    Requirement,
    RequirementsDocument,
    GenerationRequest,
    GenerationResponse,
    ProcessingError,
    ValidationError,
    AgentCapabilities,
    AgentStatus
)

from .message_factory import MessageFactory, MessageValidator
from .agent_registry import agent_registry, AgentInfo
from .message_router import message_router

# Intent constants
from . import intents

__version__ = "1.0.0"
__author__ = "Iram Saleem"

__all__ = [
    # Core message types
    "A2AMessage",
    "A2AResponse", 
    "A2AError",
    "MessageBatch",
    "ConversationContext",
    "MessagePriority",
    "MessageStatus",
    
    # Schema types
    "RepositoryInventory",
    "UseCase",
    "UseCaseModel", 
    "Requirement",
    "RequirementsDocument",
    "GenerationRequest",
    "GenerationResponse",
    "ProcessingError",
    "ValidationError",
    "AgentCapabilities",
    "AgentStatus",
    
    # Utilities
    "MessageFactory",
    "MessageValidator",
    "AgentInfo",
    
    # Singletons
    "agent_registry",
    "message_router",
    
    # Modules
    "intents"
]