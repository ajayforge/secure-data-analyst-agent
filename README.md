# Secure Data Analyst Agent

Ask questions about your data in natural language. The app writes SQL, checks it, runs it and explains the result.

## Live Demo
[Try the app](https://secure-data-analyst-agent-k4dhteif4fgk4ey5oamamj.streamlit.app/)

Upload a CSV file and ask questions about it.

**How it works:** the CSV is loaded into an in-memory SQLite database, the LLM writes SQL, only a single `SELECT` query is allowed, and the result is explained.

Do not upload private data. Column names and results are sent to Groq.

Run it locally (needs `GROQ_API_KEY` and `GROQ_MODEL` in `.env`):

```bash
pip install -r requirements.txt
python -m streamlit run upload_app.py
```

## Accuracy check
In a manual test of the CSV version, all 20 questions were answered correctly on a 15-row sample sales dataset.
The questions covered totals, averages, grouping, filtering and sorting.
This is a small, single-table test. Joins, ambiguous questions and large datasets were not tested.

## MySQL Version
This version runs locally with FastAPI, LangGraph and a read-only MySQL user.

```mermaid
flowchart TD
    A[User question] --> B[Streamlit UI]
    B --> C[FastAPI]
    C --> D[LangGraph agent]
    D --> E[LLM writes SQL]
    E --> F{Security check}
    F -- Fail: retry up to 2 times --> E
    F -- Pass --> G[(MySQL: read-only user)]
    F -- Still failing --> H[Error message]
    G --> I[LLM explains result]
    I --> J[Answer, SQL and table]
```

## Tech Stack
Python, Groq, sqlglot, Streamlit, pandas, SQLite, MySQL, LangGraph, FastAPI

## Security
- Only a single `SELECT` query on allowed tables
- Read-only database user (MySQL version)
- Secrets stored in `.env` or Streamlit Secrets
- Basic protection, intended for sample data

## MySQL Setup

1. Run in MySQL as an admin user:

```sql
CREATE DATABASE analyst_db;
USE analyst_db;
CREATE TABLE sales (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product VARCHAR(50),
  category VARCHAR(50),
  amount DECIMAL(10,2),
  sale_date DATE
);
INSERT INTO sales (product, category, amount, sale_date) VALUES
('Pen', 'Stationery', 20, '2026-12-01'),
('Book', 'Stationery', 150, '2026-12-02'),
('Mouse', 'Electronics', 500, '2026-12-03'),
('Keyboard', 'Electronics', 900, '2026-12-04');
CREATE USER 'analyst_reader'@'localhost' IDENTIFIED BY 'your_password';
GRANT SELECT ON analyst_db.sales TO 'analyst_reader'@'localhost';
```

2. Create a `.env` file:

```
DB_HOST=localhost
DB_USER=analyst_reader
DB_PASSWORD=your_password
DB_NAME=analyst_db
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
```

3. Start the API:

```bash
python -m uvicorn main:app --app-dir app
```

4. Start the UI in a second terminal:

```bash
python -m streamlit run ui/app.py
```

**Example:** "What is the total sales for Electronics?" gives 1400.00.

## Tests
The tests check the MySQL version's security check.

```bash
pip install pytest
python -m pytest
```
