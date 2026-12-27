import os
import sqlite3
import sys
import time

sys.path.append("app")

import pandas as pd
import sqlglot
import streamlit as st
from sqlglot import exp

from llm import client, explain


def make_sql(question, columns):
    r = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        temperature=0,
        messages=[
            {"role": "system", "content": (
                "Write one SQLite SELECT query on a table named data "
                f"with columns {columns}. Double-quote column names. "
                "Return only SQL, no markdown. If the columns cannot "
                "answer the question, return only NOT_POSSIBLE."
            )},
            {"role": "user", "content": question},
        ],
    )
    sql = r.choices[0].message.content.strip()
    return sql.removeprefix("```sql").strip("`").strip()


def is_safe(sql):
    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except sqlglot.errors.SqlglotError:
        return False
    if len(statements) != 1 or not isinstance(statements[0], exp.Select):
        return False
    tables = list(statements[0].find_all(exp.Table))
    return bool(tables) and all(t.name == "data" and not t.db for t in tables)


def run_sql(df, sql):
    con = sqlite3.connect(":memory:")
    try:
        df.to_sql("data", con, index=False)
        start = time.time()
        con.set_progress_handler(lambda: time.time() - start > 5, 1000)
        cur = con.execute(sql)
        columns = [c[0] for c in cur.description]
        return pd.DataFrame(cur.fetchmany(100), columns=columns)
    finally:
        con.close()


st.title("Ask Your Data")
st.caption("Don't upload private data. Column names and results are sent to Groq.")
file = st.file_uploader("Upload a CSV", type="csv")

if file:
    try:
        df = pd.read_csv(file)
    except Exception:
        st.error("Couldn't read this CSV file.")
        st.stop()

    st.dataframe(df.head())
    question = st.text_input("Ask a question about your file", max_chars=200)

    if st.button("Ask") and question:
        try:
            sql = make_sql(question, list(df.columns))
            if sql == "NOT_POSSIBLE":
                st.warning("Your file doesn't have the data to answer that.")
            elif not is_safe(sql):
                st.error("That query isn't allowed. Try another question.")
            else:
                result = run_sql(df, sql)
                st.success(explain(question, result.head(20).to_dict("records")))
                st.dataframe(result)
                with st.expander("Show SQL"):
                    st.code(sql, language="sql")
        except Exception:
            st.error("Couldn't answer. Try rephrasing the question.")