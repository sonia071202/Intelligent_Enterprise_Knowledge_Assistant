"""Configuration module for InsightScope / IEKA."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Gemini is the original provider. Gemini 1.5 Flash is retired; use a
# currently supported Flash model and allow a deployment override.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Legacy compatibility settings (not required by the Streamlit demo).
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
GPT4ALL_MODEL = os.getenv("GPT4ALL_MODEL", "orca-mini-3b-gguf2-q4_0.gguf")
GPT4ALL_MODEL_PATH = os.getenv("GPT4ALL_MODEL_PATH")

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "insightscope")

VECTOR_DB_TYPE = "faiss"
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", str(BASE_DIR / "vector_db"))
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)

DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
Path(VECTOR_DB_PATH).mkdir(parents=True, exist_ok=True)


class Config:
    """Backward-compatible config object used by legacy scripts/tests."""

    def __init__(self):
        self.openai_api_key = OPENAI_API_KEY
        self.llm_provider = LLM_PROVIDER
        self.gemini_model = GEMINI_MODEL
        self.gemini_api_key = GEMINI_API_KEY
        self.ollama_model = OLLAMA_MODEL
        self.ollama_base_url = OLLAMA_BASE_URL
        self.gpt4all_model = GPT4ALL_MODEL
        self.gpt4all_model_path = GPT4ALL_MODEL_PATH
        self.mongodb_uri = MONGODB_URI
        self.mongodb_db_name = MONGODB_DB_NAME
        self.vector_db_type = VECTOR_DB_TYPE
        self.vector_db_path = VECTOR_DB_PATH
        self.embedding_model = EMBEDDING_MODEL
        self.debug = DEBUG
        self.log_level = LOG_LEVEL
        self.llm_model = GEMINI_MODEL
