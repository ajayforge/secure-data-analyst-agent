# Secure Data Analyst Agent
Ask questions about sales data in natural language.

**Stack:** Python, MySQL, Groq, LangGraph, FastAPI, Streamlit

**Security:** read-only database user and a SELECT-only SQL check

## Flow
Question → LLM writes SQL → security check → MySQL → answer

## Run
1. Create the `analyst_db` database, `sales` table and read-only user
2. `pip install -r requirements.txt`
3. Add `.env` with DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, GROQ_API_KEY, GROQ_MODEL
4. `python -m uvicorn main:app --app-dir app`
5. `python -m streamlit run ui/app.py`