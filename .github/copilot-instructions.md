# AI Customer Service Agent - Copilot Instructions

This project is a Python-based AI customer service agent using Large Language Models (LLMs).

## Project Structure
- **Backend**: FastAPI for REST API endpoints
- **AI/ML**: OpenAI GPT integration with LangChain
- **Database**: Vector database (ChromaDB) for knowledge base
- **Frontend**: Streamlit web interface for testing
- **Features**: FAQ handling, sentiment analysis, conversation management

## Key Technologies
- Python 3.8+
- FastAPI for web framework
- OpenAI API for LLM capabilities
- LangChain for AI workflow management
- ChromaDB for vector database
- Streamlit for web interface
- Pydantic for data validation

## Development Guidelines
- Follow async/await patterns for API endpoints
- Use proper error handling and logging
- Implement rate limiting for API calls
- Follow REST API best practices
- Use environment variables for sensitive data

## Folder Structure
- `src/`: Main source code
- `src/api/`: FastAPI endpoints
- `src/agents/`: AI agent implementations
- `src/models/`: Data models and schemas
- `src/services/`: Business logic services
- `src/utils/`: Utility functions
- `tests/`: Unit and integration tests
- `docs/`: Documentation
- `config/`: Configuration files