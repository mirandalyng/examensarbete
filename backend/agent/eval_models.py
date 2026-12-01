from charset_normalizer import detect
# https://www.w3schools.in/python/examples/language-detection
from pydantic_evals.evaluators import (
    Evaluator,
    EvaluatorContext,
)
from dataclasses import dataclass
from backend.agent.deps import FollowUps, MusicData


@dataclass
class MusicAgentInput:
    prompt: str
    client: MusicData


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
    """Neither artist name or song title can be names in qustion, follow up question or answer. """

    def evaluate(self, ctx: EvaluatorContext[MusicAgentInput, FollowUps]) -> bool:
        song = ctx.inputs.client
        output = ctx.output

        # forbidden names to mention
        names = [song.title_normalized, song.track_name,
                 song.primary_artist, *song.artist_list]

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
# Kontrollerar att output.used_fallback är sant om och bara om output.source_title == "metadata",
# så flaggan och källtypen aldrig motsäger varandra(läser output).
# Källa angiven: Kontrollerar att när output.used_fallback är falskt så är output.source_title inte "metadata" och output.source_fact är inte tom, så ett icke-fallback-svar faktiskt har en källa och ett källfaktum(läser output).


@dataclass
class FallBack(Evaluator):
    """use_fallback is True if and only if source_title is metadata"""

    def evaluate(self, ctx: EvaluatorContext[MusicAgentInput, FollowUps]) -> bool:
        fallback = ctx.output.used_fallback
        source_title = ctx.output.source_title

        if fallback:
            return source_title == "metadata"

        return source_title != "metadata"
