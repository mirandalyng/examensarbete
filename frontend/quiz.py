import os
from pathlib import Path

import requests
import streamlit as st

# Base URL for API
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Bilderna ligger i mappen assets/ bredvid den här filen
ASSETS = Path(__file__).parent / "assets"

st.set_page_config(
    page_title="Musikquiz",
    page_icon=str(ASSETS / "icon.png"),
    layout="centered",
)


# ---------- API ----------
@st.cache_data(ttl=300)
def load_filters():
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
    r = requests.post(f"{API_URL}/generated_quiz", json=tracks, timeout=120)
    if not r.ok:
        st.error(f"{r.status_code}: {r.text}")
        st.stop()
    return r.json()


# ---------- UI-delar ----------

def how_to_play():
    with st.expander("Så spelar ni", icon=":material/help:"):
        st.markdown("""
            1. **Utse en quizledare.** Ledaren sköter appen, och bara ledaren får se skärmen.
            2. **Alla andra** tar fram papper och penna eller mobilen.
            3. **Lyssna.** Ledaren spelar låten.
            4. **Skriv ner** låtens namn och artisten eller gruppen.
            5. **Bonusfråga.** Ledaren läser frågan och svarsalternativen, och ni skriver ert svar.
            6. **Rätta** efter sista låten. Ledaren läser upp facit.

            **Poäng:** 1 för rätt låt, 1 för rätt artist/grupp och 1 för rätt bonussvar.
            Flest poäng vinner!
        """)


def logo():
    st.logo(str(ASSETS / "logo.png"),
            icon_image=str(ASSETS / "icon.png"), size="large")


def header(path):
    st.image(str(path), width="stretch")


def filter_form():
    """Filters in a form so the app doesn't rerun on every selection."""
    filters = load_filters()

    with st.form("filters", border=True):
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            decades = st.multiselect(
                "Årtionde", options=filters["decades"], placeholder="Alla"
            )
        with col2:
            genres = st.multiselect(
                "Genre", options=filters["genres"], placeholder="Alla"
            )
        with col3:
            count = st.selectbox("Antal låtar", options=filters["count"])

        submitted = st.form_submit_button(
            "Skapa quiz", icon=":material/graphic_eq:", type="primary", width="stretch"
        )

    return submitted, count, decades, genres


def artists_str(track: dict) -> str:
    artists = track.get("artist_list", "")
    return ", ".join(artists) if isinstance(artists, list) else str(artists)


def question_card(i: int, track: dict, followup: dict):
    with st.container(border=False):
        st.subheader(f"Fråga {i}", anchor=False)
        st.markdown(":violet[**Vad heter låten och vem framför den?**]")
        st.iframe(track["spotify_url"], height=152)

        # Följdfråga
        st.markdown(":violet[**Bonusfråga**]")
        st.markdown(f"**{followup['question']}**")

        options = followup.get("options") or []
        for letter, op in zip("ABCDEFGH", options):
            st.markdown(f":violet[**{letter}**]   {op}")

        with st.expander("Visa rätt svar"):
            st.markdown(f"**Bonusfråga:** {followup['correct_answer']}")
        st.divider()

# ---------- Main ----------


def display_quiz():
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
                st.warning("Tyst på dansgolvet… testa andra filter.")
            else:
                st.session_state["tracks"] = tracks
                st.session_state["followups"] = fetch_followups(tracks)

    if "tracks" in st.session_state and "followups" in st.session_state:
        tracks = st.session_state["tracks"]
        followups = st.session_state["followups"]

        st.space("medium")

        for i, (t, f) in enumerate(zip(tracks, followups), start=1):
            question_card(i, t, f,)


if __name__ == "__main__":
    display_quiz()
