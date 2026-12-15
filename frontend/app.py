# --- Imports ---
import streamlit as st

# --- Page Configuration ---
st.set_page_config(page_title="Quiz", page_icon="?")

# --- Navigation ---
pg = st.navigation(
    [
        st.Page("quiz.py", title="Quiz", default=True),
        st.Page("saved_quiz.py", title="Mina sparade quiz"),
    ]
)
pg.run()
