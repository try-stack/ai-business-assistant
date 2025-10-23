"""
Pydantic schemas for API requests and responses.
"""

from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime

class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    message: str
    session_id: Optional[str] = None
    sentiment: Optional[str] = None
    confidence: Optional[float] = None
    intent: Optional[str] = None

class Message(BaseModel):
    """Individual message in a conversation."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str

class ConversationResponse(BaseModel):
    """Response schema for conversation history."""
    session_id: str
    messages: List[Message]
    created_at: str
    updated_at: str

class KnowledgeRequest(BaseModel):
    """Request schema for adding knowledge."""
    content: str
    metadata: Optional[Dict[str, Any]] = None

class SentimentResponse(BaseModel):
    """Response schema for sentiment analysis."""
    sentiment: str  # 'positive', 'negative', 'neutral'
    confidence: float
    emotions: Optional[Dict[str, float]] = None

class TicketRequest(BaseModel):
    """Request schema for creating a support ticket."""
    title: str
    description: str
    priority: str = "medium"
    category: Optional[str] = None
    user_id: Optional[str] = None

class TicketResponse(BaseModel):
    """Response schema for support tickets."""
    ticket_id: str
    title: str
    description: str
    priority: str
    category: str
    status: str
    created_at: str
    updated_at: str