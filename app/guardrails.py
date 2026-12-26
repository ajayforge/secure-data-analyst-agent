import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"sales"}

def is_safe(sql):
    try:
        statements = sqlglot.parse(sql, read="mysql")
    except sqlglot.errors.SqlglotError:
        return False

    if len(statements) != 1 or not isinstance(statements[0], exp.Select):
        return False

    tables = list(statements[0].find_all(exp.Table))
    return bool(tables) and all(
        t.name in ALLOWED_TABLES and t.db in ("", "analyst_db")
        for t in tables
    )

if __name__ == "__main__":
    print(is_safe("SELECT * FROM sales"))
    print(is_safe("DELETE FROM sales"))
    print(is_safe("SELECT * FROM users"))
    print(is_safe("SELECT * FROM sales; DROP TABLE sales"))