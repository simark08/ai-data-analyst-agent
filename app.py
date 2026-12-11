import streamlit as st

from agent import ask
from charts import make_chart

st.set_page_config(page_title="IPL Data Analyst Agent", page_icon="🏏")
st.title("IPL Data Analyst Agent")
st.write("Ask a question about IPL matches in plain English.")

question = st.text_input(
    "Your question", placeholder="Which team has won the most matches?"
)

if st.button("Ask") and question:
    with st.spinner("Thinking..."):
        sql, result = ask(question)

    if result is None:
        st.error("Could not answer this question. Try rephrasing it.")
    else:
        st.subheader("SQL written by the AI")
        st.code(sql, language="sql")

        st.subheader("Answer")
        st.dataframe(result)

        path = make_chart(result, question, "chart_app.png")
        if path:
            st.image(path)