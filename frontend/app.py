import requests
import streamlit as st
import os

# base URL for API
#API_URL = "http://127.0.0.1:8000"
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Load filters from get endpoint filter


@st.cache_data(ttl=300)
def load_filters():
    filter = requests.get(f"{API_URL}/filter", timeout=30)
    filter.raise_for_status()
    return filter.json()


# Filters from load filters displayed in selections , returns the count, decade , genre
def filters():
    filters = load_filters()

    decades = st.multiselect("Årtionde", options=filters["decades"])
    genres = st.multiselect("Genre", options=filters["genres"])
    count = st.selectbox("Antal låtar", options=filters["count"])

    return count, decades, genres


# Fetches random selection of songs from the API - empty list if nothing matches


def fetch_tracks(count: int, decades: list[int], genres: list[str]) -> list[dict]:
    params = {"count": count, "decades": decades, "genres": genres}

    tracks = requests.get(f"{API_URL}/tracks", params=params, timeout=30)
    if tracks.status_code == 404:
        return []

    tracks.raise_for_status()

    return tracks.json()


def fetch_followups(tracks: list[dict]) -> list[dict]:
    r = requests.post(f"{API_URL}/generated_quiz", json=tracks)
    if not r.ok:
        st.error(f"{r.status_code}: {r.text}")
        st.stop()
    return r.json()


# Main function to display the quiz
def display_quiz():
    st.markdown("# Skapa ditt eget quiz!")  # SWITCH HEADLINE
    count, decades, genres = filters()

    if st.button("Generera Quiz"):
        tracks = fetch_tracks(count, decades, genres)

        if not tracks:
            st.session_state.pop("tracks", None)
            st.session_state.pop("followups", None)
            st.warning("Inget matchar sökningen. Testa igen.")
        else:
            st.session_state["tracks"] = tracks
            st.session_state["followups"] = fetch_followups(tracks)

    if "tracks" in st.session_state and "followups" in st.session_state:
        for i, (t, followup) in enumerate(
            zip(st.session_state["tracks"], st.session_state["followups"]),
            start=1,
        ):
            # Container for the question
            with st.container(border=True):
                st.markdown(f"## Fråga {i}")
                st.markdown("##### Vad heter låten och artisten/gruppen?")
                st.iframe(t["spotify_url"], height=150)
                # Follow up question
                st.markdown(f"##### Följdfråga: ")
                st.markdown(followup["question"])
                if followup["options"]:
                    for op in followup["options"]:
                        st.markdown(f"- {op}")
                with st.expander("Show correct answer"):
                    st.write(followup["correct_answer"])

    # # Visas vid varje rerun så länge data finns sparad
    # if "tracks" in st.session_state:
    #     st.dataframe(st.session_state["tracks"])

    # if "followups" in st.session_state:
    #     for q in st.session_state["followups"]:
    #         st.write(q)

    # if "tracks" in st.session_state and "followups" in st.session_state:
    #     for i, (t, followup) in enumerate(
    #         zip(st.session_state["tracks"], st.session_state["followups"]),
    #         start=1,
    #     ):
    #         artists = t["artist_list"]
    #         if isinstance(artists, list):
    #             artists = ", ".join(artists)

    #         # Iframe with spotify URL for the question.
    #         st.markdown(f"# Fråga {i}")
    #         st.markdown("### Vad heter låten och artisten/gruppen?")
    #         st.iframe(t["spotify_url"], height=150)
    #         st.markdown(f"### Följdfråga till fråga {i}: ")
    #         st.markdown(followup["question"])
    #         for op in followup["options"]:
    #             st.markdown(f"- {op}")
    #         with st.expander("Show correct answer"):
    #             st.write(followup["correct_answer"])
    #         st.divider()


if __name__ == "__main__":
    display_quiz()
