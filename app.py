import streamlit as st

from agent import ask_safe
from charts import make_chart

MAX_QUESTIONS = 20

st.set_page_config(page_title="IPL Data Analyst Agent", page_icon="🏏")
st.title("IPL Data Analyst Agent")
st.write("Ask a question about IPL matches in plain English.")

if "count" not in st.session_state:
    st.session_state.count = 0

question = st.text_input(
    "Your question", placeholder="Which team has won the most matches?"
)

if st.button("Ask") and question:
    if st.session_state.count >= MAX_QUESTIONS:
        st.warning("Question limit reached for this session.")
    else:
        st.session_state.count += 1
        with st.spinner("Thinking..."):
            out = ask_safe(question)

        if out["pii_found"]:
            st.info(
                "Personal details were detected and hidden before processing: "
                + ", ".join(out["pii_found"])
            )

        if out["status"] == "blocked":
            st.warning(out["reason"])
        elif out["status"] == "failed":
            st.error("Could not answer this question. Try rephrasing it.")
        else:
            st.subheader("Answer")
            st.dataframe(out["result"])
            path = make_chart(out["result"], out["question"], "chart_app.png")
            if path:
                st.image(path)