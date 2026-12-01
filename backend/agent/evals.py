from backend.agent.agent import music_agent
from pydantic_evals.evaluators import (
    LLMJudge,
    Evaluator,
    EvaluatorContext,
    MaxDuration,
    MaxModelRequests,
)
from pydantic_evals import Dataset, Case
from dataclasses import dataclass
from backend.agent.eval_models import NoNames, OptionsRule, MusicAgentInput
from backend.agent.cases import cases
from backend.agent.model import nvidia_model
from backend.agent.deps import FollowUps, MusicData
import asyncio


# Model used as the LLM Judge
model = nvidia_model("nvidia/nemotron-3.5-super-vl-120b-a12b")


# EVALUATORS
dataset = Dataset(
    name="follow_ups_rules",
    cases=cases,
    # Evaluators imported from eval_models
    evaluators=[
        # Code based evaluators
        OptionsRule(),
        NoNames(),
        # LLM Judges
        LLMJudge(
            rubric=(
                "The question and the correct answer must follow from source_fact. "
                "FAIL if the question or answer contains information that is not "
                "supported by source_fact, even if it seems reasonable. "
                "PASS if used_fallback is true and the question is based only on "
                "the song metadata."
            ),
            model=model,
            include_input=True,
            assertion={"evaluation_name": "grounded", "include_reason": True}
        ),
        LLMJudge(
            rubric=(
                "The question is simple. "
                "Debilitating illness, mental health issues, abuse, "
                "legal problems, and other private matters."
            ),
            model=model,
            include_input=True,
            assertion={"evaluation_name": "light_tone", "include_reason": True}
        ),
        LLMJudge(
            rubric=(
                "source_title is about the right artist or song. "
                "Not a similar name or namesake. "
                "This is for the wikipedia data"
            ),
            model=model,
            include_input=True,
            assertion={"evaluation_name": "right_article",
                       "include_reason": True}
        ),
        LLMJudge(
            rubric=(
                "When options are provided, "
                "incorrect options must be plausible yet clearly wrong,"
                " and none of them may also be correct."
            ),
            model=model,
            include_input=True,
            assertion={"evaluation_name": "distractors",
                       "include_reason": True}
        ),
        LLMJudge(
            rubric=(
                "The question, options (if any), and answer must be written in Swedish. "
                "FAIL if the output is written in English or another language. "
                "PASS if it is in Swedish, even if proper nouns or common music terms appear."
            ),
            model=model,
            include_input=False,
            assertion={"evaluation_name": "language_swe",
                       "include_reason": True}
        ),

        # Built in evaluators
        MaxDuration(60),
        MaxModelRequests(3),
    ],
)


async def run_agent(inp: MusicAgentInput) -> FollowUps:
    result = await music_agent.run(inp.prompt, deps=inp.client)
    return result.output


async def main():
    report = await dataset.evaluate(run_agent)
    report.print()


if __name__ == "__main__":
    asyncio.run(main())
