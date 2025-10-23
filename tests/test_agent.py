"""
Test cases for the AI Customer Service Agent.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch
from src.services.agent_service import AgentService
from src.services.sentiment_service import SentimentService
from src.services.conversation_service import ConversationService
from src.models.schemas import Message

class TestAgentService:
    """Test cases for AgentService."""
    
    @pytest.fixture
    def agent_service(self):
        return AgentService()
    
    @pytest.mark.asyncio
    async def test_analyze_intent(self, agent_service):
        """Test intent analysis functionality."""
        # Technical support intent
        tech_message = "I'm having trouble with login errors"
        intent = agent_service._analyze_intent(tech_message)
        assert intent == "technical_support"
        
        # Billing support intent
        billing_message = "I need a refund for my subscription"
        intent = agent_service._analyze_intent(billing_message)
        assert intent == "billing_support"
        
        # Information request intent
        info_message = "How do I reset my password?"
        intent = agent_service._analyze_intent(info_message)
        assert intent == "information_request"
    
    def test_build_context(self, agent_service):
        """Test conversation context building."""
        history = [
            Message(role="user", content="Hello", timestamp="2023-01-01T10:00:00"),
            Message(role="assistant", content="Hi there!", timestamp="2023-01-01T10:00:01")
        ]
        
        context = agent_service._build_context("How can you help?", history)
        
        # Check system message is first
        assert context[0]["role"] == "system"
        
        # Check history is included
        assert len(context) >= 3  # system + history + current message
        assert context[-1]["role"] == "user"
        assert context[-1]["content"] == "How can you help?"

class TestSentimentService:
    """Test cases for SentimentService."""
    
    @pytest.fixture
    def sentiment_service(self):
        return SentimentService()
    
    def test_simple_sentiment_analysis(self, sentiment_service):
        """Test simple sentiment analysis."""
        # Positive sentiment
        positive_result = sentiment_service._simple_sentiment_analysis("This is great!")
        assert positive_result.sentiment == "positive"
        assert positive_result.confidence > 0.5
        
        # Negative sentiment
        negative_result = sentiment_service._simple_sentiment_analysis("This is terrible!")
        assert negative_result.sentiment == "negative"
        assert negative_result.confidence > 0.5
        
        # Neutral sentiment
        neutral_result = sentiment_service._simple_sentiment_analysis("This is okay.")
        assert neutral_result.sentiment == "neutral"

class TestConversationService:
    """Test cases for ConversationService."""
    
    @pytest.fixture
    def conversation_service(self):
        return ConversationService()
    
    @pytest.mark.asyncio
    async def test_save_and_retrieve_message(self, conversation_service):
        """Test saving and retrieving messages."""
        session_id = "test_session"
        user_message = "Hello"
        agent_response = "Hi there!"
        
        # Save message
        await conversation_service.save_message(session_id, user_message, agent_response)
        
        # Retrieve history
        history = await conversation_service.get_conversation_history(session_id)
        
        assert len(history) == 2
        assert history[0].role == "user"
        assert history[0].content == user_message
        assert history[1].role == "assistant"
        assert history[1].content == agent_response

if __name__ == "__main__":
    pytest.main([__file__])