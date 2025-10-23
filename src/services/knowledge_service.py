"""
Knowledge Service - Manages the vector database for FAQ and documentation.
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from chromadb import PersistentClient
from chromadb.config import Settings as ChromaSettings
from src.utils.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class KnowledgeService:
    """Service for managing knowledge base using ChromaDB."""
    
    def __init__(self):
        # Ensure data directory exists
        os.makedirs(settings.VECTOR_DB_PATH, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = PersistentClient(
            path=settings.VECTOR_DB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection_name = "customer_service_kb"
        try:
            self.collection = self.client.get_collection(self.collection_name)
        except ValueError:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Customer service knowledge base"}
            )
    
    async def add_knowledge(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add knowledge to the vector database."""
        try:
            # Generate a simple ID based on content hash
            doc_id = str(hash(content))
            
            # Add to collection
            self.collection.add(
                documents=[content],
                ids=[doc_id],
                metadatas=[metadata or {}]
            )
            
            logger.info(f"Added knowledge document with ID: {doc_id}")
            
        except Exception as e:
            logger.error(f"Error adding knowledge: {e}")
            raise
    
    async def search_knowledge(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search the knowledge base for relevant information."""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # Format results
            formatted_results = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    formatted_results.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"][0] else {},
                        "distance": results["distances"][0][i] if results["distances"][0] else 0
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching knowledge: {e}")
            return []
    
    async def initialize_default_knowledge(self):
        """Initialize the knowledge base with default FAQ content."""
        default_faqs = [
            {
                "content": "To reset your password, go to the login page and click 'Forgot Password'. Enter your email address and follow the instructions sent to your email.",
                "metadata": {"category": "account", "topic": "password_reset"}
            },
            {
                "content": "Our support hours are Monday to Friday, 9 AM to 6 PM EST. You can also submit tickets 24/7 through our website.",
                "metadata": {"category": "support", "topic": "hours"}
            },
            {
                "content": "To cancel your subscription, go to Account Settings > Billing > Cancel Subscription. Your access will continue until the end of your billing period.",
                "metadata": {"category": "billing", "topic": "cancellation"}
            },
            {
                "content": "We offer a 30-day money-back guarantee for all new subscriptions. Contact support to request a refund within 30 days of your purchase.",
                "metadata": {"category": "billing", "topic": "refund"}
            },
            {
                "content": "If you're experiencing technical issues, try clearing your browser cache and cookies. If the problem persists, contact our technical support team.",
                "metadata": {"category": "technical", "topic": "troubleshooting"}
            }
        ]
        
        for faq in default_faqs:
            await self.add_knowledge(faq["content"], faq["metadata"])