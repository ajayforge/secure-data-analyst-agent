import requests
import streamlit as st

st.title("Secure Data Analyst Agent")
question = st.text_input("Ask about your sales data")

if st.button("Ask") and question:
    try:
        r = requests.post(
            "http://127.0.0.1:8000/ask",
            json={"question": question},
            timeout=60,
        )
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        st.error(f"Request failed: {e}")
    else:
        if "error" in data:
            st.error(data["error"])
        else:
            st.success(data["answer"])
            with st.expander("Show SQL"):
                st.code(data["sql"], language="sql")
            st.subheader("Result")
            st.table(data["result"])