import sqlite3
import time
import os
from typing import Tuple, List, Any

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'db', 'database.db')

def get_connection():
    return sqlite3.connect(DB_PATH)

def execute_sql_safely(query: str, params: List[str] = None) -> Tuple[List[Any], float]:
    """Executes a SQL query safely, ensuring it's a SELECT, and returns results + execution time."""
    if not query.strip().upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed.")
    
    start_time = time.time()
    
    try:
        with get_connection() as conn:
            # Setting read-only mode in SQLite (if possible, or just relying on SELECT check)
            # We already have a strict SELECT check above, but we can also use sqlite3 isolation.
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Fetch column names
            columns = [col[0] for col in cursor.description]
            # Fetch results as dictionaries
            results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    except sqlite3.Error as e:
        raise ValueError(f"Database error: {e}")
        
    execution_time = time.time() - start_time
    
    # Log the query for analytics
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO query_logs (query_text, execution_time_ms) VALUES (?, ?)",
                (query, execution_time * 1000)
            )
            conn.commit()
    except sqlite3.Error:
        pass # Silently fail analytics logging if it errors
        
    return results, execution_time

def get_stats() -> dict:
    """Retrieves analytics stats."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Total queries
        cursor.execute("SELECT COUNT(*) FROM query_logs")
        total_queries = cursor.fetchone()[0]
        
        # Slowest query
        cursor.execute("SELECT query_text, execution_time_ms FROM query_logs ORDER BY execution_time_ms DESC LIMIT 1")
        slowest_row = cursor.fetchone()
        slowest_query = {
            "query_text": slowest_row[0],
            "execution_time_ms": slowest_row[1]
        } if slowest_row else None
        
        # Common keywords (basic implementation)
        # Just extracting some keywords from the logs
        cursor.execute("SELECT query_text FROM query_logs")
        all_queries = [row[0].lower() for row in cursor.fetchall()]
        
        words = []
        for q in all_queries:
            for word in q.split():
                clean_word = "".join(c for c in word if c.isalnum())
                if len(clean_word) > 3 and clean_word not in ['select', 'from', 'where', 'join', 'and', 'like', 'count']:
                    words.append(clean_word)
        
        from collections import Counter
        common_keywords = [word for word, count in Counter(words).most_common(5)]
        
        return {
            "total_queries": total_queries,
            "common_keywords": common_keywords,
            "slowest_query": slowest_query
        }
