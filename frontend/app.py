import streamlit as st

st.set_page_config(page_title="Quiz", page_icon="?")

pg = st.navigation(
    [
        st.Page("quiz.py", title="Quiz", default=True),
        st.Page("saved_quiz.py", title="Mina sparade quiz"),
    ]
)
pg.run()
