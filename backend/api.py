# --- Imports ---
import asyncio

import logfire
from agent.agent import build_message, music_agent
from agent.deps import FollowUps, MusicData
from fastapi import FastAPI, HTTPException, Query
from utils.filter_decades import get_decades
from utils.filter_genres import get_genres
from utils.num_tracks import num_of_tracks

import duckdb

# --- Database & Constants ---

with duckdb.connect("../duckdb/warehouse.duckdb") as conn:
    df = conn.sql("select * from marts.quiz_tracks;").df()

# count options for number of tracks
COUNT_OPTIONS = [10, 15, 20, 25, 30]


# --- FastAPI Application ---
app = FastAPI()


# --- Filter Endpoints ---
@app.get("/filter")
async def get_filters():
    """Returns available decade options, genres, and track count choices for quiz setup."""
    return {
        "decades": get_decades(df),
        "genres": get_genres(df),
        "count": COUNT_OPTIONS,
    }


# --- Track Endpoints ---
@app.get("/tracks", response_model=list[MusicData])
async def get_tracks(
    count: int = Query(20, ge=10, le=30),  # default 20
    decades: list[int] | None = Query(None),
    genres: list[str] | None = Query(None),
    seed: int | None = None,  # Seed to be able to generate exactly the same quiz again
):
    """Fetches a randomized selection of tracks filtered by optional decades and genres."""
    result = num_of_tracks(df, count, decades, genres, seed)
    if result.empty:
        raise HTTPException(status_code=404, detail="No matching tracks found")

    result["genres"] = result["genres"].apply(list)
    return result.to_dict(orient="records")


def fallback_question(track: MusicData) -> dict:
    """Simple metadata question used when the agent fails for a track."""
    if track.album and track.album != "Missing album":
        followup = FollowUps(
            question="Vilket album finns låten på?",
            options=None,
            correct_answer=track.album,
            source_title="metadata",
            source_fact=f"album: {track.album}",
            used_fallback=True,
        )
    else:
        decade = f"{track.decade}-talet"
        followup = FollowUps(
            question="Under vilket årtionde släpptes låten?",
            options=None,
            correct_answer=decade,
            source_title="metadata",
            source_fact=f"decade: {track.decade}",
            used_fallback=True,
        )
    return followup.model_dump()


@app.post("/generated_quiz")
async def generate_quiz(tracks: list[MusicData]):
    """Generates AI follow-up trivia questions concurrently for all provided tracks."""

    async def generate_one_track(track: MusicData):
        try:
            result = await music_agent.run(build_message(track), deps=track)
            return result.output.model_dump()
        except Exception:
            logfire.exception("Agent failed for {track}, using fallback", track=track.track_name)
            return fallback_question(track)

    return await asyncio.gather(*(generate_one_track(t) for t in tracks))
