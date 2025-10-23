"""
AI Agent Service - Core conversational AI functionality with advanced LLM features.
"""

import asyncio
import json
from typing import List, Optional, Dict, Any
from openai import AsyncOpenAI
from src.models.schemas import ChatResponse, Message
from src.utils.config import settings
from src.utils.logger import setup_logger
from src.services.knowledge_service import KnowledgeService

logger = setup_logger(__name__)

class AgentService:
    """Advanced AI agent service with LLM-powered features."""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.MODEL_NAME
        self.temperature = settings.TEMPERATURE
        self.max_context_length = settings.MAX_CONTEXT_LENGTH
        self.knowledge_service = KnowledgeService()
        
        # Advanced LLM features
        self.function_calls_enabled = True
        self.rag_enabled = True  # Retrieval Augmented Generation
    
    async def process_message(
        self, 
        message: str, 
        session_id: Optional[str] = None,
        history: List[Message] = None
    ) -> ChatResponse:
        """
        Process a user message and generate an AI response using advanced LLM techniques.
        
        Args:
            message: User's message
            session_id: Optional session identifier
            history: Conversation history
            
        Returns:
            ChatResponse with AI-generated reply
        """
        try:
            # Step 1: Analyze intent and determine approach
            intent = await self._analyze_intent_llm(message)
            logger.info(f"Detected intent: {intent}")
            
            # Step 2: Retrieve relevant knowledge if RAG is enabled
            context_knowledge = []
            if self.rag_enabled:
                context_knowledge = await self.knowledge_service.search_knowledge(message, n_results=3)
            
            # Step 3: Build enhanced conversation context
            messages = await self._build_enhanced_context(message, history or [], context_knowledge, intent)
            
            # Step 4: Generate response with function calling if enabled
            if self.function_calls_enabled and intent in ["technical_support", "information_request"]:
                response = await self._generate_with_functions(messages)
            else:
                response = await self._generate_standard_response(messages)
            
            ai_message = response.choices[0].message.content
            
            # Step 5: Post-process response for better formatting
            ai_message = await self._post_process_response(ai_message, intent)
            
            return ChatResponse(
                message=ai_message,
                session_id=session_id,
                intent=intent,
                confidence=0.85  # Could be calculated based on model confidence
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return await self._generate_fallback_response(message, session_id)
    
    async def _build_enhanced_context(
        self, 
        current_message: str, 
        history: List[Message], 
        knowledge: List[Dict], 
        intent: str
    ) -> List[dict]:
        """Build enhanced conversation context with RAG and intent-aware prompting."""
        
        # Dynamic system prompt based on intent
        system_prompts = {
            "technical_support": """You are an expert technical support AI agent specializing in troubleshooting and problem-solving. 
            Use the provided knowledge base information to give accurate, step-by-step solutions. 
            Always ask clarifying questions if needed and provide multiple solution approaches when possible.""",
            
            "billing_support": """You are a professional billing and financial support AI agent. 
            Handle payment, refund, and subscription inquiries with empathy and accuracy. 
            Always verify information before making changes and explain policies clearly.""",
            
            "information_request": """You are a knowledgeable information specialist AI agent. 
            Provide comprehensive, accurate answers using the available knowledge base. 
            Structure your responses clearly with bullet points or numbered lists when appropriate.""",
            
            "general_inquiry": """You are a helpful and friendly customer service AI agent. 
            Assist customers with various inquiries while maintaining a professional yet approachable tone. 
            Use the knowledge base to provide accurate information and escalate complex issues when needed."""
        }
        
        system_prompt = system_prompts.get(intent, system_prompts["general_inquiry"])
        
        # Add knowledge base context if available
        if knowledge:
            kb_context = "\n\nKnowledge Base Information:\n"
            for i, kb_item in enumerate(knowledge[:3], 1):
                kb_context += f"{i}. {kb_item['content']}\n"
            system_prompt += kb_context
        
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history with better context management
        relevant_history = self._filter_relevant_history(history, current_message, intent)
        for msg in relevant_history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Add current message
        messages.append({"role": "user", "content": current_message})
        
        return messages
    
    async def _analyze_intent_llm(self, message: str) -> str:
        """Analyze user intent using LLM for more accurate classification."""
        try:
            intent_prompt = f"""
            Analyze the following customer message and classify it into one of these categories:
            - technical_support: Issues, problems, bugs, errors, troubleshooting
            - billing_support: Payments, refunds, subscriptions, pricing, cancellations
            - information_request: Questions about features, how-to, general information
            - gratitude: Thank you messages, appreciation
            - complaint: Dissatisfaction, negative feedback
            - general_inquiry: Everything else
            
            Message: "{message}"
            
            Respond with only the category name.
            """
            
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": intent_prompt}],
                temperature=0.1,
                max_tokens=50
            )
            
            intent = response.choices[0].message.content.strip().lower()
            
            # Validate intent
            valid_intents = ["technical_support", "billing_support", "information_request", 
                           "gratitude", "complaint", "general_inquiry"]
            
            return intent if intent in valid_intents else "general_inquiry"
            
        except Exception as e:
            logger.warning(f"LLM intent analysis failed, using fallback: {e}")
            return self._analyze_intent_fallback(message)
    
    def _analyze_intent_fallback(self, message: str) -> str:
        """Fallback intent analysis using keywords."""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["problem", "issue", "broken", "error", "bug", "not working"]):
            return "technical_support"
        elif any(word in message_lower for word in ["refund", "return", "cancel", "money", "billing", "payment"]):
            return "billing_support"
        elif any(word in message_lower for word in ["how", "what", "when", "where", "info", "explain"]):
            return "information_request"
        elif any(word in message_lower for word in ["thank", "thanks", "appreciate", "great", "excellent"]):
            return "gratitude"
        elif any(word in message_lower for word in ["bad", "terrible", "awful", "disappointed", "angry"]):
            return "complaint"
        else:
            return "general_inquiry"
    
    async def _generate_with_functions(self, messages: List[dict]):
        """Generate response with function calling capabilities."""
        functions = [
            {
                "name": "search_knowledge_base",
                "description": "Search the knowledge base for specific information",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query for the knowledge base"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "escalate_to_human",
                "description": "Escalate the conversation to a human agent",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "reason": {
                            "type": "string", 
                            "description": "Reason for escalation"
                        }
                    },
                    "required": ["reason"]
                }
            }
        ]
        
        return await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=800,
            functions=functions,
            function_call="auto"
        )
    
    async def _generate_standard_response(self, messages: List[dict]):
        """Generate standard response without function calling."""
        return await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=800
        )
    
    async def _post_process_response(self, response: str, intent: str) -> str:
        """Post-process the response for better formatting and tone."""
        try:
            # Add intent-specific formatting
            if intent == "technical_support":
                if "step" not in response.lower() and len(response) > 100:
                    # Add structure to technical responses
                    structure_prompt = f"""
                    Please reformat this technical support response to be more structured and helpful:
                    
                    "{response}"
                    
                    Make it more organized with clear steps or sections where appropriate.
                    """
                    
                    structured_response = await self.client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": structure_prompt}],
                        temperature=0.3,
                        max_tokens=600
                    )
                    
                    return structured_response.choices[0].message.content
            
            return response
            
        except Exception as e:
            logger.warning(f"Post-processing failed: {e}")
            return response
    
    def _filter_relevant_history(self, history: List[Message], current_message: str, intent: str) -> List[Message]:
        """Filter conversation history to keep only relevant messages."""
        if not history:
            return []
        
        # Keep last 8 messages for context
        recent_history = history[-8:]
        
        # For technical support, prioritize messages about similar issues
        if intent == "technical_support":
            tech_keywords = ["problem", "issue", "error", "bug", "fix", "solution"]
            relevant_messages = []
            
            for msg in recent_history:
                if any(keyword in msg.content.lower() for keyword in tech_keywords):
                    relevant_messages.append(msg)
            
            # If we found relevant technical messages, use them; otherwise use recent history
            if relevant_messages:
                return relevant_messages[-6:]  # Keep last 6 relevant messages
        
        return recent_history
    
    async def _generate_fallback_response(self, message: str, session_id: Optional[str]) -> ChatResponse:
        """Generate a fallback response when main processing fails."""
        fallback_responses = [
            "I apologize, but I'm experiencing some technical difficulties right now. Could you please try rephrasing your question?",
            "I'm having trouble processing your request at the moment. Let me try to help you in a different way - could you provide more details about what you need assistance with?",
            "There seems to be a temporary issue with my systems. While I work on that, is there something specific I can help you with using my basic capabilities?"
        ]
        
        # Simple intent detection for fallback
        intent = self._analyze_intent_fallback(message)
        
        return ChatResponse(
            message=fallback_responses[0],  # Use first fallback for consistency
            session_id=session_id,
            intent=intent,
            confidence=0.3
        )