from pydantic import BaseModel, Field
from typing import Any, Dict, Optional, List
from uuid import uuid4
from datetime import datetime
from enum import Enum

class MessagePriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class MessageStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"

class A2AMessage(BaseModel):
    """Agent-to-Agent message envelope"""
    message_id: str = Field(default_factory=lambda: str(uuid4()))
    conversation_id: str
    from_agent: str
    to_agent: str
    intent: str
    payload: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    priority: MessagePriority = MessagePriority.NORMAL
    status: MessageStatus = MessageStatus.PENDING
    correlation_id: Optional[str] = None  # For request-response correlation
    reply_to: Optional[str] = None  # For response routing
    timeout_seconds: Optional[int] = 300  # 5 minute default timeout
    retry_count: int = 0
    max_retries: int = 3
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class A2AResponse(BaseModel):
    """Agent-to-Agent response message"""
    message_id: str = Field(default_factory=lambda: str(uuid4()))
    conversation_id: str
    from_agent: str
    to_agent: str
    intent: str
    payload: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: str  # Links to original request
    success: bool = True
    error_message: Optional[str] = None
    processing_time_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class A2AError(BaseModel):
    """Agent-to-Agent error message"""
    message_id: str = Field(default_factory=lambda: str(uuid4()))
    conversation_id: str
    from_agent: str
    to_agent: str
    intent: str = "processing_error"
    error_type: str
    error_message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: Optional[str] = None
    stack_trace: Optional[str] = None
    retry_possible: bool = True
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class MessageBatch(BaseModel):
    """Batch of messages for bulk processing"""
    batch_id: str = Field(default_factory=lambda: str(uuid4()))
    messages: List[A2AMessage]
    batch_size: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    def __init__(self, **data):
        super().__init__(**data)
        if self.batch_size == 0:
            self.batch_size = len(self.messages)

class ConversationContext(BaseModel):
    """Context for a conversation between agents"""
    conversation_id: str
    participants: List[str]  # Agent names
    started_at: datetime
    last_activity: datetime
    status: str  # "active", "completed", "failed"
    message_count: int = 0
    context_data: Optional[Dict[str, Any]] = None
