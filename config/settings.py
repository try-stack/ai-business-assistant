"""
Configuration file for project settings and constants.
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
CONFIG_DIR = PROJECT_ROOT / "config"

# Default model configurations
DEFAULT_MODELS = {
    "chat": "gpt-3.5-turbo",
    "embedding": "text-embedding-ada-002",
    "sentiment": "gpt-3.5-turbo"
}

# API rate limits
RATE_LIMITS = {
    "requests_per_minute": 60,
    "tokens_per_minute": 10000
}

# Knowledge base settings
KNOWLEDGE_BASE = {
    "max_results": 5,
    "similarity_threshold": 0.7,
    "chunk_size": 500,
    "chunk_overlap": 50
}

# Conversation settings
CONVERSATION = {
    "max_history_length": 20,
    "session_timeout_hours": 24,
    "auto_save": True
}

# Ensure directories exist
for directory in [DATA_DIR, LOGS_DIR, CONFIG_DIR]:
    directory.mkdir(exist_ok=True)