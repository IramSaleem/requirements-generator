from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

# Repository Analysis Schemas
class FileTypeStats(BaseModel):
    extension: str
    count: int

class RepositoryInventory(BaseModel):
    file_count: int
    modules: List[str]
    controllers: List[str]
    sample_files: List[str]
    file_types: Optional[Dict[str, int]] = None

class AnalyzeRepositoryRequest(BaseModel):
    """Request to analyze repository structure"""
    pass  # No parameters needed

class AnalyzeRepositoryResponse(BaseModel):
    """Response from repository analysis"""
    intent: str = "repository_inventory"
    payload: RepositoryInventory

# Domain Mapping Schemas
class UseCase(BaseModel):
    use_case: str
    module: str
    controller: str
    action: str
    source: str

class UseCaseModel(BaseModel):
    use_cases: List[UseCase]

class MapDomainRequest(BaseModel):
    """Request to map repository to domain model"""
    inventory: RepositoryInventory

class MapDomainResponse(BaseModel):
    """Response from domain mapping"""
    intent: str = "use_case_model"
    payload: List[UseCase]

# Requirements Writing Schemas
class Requirement(BaseModel):
    id: str
    title: str
    type: str
    priority: str
    description: str
    acceptance_criteria: List[str]
    source_controller: str
    source_action: str
    module: str

class RequirementsDocument(BaseModel):
    requirements: List[str]  # Formatted requirement strings
    metadata: Dict[str, Any]

class WriteRequirementsRequest(BaseModel):
    """Request to write requirements from use cases"""
    use_cases: List[UseCase]

class WriteRequirementsResponse(BaseModel):
    """Response from requirements writing"""
    intent: str = "draft_requirements"
    payload: List[str]  # Formatted requirements

# Coordinator Schemas
class GenerationRequest(BaseModel):
    """Request to start requirements generation"""
    repository_path: Optional[str] = None
    output_format: Optional[str] = "markdown"
    include_acceptance_criteria: bool = True

class GenerationResponse(BaseModel):
    """Response from requirements generation"""
    intent: str = "generation_complete"
    payload: Dict[str, Any]
    summary: Dict[str, int]
    output_files: List[str]

# Error Schemas
class ProcessingError(BaseModel):
    """Error during processing"""
    error_type: str
    message: str
    agent: str
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None

class ValidationError(BaseModel):
    """Validation error"""
    field: str
    message: str
    value: Any

# Agent Communication Schemas
class AgentCapabilities(BaseModel):
    """Agent capabilities description"""
    agent_name: str
    supported_intents: List[str]
    input_schemas: Dict[str, str]
    output_schemas: Dict[str, str]
    description: str

class AgentStatus(BaseModel):
    """Agent status information"""
    agent_name: str
    status: str  # "idle", "processing", "error"
    current_task: Optional[str] = None
    last_activity: datetime
    performance_metrics: Optional[Dict[str, float]] = None
