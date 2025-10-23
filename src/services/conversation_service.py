"""
Conversation Service - Manages conversation history and sessions.
"""

import json
import os
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
from src.models.schemas import Message, ConversationResponse
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class ConversationService:
    """Service for managing conversation history."""
    
    def __init__(self):
        self.db_path = settings.CONVERSATION_DB_PATH
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Initialize conversations file if it doesn't exist
        if not os.path.exists(self.db_path):
            self._save_conversations({})
    
    async def save_message(self, session_id: str, user_message: str, agent_response: str):
        """Save a conversation message."""
        try:
            conversations = self._load_conversations()
            
            if session_id not in conversations:
                conversations[session_id] = {
                    "messages": [],
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
            
            # Add user message
            conversations[session_id]["messages"].append({
                "role": "user",
                "content": user_message,
                "timestamp": datetime.now().isoformat()
            })
            
            # Add agent response
            conversations[session_id]["messages"].append({
                "role": "assistant",
                "content": agent_response,
                "timestamp": datetime.now().isoformat()
            })
            
            # Update timestamp
            conversations[session_id]["updated_at"] = datetime.now().isoformat()
            
            self._save_conversations(conversations)
            logger.info(f"Saved conversation for session: {session_id}")
            
        except Exception as e:
            logger.error(f"Error saving conversation: {e}")
            raise
    
    async def get_conversation_history(self, session_id: str) -> List[Message]:
        """Get conversation history for a session."""
        try:
            conversations = self._load_conversations()
            
            if session_id not in conversations:
                return []
            
            messages = conversations[session_id]["messages"]
            return [Message(**msg) for msg in messages]
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    async def get_all_conversations(self) -> List[ConversationResponse]:
        """Get all conversation sessions."""
        try:
            conversations = self._load_conversations()
            
            result = []
            for session_id, data in conversations.items():
                messages = [Message(**msg) for msg in data["messages"]]
                result.append(ConversationResponse(
                    session_id=session_id,
                    messages=messages,
                    created_at=data["created_at"],
                    updated_at=data["updated_at"]
                ))
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting all conversations: {e}")
            return []
    
    def _load_conversations(self) -> Dict:
        """Load conversations from file."""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_conversations(self, conversations: Dict):
        """Save conversations to file."""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(conversations, f, indent=2, ensure_ascii=False)