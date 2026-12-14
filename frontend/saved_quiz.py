import streamlit as st
from pathlib import Path
from quiz import logo, header, question_card


ASSETS = Path(__file__).parent / "assets"

def quiz_title(q: dict) -> str:
    decades = ", ".join(f"{d}-tal" for d in q["decades"]) or "Alla årtionden"
    genres = ", ".join(q["genres"]) or "Alla genrer"
    return f"{q['name']} · {len(q['tracks'])} låtar · {decades} · {genres}"


def page():
    header(ASSETS / "saved.png")
    logo()

    saved = st.session_state.get("saved_quizzes", [])
    if not saved:
        st.info("Du har inga sparade quiz än. Skapa ett på Quiz-sidan och tryck på Spara quiz.")
        return

    for q in reversed(saved): # newest quiz first
        with st.expander(quiz_title(q)):
            for i, (t, f) in enumerate(zip(q["tracks"], q["followups"]), start=1):
                question_card(i, t, f)
                
            if st.button("Radera quiz", key=f"del_{q['id']}", icon=":material/delete:"):
                st.session_state["saved_quizzes"] = [
                    x for x in saved if x["id"] != q["id"]
                ]
                st.rerun()

if __name__ == "__main__":
    page()
