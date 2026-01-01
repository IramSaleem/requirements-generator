"""
Agent registry for managing agent capabilities and routing
"""
from typing import Dict, List, Optional, Set
from datetime import datetime
from dataclasses import dataclass

from .schemas import AgentCapabilities, AgentStatus
from .intents import *

@dataclass
class AgentInfo:
    """Information about a registered agent"""
    name: str
    capabilities: AgentCapabilities
    status: AgentStatus
    handler_function: Optional[callable] = None
    last_heartbeat: Optional[datetime] = None

class AgentRegistry:
    """Registry for managing agents in the requirements generation system"""
    
    def __init__(self):
        self._agents: Dict[str, AgentInfo] = {}
        self._intent_routing: Dict[str, str] = {}
        self._initialize_default_agents()
    
    def _initialize_default_agents(self):
        """Initialize the default agents for requirements generation"""
        
        # Repository Analyzer
        repo_analyzer = AgentCapabilities(
            agent_name="repo_analyzer",
            supported_intents=[ANALYZE_REPOSITORY],
            input_schemas={
                ANALYZE_REPOSITORY: "AnalyzeRepositoryRequest"
            },
            output_schemas={
                ANALYZE_REPOSITORY: "AnalyzeRepositoryResponse"
            },
            description="Analyzes repository structure and extracts controllers, modules, and file statistics"
        )
        
        self.register_agent(repo_analyzer)
        
        # Domain Mapper
        domain_mapper = AgentCapabilities(
            agent_name="domain_mapper",
            supported_intents=[REPOSITORY_INVENTORY],  # Domain mapper handles repository_inventory intent
            input_schemas={
                REPOSITORY_INVENTORY: "MapDomainRequest"
            },
            output_schemas={
                REPOSITORY_INVENTORY: "MapDomainResponse"
            },
            description="Maps repository structure to business domain model and use cases"
        )
        
        self.register_agent(domain_mapper)
        
        # Requirements Writer
        requirements_writer = AgentCapabilities(
            agent_name="requirements_writer",
            supported_intents=[USE_CASE_MODEL],  # Requirements writer handles use_case_model intent
            input_schemas={
                USE_CASE_MODEL: "WriteRequirementsRequest"
            },
            output_schemas={
                USE_CASE_MODEL: "WriteRequirementsResponse"
            },
            description="Generates formal requirements documentation from use cases"
        )
        
        self.register_agent(requirements_writer)
        
        # Coordinator
        coordinator = AgentCapabilities(
            agent_name="coordinator",
            supported_intents=[START_GENERATION, GENERATION_COMPLETE],
            input_schemas={
                START_GENERATION: "GenerationRequest"
            },
            output_schemas={
                GENERATION_COMPLETE: "GenerationResponse"
            },
            description="Orchestrates the entire requirements generation process"
        )
        
        self.register_agent(coordinator)
    
    def register_agent(self, capabilities: AgentCapabilities, handler: Optional[callable] = None):
        """Register an agent with its capabilities"""
        
        status = AgentStatus(
            agent_name=capabilities.agent_name,
            status="idle",
            last_activity=datetime.utcnow()
        )
        
        agent_info = AgentInfo(
            name=capabilities.agent_name,
            capabilities=capabilities,
            status=status,
            handler_function=handler
        )
        
        self._agents[capabilities.agent_name] = agent_info
        
        # Update intent routing
        for intent in capabilities.supported_intents:
            self._intent_routing[intent] = capabilities.agent_name
    
    def unregister_agent(self, agent_name: str):
        """Unregister an agent"""
        if agent_name in self._agents:
            # Remove from intent routing
            agent_intents = self._agents[agent_name].capabilities.supported_intents
            for intent in agent_intents:
                if intent in self._intent_routing:
                    del self._intent_routing[intent]
            
            # Remove agent
            del self._agents[agent_name]
    
    def get_agent_for_intent(self, intent: str) -> Optional[str]:
        """Get the agent name that handles a specific intent"""
        return self._intent_routing.get(intent)
    
    def get_agent_info(self, agent_name: str) -> Optional[AgentInfo]:
        """Get information about a specific agent"""
        return self._agents.get(agent_name)
    
    def get_all_agents(self) -> Dict[str, AgentInfo]:
        """Get all registered agents"""
        return self._agents.copy()
    
    def update_agent_status(self, agent_name: str, status: str, current_task: Optional[str] = None):
        """Update an agent's status"""
        if agent_name in self._agents:
            agent_info = self._agents[agent_name]
            agent_info.status.status = status
            agent_info.status.current_task = current_task
            agent_info.status.last_activity = datetime.utcnow()
    
    def get_agents_by_status(self, status: str) -> List[str]:
        """Get all agents with a specific status"""
        return [
            name for name, info in self._agents.items()
            if info.status.status == status
        ]
    
    def get_supported_intents(self) -> Set[str]:
        """Get all supported intents across all agents"""
        intents = set()
        for agent_info in self._agents.values():
            intents.update(agent_info.capabilities.supported_intents)
        return intents
    
    def validate_message_routing(self, intent: str) -> tuple[bool, Optional[str]]:
        """Validate that a message can be routed"""
        if intent not in self._intent_routing:
            return False, f"No agent registered for intent: {intent}"
        
        agent_name = self._intent_routing[intent]
        if agent_name not in self._agents:
            return False, f"Agent {agent_name} not found in registry"
        
        agent_status = self._agents[agent_name].status.status
        if agent_status == "error":
            return False, f"Agent {agent_name} is in error state"
        
        return True, None
    
    def get_agent_statistics(self) -> Dict[str, any]:
        """Get statistics about registered agents"""
        total_agents = len(self._agents)
        status_counts = {}
        
        for agent_info in self._agents.values():
            status = agent_info.status.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "total_agents": total_agents,
            "status_distribution": status_counts,
            "supported_intents": len(self.get_supported_intents()),
            "intent_routing": self._intent_routing.copy()
        }

# Global registry instance
agent_registry = AgentRegistry()