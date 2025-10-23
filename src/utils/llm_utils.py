"""
Advanced LLM utilities for the AI Customer Service Agent.
"""

import asyncio
import json
from typing import List, Dict, Any, Optional, Union
from openai import AsyncOpenAI
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class LLMUtils:
    """Utility class for advanced LLM operations."""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def summarize_conversation(self, messages: List[Dict[str, str]]) -> str:
        """Generate a summary of a conversation."""
        try:
            conversation_text = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in messages if msg['role'] in ['user', 'assistant']
            ])
            
            summary_prompt = f"""
            Please provide a concise summary of this customer service conversation:
            
            {conversation_text}
            
            Include:
            - Main issue or request
            - Resolution provided
            - Current status
            - Any follow-up needed
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": summary_prompt}],
                temperature=0.3,
                max_tokens=300
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Conversation summary failed: {e}")
            return "Unable to generate conversation summary."
    
    async def generate_follow_up_questions(self, user_message: str, context: str = "") -> List[str]:
        """Generate relevant follow-up questions based on user input."""
        try:
            prompt = f"""
            Based on this customer message: "{user_message}"
            {f"Context: {context}" if context else ""}
            
            Generate 3 relevant follow-up questions that a customer service agent might ask to better help the customer.
            
            Return as a JSON array of strings.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=200
            )
            
            questions = json.loads(response.choices[0].message.content)
            return questions if isinstance(questions, list) else []
            
        except Exception as e:
            logger.error(f"Follow-up question generation failed: {e}")
            return []
    
    async def extract_key_information(self, text: str) -> Dict[str, Any]:
        """Extract key information from customer messages."""
        try:
            extraction_prompt = f"""
            Extract key information from this customer message:
            "{text}"
            
            Return a JSON object with:
            - "entities": List of important entities (names, products, dates, etc.)
            - "sentiment": Overall sentiment (positive/negative/neutral)
            - "urgency": Urgency level (low/medium/high)
            - "category": Main category (technical/billing/general/complaint)
            - "keywords": List of important keywords
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": extraction_prompt}],
                temperature=0.1,
                max_tokens=300
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Information extraction failed: {e}")
            return {
                "entities": [],
                "sentiment": "neutral",
                "urgency": "medium", 
                "category": "general",
                "keywords": []
            }
    
    async def generate_response_variations(self, base_response: str, count: int = 3) -> List[str]:
        """Generate multiple variations of a response."""
        try:
            variation_prompt = f"""
            Generate {count} different variations of this customer service response, 
            maintaining the same helpful tone and information:
            
            "{base_response}"
            
            Make each variation unique in phrasing while keeping the core message.
            Return as a JSON array of strings.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": variation_prompt}],
                temperature=0.7,
                max_tokens=500
            )
            
            variations = json.loads(response.choices[0].message.content)
            return variations if isinstance(variations, list) else [base_response]
            
        except Exception as e:
            logger.error(f"Response variation generation failed: {e}")
            return [base_response]
    
    async def check_response_quality(self, user_message: str, ai_response: str) -> Dict[str, Any]:
        """Evaluate the quality of an AI response."""
        try:
            quality_prompt = f"""
            Evaluate this AI customer service response:
            
            User Message: "{user_message}"
            AI Response: "{ai_response}"
            
            Rate the response on:
            - Relevance (1-10): How well does it address the user's question?
            - Helpfulness (1-10): How helpful is the response?
            - Tone (1-10): Is the tone appropriate and professional?
            - Completeness (1-10): Does it fully answer the question?
            
            Also provide:
            - "overall_score": Average of all ratings
            - "suggestions": List of improvement suggestions
            
            Return as JSON.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": quality_prompt}],
                temperature=0.2,
                max_tokens=400
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Response quality check failed: {e}")
            return {
                "relevance": 7,
                "helpfulness": 7,
                "tone": 8,
                "completeness": 7,
                "overall_score": 7.25,
                "suggestions": ["Unable to evaluate response quality"]
            }
    
    async def generate_knowledge_base_entry(self, conversation: List[Dict[str, str]]) -> Dict[str, str]:
        """Generate a knowledge base entry from a resolved conversation."""
        try:
            kb_prompt = f"""
            Based on this resolved customer service conversation, generate a knowledge base entry:
            
            {json.dumps(conversation, indent=2)}
            
            Create:
            - "title": Clear, searchable title for the KB entry
            - "content": Detailed solution/information for future reference
            - "tags": List of relevant tags for categorization
            - "category": Main category (technical, billing, general, etc.)
            
            Return as JSON.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": kb_prompt}],
                temperature=0.4,
                max_tokens=600
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"KB entry generation failed: {e}")
            return {
                "title": "Generated from conversation",
                "content": "Unable to generate knowledge base entry",
                "tags": ["general"],
                "category": "general"
            }
    
    async def translate_message(self, message: str, target_language: str) -> str:
        """Translate a message to the target language."""
        try:
            translation_prompt = f"""
            Translate this customer service message to {target_language}:
            
            "{message}"
            
            Maintain the professional, helpful tone appropriate for customer service.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": translation_prompt}],
                temperature=0.3,
                max_tokens=300
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            return f"Translation to {target_language} unavailable."
    
    async def generate_escalation_summary(self, conversation: List[Dict[str, str]], reason: str) -> str:
        """Generate a summary for human agent escalation."""
        try:
            escalation_prompt = f"""
            Create a brief escalation summary for a human agent:
            
            Escalation Reason: {reason}
            
            Conversation History:
            {json.dumps(conversation[-6:], indent=2)}
            
            Include:
            - Customer's main issue
            - What has been tried so far
            - Why escalation is needed
            - Recommended next steps
            
            Keep it concise but informative.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": escalation_prompt}],
                temperature=0.3,
                max_tokens=400
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Escalation summary generation failed: {e}")
            return f"Escalation needed: {reason}. Please review conversation history."

# Global instance
llm_utils = LLMUtils()