# --- Imports ---
import os
import uuid
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st

# --- Configuration & Constants ---
# Base URL for API
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Images are stored in the assets/ folder next to this file
ASSETS = Path(__file__).parent / "assets"

st.set_page_config(
    page_title="Musikquiz",
    page_icon=str(ASSETS / "icon.png"),
    layout="centered",
)


# --- API & Session Helpers ---
# ---------- API ----------
@st.cache_data(ttl=300)
def load_filters():
    """Fetches available filter options (decades, genres, track counts) from the API."""
    r = requests.get(f"{API_URL}/filter", timeout=30)
    r.raise_for_status()
    return r.json()


def fetch_tracks(count: int, decades: list[int], genres: list[str]) -> list[dict]:
    """Random selection of songs from the API - empty list if nothing matches."""
    params = {"count": count, "decades": decades, "genres": genres}
    r = requests.get(f"{API_URL}/tracks", params=params, timeout=30)
    if r.status_code == 404:
        return []
    r.raise_for_status()
    return r.json()


def fetch_followups(tracks: list[dict]) -> list[dict]:
    """Requests AI-generated follow-up questions for the selected tracks."""
    r = requests.post(f"{API_URL}/generated_quiz", json=tracks, timeout=120)
    if not r.ok:
        st.error(f"{r.status_code}: {r.text}")
        st.stop()
    return r.json()


# save quiz
def save_current_quiz(name, tracks, followups, decades, genres):
    """Stores the active quiz configuration and questions in Streamlit session state."""
    saved = st.session_state.setdefault("saved_quizzes", [])
    saved.append(
        {
            "id": uuid.uuid4().hex,
            "name": name,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "decades": decades,
            "genres": genres,
            "tracks": tracks,
            "followups": followups,
        }
    )


# --- UI Components ---
# ---------- UI-delar ----------


def how_to_play():
    """Renders an expandable instructions box explaining the quiz rules."""
    with st.expander("Så spelar ni", icon=":material/help:"):
        st.markdown("""
1. **Utse en quizledare.** Ledaren sköter appen, och bara ledaren får se skärmen.
2. **Alla andra** tar fram papper och penna eller mobilen.
3. **Lyssna.** Ledaren spelar låten.
4. **Skriv ner** låtens namn och artisten eller gruppen.
5. **Bonusfråga.** Ledaren läser frågan och svarsalternativen, och ni skriver ert svar.
6. **Rätta** efter sista låten. Ledaren läser upp facit.
7. **Spara quiz** för att återanvända det.   

            **Poäng:** 1 för rätt låt, 1 för rätt artist/grupp och 1 för rätt bonussvar.
            Flest poäng vinner!
        """)


def logo():
    """Displays the application logo in the Streamlit sidebar/header."""
    st.logo(str(ASSETS / "logo.png"), icon_image=str(ASSETS / "icon.png"), size="large")


def header(path):
    """Renders the full-width header banner image."""
    st.image(str(path), width="stretch")


def filter_form():
    """Filters in a form so the app doesn't rerun on every selection."""
    filters = load_filters()

    with st.form("filters", border=True):
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            decades = st.multiselect("Årtionde", options=filters["decades"], placeholder="Alla")
        with col2:
            genres = st.multiselect("Genre", options=filters["genres"], placeholder="Alla")
        with col3:
            count = st.selectbox("Antal låtar", options=filters["count"])

        submitted = st.form_submit_button("Skapa quiz", icon=":material/graphic_eq:", type="primary", width="stretch")

    return submitted, count, decades, genres


def artists_str(track: dict) -> str:
    """Formats a track's artist list into a comma-separated string."""
    artists = track.get("artist_list", "")
    return ", ".join(artists) if isinstance(artists, list) else str(artists)


def question_card(i: int, track: dict, followup: dict):
    """Renders a single quiz question card with Spotify player, bonus question, and answer key."""
    with st.container(border=False):
        st.subheader(f"Fråga {i}", anchor=False)
        st.markdown(":violet[**Vad heter låten och vem framför den?**]")
        st.iframe(track["spotify_url"], height=152)

        # Follow-up question
        st.markdown(":violet[**Bonusfråga**]")
        st.markdown(f"**{followup['question']}**")

        options = followup.get("options") or []
        for letter, op in zip("ABCDEFGH", options):
            st.markdown(f":violet[**{letter}**]   {op}")

        with st.expander("Visa rätt svar"):
            st.markdown(f"**Bonusfråga:** {followup['correct_answer']}")
        st.divider()


# --- Dialogs ---
# ---------- Save quiz ----------


@st.dialog("Spara quiz")
def save_dialog(tracks, followups, decades, genres):
    """Modal dialog prompting the user to name and save the current quiz."""
    name = st.text_input("Namnge ditt quiz", placeholder="t.ex Fredagsquiz 80-tal", max_chars=60)
    if st.button("Spara", type="primary", icon=":material/bookmark:", width="stretch"):
        if not name.strip():
            st.error("Ge quizet ett namn.")
            return
        save_current_quiz(name.strip(), tracks, followups, decades, genres)
        st.session_state["quiz_saved"] = True
        st.rerun()  # Closes down the dialog and updates the button


# --- Main View & Entrypoint ---
# ---------- Main ----------


def display_quiz():
    """Orchestrates the main quiz page layout, data fetching, and question rendering."""
    header(ASSETS / "header.png")
    logo()
    how_to_play()
    submitted, count, decades, genres = filter_form()

    if submitted:
        with st.spinner("Mixar ihop ditt quiz …"):
            tracks = fetch_tracks(count, decades, genres)
            if not tracks:
                st.session_state.pop("tracks", None)
                st.session_state.pop("followups", None)
                st.session_state.pop("quiz_filters", None)
                st.warning("Tyst på dansgolvet… testa andra filter.")
            else:
                st.session_state["tracks"] = tracks
                st.session_state["followups"] = fetch_followups(tracks)
                st.session_state["quiz_filters"] = {"decades": decades, "genres": genres}
                st.session_state["quiz_saved"] = False

    if "tracks" in st.session_state and "followups" in st.session_state:
        tracks = st.session_state["tracks"]
        followups = st.session_state["followups"]

        st.space("medium")

        already_saved = st.session_state.get("quiz_saved", False)
        if st.button(
            "Sparat" if already_saved else "Spara quiz",
            icon=":material/check:" if already_saved else ":material/bookmark:",
            disabled=already_saved,
        ):
            f = st.session_state.get("quiz_filters", {})
            save_dialog(tracks, followups, f.get("decades", []), f.get("genres", []))

        for i, (t, f) in enumerate(zip(tracks, followups), start=1):
            question_card(
                i,
                t,
                f,
            )


if __name__ == "__main__":
    display_quiz()
