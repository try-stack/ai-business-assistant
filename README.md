# AI Customer Service Agent

A modern AI-powered customer service agent built with Python, FastAPI, and Large Language Models (LLMs).

## Features

- 🤖 **Intelligent Conversations**: Powered by OpenAI GPT models
- 📚 **Knowledge Base**: Vector database for FAQ and documentation
- 😊 **Sentiment Analysis**: Real-time emotion detection
- 🎫 **Ticket Management**: Automatic categorization and routing
- 🌐 **REST API**: FastAPI-based web service
- 📊 **Web Interface**: Streamlit dashboard for testing and monitoring

## Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Installation

1. Clone the repository and navigate to the project directory

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key and other settings
```

### Running the Application

#### Start the API server:
```bash
python -m src.main
```

#### Start the Streamlit interface:
```bash
streamlit run src/ui/app.py
```

## API Endpoints

- `POST /api/v1/chat`: Send a message to the AI agent
- `GET /api/v1/conversations`: List all conversations
- `POST /api/v1/knowledge`: Add knowledge to the vector database
- `GET /api/v1/sentiment/{message}`: Analyze message sentiment

## Project Structure

```
src/
├── agents/          # AI agent implementations
├── api/             # FastAPI endpoints
├── models/          # Data models and schemas
├── services/        # Business logic services
├── ui/              # Streamlit interface
├── utils/           # Utility functions
└── main.py          # Application entry point

tests/               # Unit and integration tests
config/              # Configuration files
docs/                # Documentation
data/                # Data storage (created automatically)
```

## Configuration

Key configuration options in `.env`:

- `OPENAI_API_KEY`: Your OpenAI API key
- `MODEL_NAME`: LLM model to use (default: gpt-3.5-turbo)
- `TEMPERATURE`: Response creativity (0.0-1.0)
- `MAX_CONTEXT_LENGTH`: Maximum conversation context

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.