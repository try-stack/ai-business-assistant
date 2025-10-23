"""
API routes for the AI Customer Service Agent.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from src.models.schemas import (
    ChatRequest, ChatResponse, ConversationResponse,
    KnowledgeRequest, SentimentResponse
)
from src.services.agent_service import AgentService
from src.services.knowledge_service import KnowledgeService
from src.services.conversation_service import ConversationService
from src.services.sentiment_service import SentimentService

router = APIRouter()

# Dependency to get services
async def get_agent_service() -> AgentService:
    return AgentService()

async def get_knowledge_service() -> KnowledgeService:
    return KnowledgeService()

async def get_conversation_service() -> ConversationService:
    return ConversationService()

async def get_sentiment_service() -> SentimentService:
    return SentimentService()

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    agent_service: AgentService = Depends(get_agent_service),
    conversation_service: ConversationService = Depends(get_conversation_service)
):
    """
    Send a message to the AI agent and get a response.
    """
    try:
        # Get conversation history if session_id provided
        history = []
        if request.session_id:
            history = await conversation_service.get_conversation_history(request.session_id)
        
        # Generate response using the agent
        response = await agent_service.process_message(
            message=request.message,
            session_id=request.session_id,
            history=history
        )
        
        # Save conversation
        if request.session_id:
            await conversation_service.save_message(
                session_id=request.session_id,
                user_message=request.message,
                agent_response=response.message
            )
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    session_id: Optional[str] = None,
    conversation_service: ConversationService = Depends(get_conversation_service)
):
    """
    Get conversation history.
    """
    try:
        if session_id:
            history = await conversation_service.get_conversation_history(session_id)
            return [ConversationResponse(
                session_id=session_id,
                messages=history,
                created_at="",
                updated_at=""
            )]
        else:
            return await conversation_service.get_all_conversations()
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/knowledge")
async def add_knowledge(
    request: KnowledgeRequest,
    knowledge_service: KnowledgeService = Depends(get_knowledge_service)
):
    """
    Add knowledge to the vector database.
    """
    try:
        await knowledge_service.add_knowledge(
            content=request.content,
            metadata=request.metadata
        )
        return {"message": "Knowledge added successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment/{message}", response_model=SentimentResponse)
async def analyze_sentiment(
    message: str,
    sentiment_service: SentimentService = Depends(get_sentiment_service)
):
    """
    Analyze the sentiment of a message.
    """
    try:
        result = await sentiment_service.analyze_sentiment(message)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/llm/extract-info")
async def extract_key_information(request: dict):
    """
    Extract key information from a message using LLM.
    """
    try:
        from src.utils.llm_utils import llm_utils
        message = request.get("message", "")
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        result = await llm_utils.extract_key_information(message)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/llm/follow-up-questions")
async def generate_follow_up_questions(request: dict):
    """
    Generate follow-up questions for better customer assistance.
    """
    try:
        from src.utils.llm_utils import llm_utils
        message = request.get("message", "")
        context = request.get("context", "")
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        questions = await llm_utils.generate_follow_up_questions(message, context)
        return {"follow_up_questions": questions}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/llm/summarize-conversation")
async def summarize_conversation(request: dict):
    """
    Generate a conversation summary.
    """
    try:
        from src.utils.llm_utils import llm_utils
        messages = request.get("messages", [])
        
        if not messages:
            raise HTTPException(status_code=400, detail="Messages are required")
        
        summary = await llm_utils.summarize_conversation(messages)
        return {"summary": summary}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/llm/quality-check")
async def check_response_quality(request: dict):
    """
    Evaluate the quality of an AI response.
    """
    try:
        from src.utils.llm_utils import llm_utils
        user_message = request.get("user_message", "")
        ai_response = request.get("ai_response", "")
        
        if not user_message or not ai_response:
            raise HTTPException(status_code=400, detail="Both user_message and ai_response are required")
        
        quality_scores = await llm_utils.check_response_quality(user_message, ai_response)
        return quality_scores
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))