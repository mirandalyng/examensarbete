# --- Test file for Logfire Prompts ---

# --- Imports ---
import asyncio

import logfire

from backend.agent.agent import build_message, music_agent
from backend.agent.deps import MusicData

# --- Logging & Instrumentation ---
logfire.instrument_pydantic_ai()


# --- Helper Functions ---
def track(title, artist, year, genres, album, artist_pop, track_pop, artists=None):
    """Creates a MusicData test fixture from simplified track parameters."""
    return MusicData(
        spotify_url="...",
        track_name=title,
        title_normalized=title,
        primary_artist=artist,
        artist_list=artists or [artist],
        genres=genres,
        release_year=year,
        decade=year // 10 * 10,
        album=album,
        artist_popularity=artist_pop,
        track_popularity=track_pop,
    )


# --- Test Fixtures ---
TEST_TRACKS = {
    "mellan_70tal": track("Dancing Queen", "ABBA", 1976, ["pop"], "Arrival", 85, 80),
    "känd_80tal": track("Billie Jean", "Michael Jackson", 1982, ["pop"], "Thriller", 95, 92),
    "känd_90tal": track("Smells Like Teen Spirit", "Nirvana", 1991, ["grunge"], "Nevermind", 92, 91),
    "flera_artister": track("Under Pressure", "Queen", 1981, ["rock"], "Hot Space", 85, 82, artists=["Queen", "David Bowie"]),
    "latin_2017": track("Despacito", "Luis Fonsi", 2017, ["latin"], "Vida", 85, 88, artists=["Luis Fonsi", "Daddy Yankee"]),
    "svenska": track("Känn ingen sorg för mig Göteborg", "Håkan Hellström", 2002, ["swedish"], "Känn ingen sorg för mig Göteborg", 70, 55),
    "saknar_album": track("Take Five", "The Dave Brubeck Quartet", 1959, ["jazz"], "Missing album", 70, 65),
    "okänd": track("Obscure Demo Track", "Unknown Band", 1987, ["synth-pop"], "Missing album", 12, 5),
}


# --- Playground Runner ---
async def main():
    """Runs the music agent sequentially across all predefined test tracks and prints JSON outputs."""
    for name, deps in TEST_TRACKS.items():
        with logfire.span("playground test: {name}", name=name):
            try:
                result = await music_agent.run((build_message(deps)), deps=deps)
                print(f"\n=== {name} ===\n{result.output.model_dump_json(indent=2)}")
            except Exception as e:
                print(f"\n=== {name} FEL: {type(e).__name__}: {e}")


# --- Entrypoint ---
if __name__ == "__main__":
    asyncio.run(main())
