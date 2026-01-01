"""
Message router for handling A2A message routing and processing
"""
import asyncio
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timedelta
import logging
from uuid import uuid4

from .envelope import A2AMessage, A2AResponse, A2AError, MessageStatus
from .agent_registry import agent_registry, AgentInfo
from .message_factory import MessageValidator

logger = logging.getLogger(__name__)

class MessageRouter:
    """Routes and processes A2A messages between agents"""
    
    def __init__(self):
        self._message_queue: Dict[str, List[A2AMessage]] = {}
        self._pending_responses: Dict[str, A2AMessage] = {}
        self._message_handlers: Dict[str, Callable] = {}
        self._processing_stats = {
            "messages_processed": 0,
            "messages_failed": 0,
            "average_processing_time": 0.0
        }
    
    def register_handler(self, agent_name: str, handler: Callable):
        """Register a message handler for an agent"""
        self._message_handlers[agent_name] = handler
        logger.info(f"Registered handler for agent: {agent_name}")
    
    async def route_message(self, message: A2AMessage) -> Optional[A2AResponse]:
        """Route a message to the appropriate agent"""
        
        # Validate message
        is_valid, error_msg = MessageValidator.validate_message(message)
        if not is_valid:
            logger.error(f"Invalid message: {error_msg}")
            return self._create_error_response(message, "validation_error", error_msg)
        
        # Check if agent can handle the intent
        can_route, route_error = agent_registry.validate_message_routing(message.intent)
        if not can_route:
            logger.error(f"Cannot route message: {route_error}")
            return self._create_error_response(message, "routing_error", route_error)
        
        # Get target agent
        target_agent = agent_registry.get_agent_for_intent(message.intent)
        if not target_agent:
            error_msg = f"No agent found for intent: {message.intent}"
            logger.error(error_msg)
            return self._create_error_response(message, "no_agent", error_msg)
        
        # Update message status
        message.status = MessageStatus.PROCESSING
        
        # Update agent status
        agent_registry.update_agent_status(target_agent, "processing", message.intent)
        
        try:
            # Process message
            start_time = datetime.utcnow()
            response = await self._process_message(target_agent, message)
            end_time = datetime.utcnow()
            
            # Update processing stats
            processing_time = (end_time - start_time).total_seconds() * 1000
            self._update_processing_stats(processing_time, success=True)
            
            # Update agent status
            agent_registry.update_agent_status(target_agent, "idle")
            
            if response:
                response.processing_time_ms = processing_time
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            self._update_processing_stats(0, success=False)
            agent_registry.update_agent_status(target_agent, "error")
            return self._create_error_response(message, "processing_error", str(e))
    
    async def _process_message(self, agent_name: str, message: A2AMessage) -> Optional[A2AResponse]:
        """Process a message with the specified agent"""
        
        # Check if we have a registered handler
        if agent_name in self._message_handlers:
            handler = self._message_handlers[agent_name]
            try:
                result = await self._call_handler(handler, message)
                return self._create_success_response(message, result)
            except Exception as e:
                raise Exception(f"Handler error for {agent_name}: {str(e)}")
        
        # Fallback to direct agent invocation (for current implementation)
        return await self._invoke_agent_directly(agent_name, message)
    
    async def _call_handler(self, handler: Callable, message: A2AMessage) -> Any:
        """Call a message handler (async or sync)"""
        if asyncio.iscoroutinefunction(handler):
            return await handler(message)
        else:
            return handler(message)
    
    async def _invoke_agent_directly(self, agent_name: str, message: A2AMessage) -> Optional[A2AResponse]:
        """Invoke agent directly (for current implementation compatibility)"""
        
        try:
            # Import and call the appropriate agent handler
            if agent_name == "repo_analyzer":
                from agents.repo_analyzer import handle
                result = handle({"intent": message.intent, "payload": message.payload})
                return self._create_success_response(message, result)
            
            elif agent_name == "domain_mapper":
                from agents.domain_mapper import handle
                result = handle({"intent": message.intent, "payload": message.payload})
                return self._create_success_response(message, result)
            
            elif agent_name == "requirements_writer":
                from agents.requirements_writer import handle
                result = handle({"intent": message.intent, "payload": message.payload})
                return self._create_success_response(message, result)
            
            elif agent_name == "coordinator":
                from agents.coordinator import run
                result = run()
                return self._create_success_response(message, result)
            
            else:
                raise Exception(f"Unknown agent: {agent_name}")
                
        except ImportError as e:
            raise Exception(f"Cannot import agent {agent_name}: {str(e)}")
        except Exception as e:
            raise Exception(f"Agent execution error: {str(e)}")
    
    def _create_success_response(self, original_message: A2AMessage, result: Any) -> A2AResponse:
        """Create a successful response message"""
        return A2AResponse(
            conversation_id=original_message.conversation_id,
            from_agent=original_message.to_agent,
            to_agent=original_message.from_agent,
            intent=result.get("intent", "response") if isinstance(result, dict) else "response",
            payload=result if isinstance(result, dict) else {"result": result},
            correlation_id=original_message.message_id,
            success=True
        )
    
    def _create_error_response(self, original_message: A2AMessage, error_type: str, error_message: str) -> A2AError:
        """Create an error response message"""
        return A2AError(
            conversation_id=original_message.conversation_id,
            from_agent="message_router",
            to_agent=original_message.from_agent,
            error_type=error_type,
            error_message=error_message,
            correlation_id=original_message.message_id
        )
    
    def _update_processing_stats(self, processing_time_ms: float, success: bool):
        """Update processing statistics"""
        if success:
            self._processing_stats["messages_processed"] += 1
            # Update rolling average
            current_avg = self._processing_stats["average_processing_time"]
            total_messages = self._processing_stats["messages_processed"]
            new_avg = ((current_avg * (total_messages - 1)) + processing_time_ms) / total_messages
            self._processing_stats["average_processing_time"] = new_avg
        else:
            self._processing_stats["messages_failed"] += 1
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        return self._processing_stats.copy()
    
    async def broadcast_message(self, message: A2AMessage, target_agents: List[str]) -> List[A2AResponse]:
        """Broadcast a message to multiple agents"""
        responses = []
        
        for agent_name in target_agents:
            # Create a copy of the message for each agent
            agent_message = A2AMessage(
                conversation_id=message.conversation_id,
                from_agent=message.from_agent,
                to_agent=agent_name,
                intent=message.intent,
                payload=message.payload.copy(),
                priority=message.priority
            )
            
            response = await self.route_message(agent_message)
            if response:
                responses.append(response)
        
        return responses
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get message queue status"""
        return {
            "total_queued_messages": sum(len(queue) for queue in self._message_queue.values()),
            "queues_by_agent": {agent: len(queue) for agent, queue in self._message_queue.items()},
            "pending_responses": len(self._pending_responses),
            "registered_handlers": list(self._message_handlers.keys())
        }

# Global router instance
message_router = MessageRouter()