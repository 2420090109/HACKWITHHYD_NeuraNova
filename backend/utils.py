import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

LLM_API_URL = os.getenv("LLM_API_URL", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "./faiss.index")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() in ("1","true","yes")

Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
