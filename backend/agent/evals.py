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
from agent.eval_models import NoNames, OptionsRule, MusicAgentInput
from backend.agent import cases
from model import nvidia_model
from deps import FollowUps, MusicData
import asyncio


# Model used as the LLM Judge
model = nvidia_model("nvidia/nemotron-3.5-super-vl-120b-a12b")


# EVALUATORS
# Cases with no LLM Judge needed
dataset = Dataset(
    name="follow_ups_rules",
    cases=cases,
    # Evaluators imported from eval_models
    evaluators=[
        OptionsRule(),
        NoNames(),
        MaxDuration(60)
    ],
)


# LLM JUDGES


async def run_agent(inp: MusicAgentInput) -> FollowUps:
    result = await music_agent.run(inp.prompt, deps=inp.client)
    return result.output


async def main():
    report = await dataset.evaluate(run_agent)
    report.print()


if __name__ == "__main__":
    asyncio.run(main())
