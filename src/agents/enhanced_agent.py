"""
AI Agent initialization and enhanced capabilities.
"""

import asyncio
from typing import List, Dict, Any
from src.services.agent_service import AgentService
from src.services.knowledge_service import KnowledgeService
from src.services.sentiment_service import SentimentService
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class EnhancedAIAgent:
    """Enhanced AI Agent with knowledge base integration."""
    
    def __init__(self):
        self.agent_service = AgentService()
        self.knowledge_service = KnowledgeService()
        self.sentiment_service = SentimentService()
    
    async def initialize(self):
        """Initialize the agent with default knowledge."""
        try:
            await self.knowledge_service.initialize_default_knowledge()
            logger.info("AI Agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI Agent: {e}")
    
    async def process_enhanced_message(
        self, 
        message: str, 
        session_id: str = None,
        history: List = None
    ) -> Dict[str, Any]:
        """
        Process message with enhanced capabilities including knowledge search.
        
        Args:
            message: User message
            session_id: Session identifier
            history: Conversation history
            
        Returns:
            Enhanced response with sentiment and knowledge
        """
        try:
            # Search knowledge base for relevant information
            knowledge_results = await self.knowledge_service.search_knowledge(message, n_results=3)
            
            # Analyze sentiment
            sentiment_result = await self.sentiment_service.analyze_sentiment(message)
            
            # Enhance message with knowledge context
            enhanced_history = history or []
            if knowledge_results:
                knowledge_context = "Relevant information from knowledge base:\n"
                for i, result in enumerate(knowledge_results[:2]):  # Top 2 results
                    knowledge_context += f"{i+1}. {result['content']}\n"
                
                # Add knowledge as system message
                enhanced_history = [{
                    "role": "system",
                    "content": f"Use this relevant information to help answer the user's question:\n{knowledge_context}"
                }] + enhanced_history
            
            # Get AI response
            chat_response = await self.agent_service.process_message(
                message=message,
                session_id=session_id,
                history=enhanced_history
            )
            
            # Return enhanced response
            return {
                "message": chat_response.message,
                "session_id": session_id,
                "sentiment": sentiment_result.sentiment,
                "confidence": sentiment_result.confidence,
                "emotions": sentiment_result.emotions,
                "intent": chat_response.intent,
                "knowledge_used": len(knowledge_results) > 0,
                "knowledge_sources": [r.get("metadata", {}) for r in knowledge_results]
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced message processing: {e}")
            return {
                "message": "I apologize, but I'm experiencing technical difficulties. Please try again.",
                "session_id": session_id,
                "sentiment": "neutral",
                "confidence": 0.5,
                "intent": "error"
            }