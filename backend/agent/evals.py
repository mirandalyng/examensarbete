from agent import music_agent
from pydantic_evals.evaluators import (
    LLMJudge,
    Evaluator,
    EvaluatorContext,
    MaxDuration,
    MaxModelRequests,
)
from pydantic_evals import Dataset, Case
from dataclasses import dataclass
from model import nvidia_model
from deps import FollowUps, MusicData
import asyncio


# Model used as the LLM Judge
model = nvidia_model("nvidia/nemotron-3.5-super-vl-120b-a12b")


# Dataclass for options for the followup questions.
# Checks that if artist popularity and song popularity is over 90
# Give 3 options if its NOT over.
@dataclass
class OptionsRule(Evaluator):
    """Inga options om båda populariteterna är över 90. Annars exakt 3 svars    alternativ."""

# input : MusicData
# output: FollowUps
    def evaluate(self, ctx: EvaluatorContext[MusicData, FollowUps]) -> bool:
        song = ctx.inputs
        options = ctx.output.options  # options in FollowUps

        is_famous = song.artist_popularity > 90 and song.track_popularity > 90

        if is_famous:
            return options is None
        return options is not None and len(options) == 3


# EVALUATORS
dataset = Dataset(
    name="options_rule_test",
    cases=[
        Case(
            name="famous_song_no_options",
            inputs=MusicData(
                spotify_url="https://open.spotify.com/track/test1",
                track_name="Dancing Queen",
                title_normalized="Dancing Queen",
                primary_artist="ABBA",
                artist_list=["ABBA"],
                genres=["pop", "disco"],
                release_year=1976,
                decade=1970,
                album="Arrival",
                artist_popularity=95,
                track_popularity=95,

            ),
        ),

        Case(
            name="three_options_song",
            inputs=MusicData(
                spotify_url="https://open.spotify.com/track/test2",
                track_name="Dancing Queen",
                title_normalized="Dancing Queen",
                primary_artist="ABBA",
                artist_list=["ABBA"],
                genres=["pop", "disco"],
                release_year=1976,
                decade=1970,
                album="Arrival",
                artist_popularity=80,
                track_popularity=80,
            ),
        ),
    ]
)


# LLM JUDGES
