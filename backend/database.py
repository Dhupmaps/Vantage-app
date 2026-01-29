import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase

_DOTENV_PATH = Path(__file__).with_name(".env")
# Always try to load backend/.env regardless of working directory.
load_dotenv(dotenv_path=_DOTENV_PATH, override=False)

def get_db():
    """
    Returns a LangChain SQLDatabase.
    
    Uses SQLite by default for fast, reliable operation.
    MySQL can be enabled by setting USE_MYSQL=1 in .env (requires DB_* vars).
    """
    # Check if MySQL is explicitly enabled
    use_mysql = os.getenv("USE_MYSQL", "").lower() in ("1", "true", "yes")
    
    if use_mysql:
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASS")
        host = os.getenv("DB_HOST")
        port = os.getenv("DB_PORT", "3306")
        name = os.getenv("DB_NAME")
        
        # Allow connection even if password is empty (e.g. local root without password)
        if user and host and name:
            # Try MySQL connection with quick timeout
            try:
                uri = f"mysql+mysqlconnector://{user}:{password or ''}@{host}:{port}/{name}"
                db = SQLDatabase.from_uri(uri)
                # Quick test - fail fast if MySQL is not available
                db.run("SELECT 1")
                return db
            except Exception as e:
                print(f"MySQL connection failed: {e}")
                print("Falling back to SQLite...")
                # Continue to SQLite fallback below
    
    # Default: Use SQLite (fast, reliable, no external dependencies)
    sqlite_path = Path(__file__).parent / "vantage.db"
    sqlite_uri = f"sqlite:///{sqlite_path}"
    return SQLDatabase.from_uri(sqlite_uri)
