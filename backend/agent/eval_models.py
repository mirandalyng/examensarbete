# --- Imports ---
# https://www.w3schools.in/python/examples/language-detection
from dataclasses import dataclass

from pydantic_evals.evaluators import (
    Evaluator,
    EvaluatorContext,
)

from backend.agent.deps import FollowUps, MusicData


# --- Evaluation Input Models ---
@dataclass
class MusicAgentInput:
    """Input wrapper passed into evaluation cases containing prompt and track metadata."""

    prompt: str
    client: MusicData


# --- Evaluators ---
# Dataclass for options for the followup questions.
# Checks that if artist popularity and song popularity is over 90
# Give 3 options if its NOT over.
@dataclass
class OptionsRule(Evaluator):
    """Both popularity > 90 = No options. Otherwise exactly 3 options."""

    # input : MusicData
    # output: FollowUps
    def evaluate(self, ctx: EvaluatorContext[MusicAgentInput, FollowUps]) -> bool:
        song = ctx.inputs.client
        options = ctx.output.options  # options in FollowUps

        is_famous = song.artist_popularity > 90 and song.track_popularity > 90

        if is_famous:
            return options is None
        return options is not None and len(options) == 3


# Dataclass to check no names (song or artist) is named
@dataclass
class NoNames(Evaluator):
    """Neither artist name or song title can be names in qustion, follow up question or answer."""

    def evaluate(self, ctx: EvaluatorContext[MusicAgentInput, FollowUps]) -> bool:
        song = ctx.inputs.client
        output = ctx.output

        # forbidden names to mention
        names = [song.title_normalized, song.track_name, song.primary_artist, *song.artist_list]

        # Convert all the outputs to lowercase
        text = output.correct_answer + " " + output.question

        if output.options is not None:
            text = text + " " + " ".join(output.options)

        text = text.lower()

        for name in names:
            name = name.lower()

            if name in text:
                return False

        return True


# FallbackConsistent:
# Checks that output.used_fallback is True if and only if output.source_title == "metadata",
# so the flag and source type never contradict each other (reads output).
# Source specified: Checks that when output.used_fallback is False, output.source_title is not "metadata"
# (Note: source_fact non-empty check is not yet implemented here).
@dataclass
class FallBack(Evaluator):
    """use_fallback is True if and only if source_title is metadata"""

    def evaluate(self, ctx: EvaluatorContext[MusicAgentInput, FollowUps]) -> bool:
        fallback = ctx.output.used_fallback
        source_title = ctx.output.source_title

        if fallback:
            return source_title == "metadata"

        return source_title != "metadata"
