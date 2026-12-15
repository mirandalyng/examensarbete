# --- Imports ---
import asyncio

from agent.agent import build_message, music_agent
from agent.deps import MusicData
from fastapi import FastAPI, HTTPException, Query
from utils.filter_decades import get_decades
from utils.filter_genres import get_genres
from utils.num_tracks import num_of_tracks

import duckdb

# --- Database & Constants ---
# load lancedb database
# df = pd.read_parquet("../data/serving/mart.parquet")

with duckdb.connect("../duckdb/warehouse.duckdb") as conn:
    df = conn.sql("select * from marts.quiz_tracks;").df()

# count options for number of tracks
COUNT_OPTIONS = [10, 15, 20, 25, 30]


# --- FastAPI Application ---
app = FastAPI()


# --- Filter Endpoints ---
# Endpoint for filters (decades, genres, option for number of songs)
@app.get("/filter")
async def get_filters():
    """Returns available decade options, genres, and track count choices for quiz setup."""
    return {
        "decades": get_decades(df),
        "genres": get_genres(df),
        "count": COUNT_OPTIONS,
    }


# --- Track Endpoints ---
# Endpoint for tracks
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


@app.post("/generated_quiz")
async def generate_quiz(tracks: list[MusicData]):
    """Generates AI follow-up trivia questions concurrently for all provided tracks."""

    async def generate_one_track(track: MusicData):
        result = await music_agent.run(build_message(track), deps=track)
        return result.output.model_dump()

    return await asyncio.gather(*(generate_one_track(t) for t in tracks))
