# Secure Data Analyst Agent

Ask questions about sales data in natural language. The agent writes SQL, checks it, runs it on MySQL and explains the result.

## Architecture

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
Python, MySQL, Groq, sqlglot, LangGraph, FastAPI, Streamlit

## Security
- Read-only database user
- Only a single `SELECT` query on allowed tables
- Secrets stored in `.env`
- Basic protection, intended for sample data

## Setup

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

2. Install the libraries:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file:

```
DB_HOST=localhost
DB_USER=analyst_reader
DB_PASSWORD=your_password
DB_NAME=analyst_db
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
```

4. Start the API:

```bash
python -m uvicorn main:app --app-dir app
```

5. Start the UI in a second terminal:

```bash
python -m streamlit run ui/app.py
```

## Example
**Question:** What is the total sales for Electronics?  
**Answer:** 1400.00

## Tests
The tests check that the security check blocks unsafe queries.

```bash
pip install pytest
python -m pytest
```