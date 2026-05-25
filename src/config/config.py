import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    BASE_DIR = Path(__file__).resolve().parent.parent.parent

    # --- API KEYS ---
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY") 

    # MODEL CONFIGURATION 
    LLM_MODEL = "gemini-2.5-flash-lite"
    TEMPERATURE = 0.5
    
    # QDRANT CONFIGURATION
    QDRANT_URL = os.getenv("QDRANT_URL")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    TECHNICAL_SKILL_COLLECTION_NAME = "Technical skill"
    ADDITIONAL_SKILL_COLLECTION_NAME = "Additional skill"
    EMBEDDING_MODEL = "BAAI/bge-m3"
    SPARSE_EMBEDDING_MODEL = "Qdrant/BM25"

config = Config()