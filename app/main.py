from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from app.nlp_to_sql import convert_question_to_sql
from app.database import execute_sql_safely, get_stats

app = FastAPI(title="EdTech AI Backend", description="AI-powered NLP to SQL backend")

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    sql: str
    result: List[Dict[str, Any]]
    execution_time: float

@app.post("/query", response_model=QueryResponse)
def query_endpoint(request: QueryRequest):
    try:
        # Convert NLP to SQL
        sql, params = convert_question_to_sql(request.question)
        
        # Execute safely
        result, execution_time = execute_sql_safely(sql, params)
        
        return QueryResponse(
            sql=sql,
            result=result,
            execution_time=execution_time
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/stats")
def stats_endpoint():
    try:
        return get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")