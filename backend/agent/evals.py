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
from backend.agent.eval_models import NoNames, OptionsRule
from model import nvidia_model
from deps import FollowUps, MusicData
import asyncio


# Model used as the LLM Judge
model = nvidia_model("nvidia/nemotron-3.5-super-vl-120b-a12b")


@dataclass
class MusicAgentInput:
    prompt: str
    client: MusicData


# EVALUATORS
# Cases with no LLM Judge needed
dataset = Dataset(
    name="options_rule_test",
    cases=[
        Case(
            # Case for 0 options
            name="famous_song_no_options",
            inputs=MusicAgentInput(
                prompt="Skapa en följdfråga",
                client=MusicData(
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
        ),
        Case(
            # Case for 3 options
            name="three_options_song",
            inputs=MusicAgentInput(
                prompt="Skapa en följdfråga",
                client=MusicData(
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

            )
        ),
    ],
    evaluators=[OptionsRule(), NoNames(), MaxDuration(60)],
)


# LLM JUDGES


async def run_agent(input: MusicAgentInput) -> FollowUps:
    result = await music_agent.run(input.prompt, deps=input.client)
    return result.output


async def main():
    report = await dataset.evaluate(run_agent)
    report.print()


if __name__ == "__main__":
    asyncio.run(main())
