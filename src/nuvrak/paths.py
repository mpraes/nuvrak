from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
CACHE_DIR = PROJECT_ROOT / ".nuvrak"
INDEX_DB_PATH = CACHE_DIR / "index.db"
