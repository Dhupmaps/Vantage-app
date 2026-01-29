from langchain_community.tools.sql_database.tool import (
    InfoSQLDatabaseTool,
    ListSQLDatabaseTool,
    QuerySQLDatabaseTool,
)
from .database import get_db

def get_sql_tools():
    """
    Returns SQL tools for agent use.
    """
    try:
        db = get_db()
        return [
            QuerySQLDatabaseTool(db=db),
            InfoSQLDatabaseTool(db=db),
            ListSQLDatabaseTool(db=db),
        ]
    except Exception as e:
        # If database connection fails completely, return empty tools list
        # Agent will still work but won't have SQL access
        print(f"Warning: Could not initialize SQL tools: {e}")
        return []
