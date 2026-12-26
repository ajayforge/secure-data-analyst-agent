import sys
sys.path.append("app")

from guardrails import is_safe

def test_select_allowed():
    assert is_safe("SELECT * FROM sales")

def test_delete_blocked():
    assert not is_safe("DELETE FROM sales")

def test_other_table_blocked():
    assert not is_safe("SELECT * FROM users")

def test_two_statements_blocked():
    assert not is_safe("SELECT * FROM sales; DROP TABLE sales")