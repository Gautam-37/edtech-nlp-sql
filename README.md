# EdTech AI Backend

This is an AI-powered backend service that converts natural language questions into SQL queries and returns answers from an EdTech database.

## Features
- **FastAPI Backend:** Exposes `/query` and `/stats` endpoints.
- **NLP-to-SQL:** Converts natural language questions into safe `SELECT` SQL queries using a rule-based engine.
- **Safe Execution:** Queries are strictly checked to ensure only `SELECT` operations are performed.
- **Analytics:** Tracks query execution metrics and identifies common keywords.
- **Docker & Kubernetes:** Ready for containerized deployment.

##Images
<img width="1820" height="863" alt="Screenshot 2026-05-28 130049" src="https://github.com/user-attachments/assets/5f85f97a-3a90-4368-a9b5-2c0014848b0f" />
<img width="1801" height="846" alt="Screenshot 2026-05-28 130151" src="https://github.com/user-attachments/assets/26c25e5c-6cea-4925-9b4a-6cedebb47308" />
<img width="1775" height="884" alt="Screenshot 2026-05-28 130225" src="https://github.com/user-attachments/assets/03949e9c-b7a2-49c8-9589-c72695f1697b" />
<img width="1778" height="676" alt="Screenshot 2026-05-28 130248" src="https://github.com/user-attachments/assets/e24454f1-68b8-4edd-a81a-a6f33699fa91" />

## Setup Instructions

### Local Environment
1. **Create a Virtual Environment (Optional but recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize Database**
   ```bash
   python db/seed_data.py
   ```

4. **Run the Server**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Run Tests**
   ```bash
   pytest tests/
   ```

### Docker
1. **Build the Image**
   ```bash
   docker build -t edtech-backend:latest .
   ```

2. **Run the Container**
   ```bash
   docker run -p 8000:8000 edtech-backend:latest
   ```

### Kubernetes
1. **Deploy to Minikube/K8s**
   Make sure the image is built in your local Minikube environment:
   ```bash
   kubectl apply -f k8s-pod.yaml
   ```

## API Examples

### POST `/query`
Converts a natural language question to SQL, executes it, and returns the result.

**Request:**
```json
{
    "question": "How many students enrolled in Python courses in 2024?"
}
```

**Response:**
```json
{
    "sql": "SELECT COUNT(DISTINCT students.id) AS student_count FROM students JOIN enrollments ON enrollments.student_id = students.id JOIN courses ON enrollments.course_id = courses.id WHERE LOWER(courses.name) LIKE ? AND strftime(\"%Y\", enrollments.enrolled_at) = ?",
    "result": [
        {
            "student_count": 3
        }
    ],
    "execution_time": 0.0012
}
```

### GET `/stats`
Retrieves analytics on executed queries.

**Response:**
```json
{
    "total_queries": 5,
    "common_keywords": ["python", "courses", "enrolled"],
    "slowest_query": {
        "query_text": "SELECT COUNT(DISTINCT students.id)...",
        "execution_time_ms": 1.2
    }
}
```

## NLP2SQL Approach Explanation
The current implementation uses a **Rule-Based** approach. 
We rely on Regular Expressions to map specific natural language patterns to predefined SQL templates. For example:
- `how many students enrolled in <course> courses in <year>` is matched to a template that performs a `COUNT(DISTINCT)` with a `LIKE` filter on the course name and `strftime` filter on the year.

### Limitations
- **Rigid Vocabulary:** The system expects questions to follow specific syntactic structures.
- **Limited Scope:** Only 4 distinct question patterns are supported out-of-the-box.
- **Extensibility:** Adding new query capabilities requires manually writing new Regex patterns and SQL templates.
- **Scalability:** If the schema grows, managing templates becomes unwieldy.
*(A potential future enhancement is integrating an LLM (e.g., OpenAI or Gemini API) for a more flexible, generalized parsing capability.)*
