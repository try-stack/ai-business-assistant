"""
Sentiment Service - Analyzes message sentiment and emotions.
"""

import asyncio
from typing import Dict, Any
from openai import AsyncOpenAI
from src.models.schemas import SentimentResponse
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class SentimentService:
    """Service for analyzing message sentiment."""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def analyze_sentiment(self, message: str) -> SentimentResponse:
        """
        Analyze the sentiment of a message using OpenAI.
        
        Args:
            message: Text message to analyze
            
        Returns:
            SentimentResponse with sentiment analysis results
        """
        try:
            # Use OpenAI to analyze sentiment
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system", 
                        "content": """You are a sentiment analysis expert. Analyze the sentiment of the given text and respond with a JSON object containing:
                        - sentiment: one of "positive", "negative", or "neutral"
                        - confidence: a float between 0 and 1
                        - emotions: an object with emotion names as keys and confidence scores as values
                        
                        Example response:
                        {
                            "sentiment": "positive",
                            "confidence": 0.85,
                            "emotions": {
                                "joy": 0.7,
                                "satisfaction": 0.6,
                                "gratitude": 0.5
                            }
                        }"""
                    },
                    {"role": "user", "content": f"Analyze this message: {message}"}
                ],
                temperature=0.1,
                max_tokens=200
            )
            
            # Parse the JSON response
            import json
            result = json.loads(response.choices[0].message.content)
            
            return SentimentResponse(
                sentiment=result.get("sentiment", "neutral"),
                confidence=result.get("confidence", 0.5),
                emotions=result.get("emotions", {})
            )
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            # Fallback to simple keyword-based analysis
            return self._simple_sentiment_analysis(message)
    
    def _simple_sentiment_analysis(self, message: str) -> SentimentResponse:
        """Simple keyword-based sentiment analysis as fallback."""
        message_lower = message.lower()
        
        positive_words = ["good", "great", "excellent", "happy", "satisfied", "love", "perfect", "amazing", "wonderful"]
        negative_words = ["bad", "terrible", "awful", "hate", "disappointed", "frustrated", "angry", "horrible", "worst"]
        
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
            confidence = min(0.8, 0.5 + (positive_count * 0.1))
            emotions = {"satisfaction": confidence, "positivity": confidence * 0.8}
        elif negative_count > positive_count:
            sentiment = "negative"
            confidence = min(0.8, 0.5 + (negative_count * 0.1))
            emotions = {"frustration": confidence, "dissatisfaction": confidence * 0.8}
        else:
            sentiment = "neutral"
            confidence = 0.6
            emotions = {"neutral": 0.6}
        
        return SentimentResponse(
            sentiment=sentiment,
            confidence=confidence,
            emotions=emotions
        )