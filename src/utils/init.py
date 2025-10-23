"""
Initialization script for the AI Customer Service Agent.
"""

import asyncio
from src.services.knowledge_service import KnowledgeService
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

async def initialize_application():
    """Initialize the application with default data."""
    try:
        logger.info("Initializing AI Customer Service Agent...")
        
        # Initialize knowledge base
        knowledge_service = KnowledgeService()
        await knowledge_service.initialize_default_knowledge()
        
        logger.info("Application initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"Error during initialization: {e}")

def run_initialization():
    """Run the initialization process."""
    asyncio.run(initialize_application())

if __name__ == "__main__":
    run_initialization()