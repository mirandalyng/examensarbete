import asyncio

import logfire
from pydantic_evals import Dataset
from pydantic_evals.evaluators import MaxDuration, MaxModelRequests

from backend.agent.agent import build_message, music_agent
from backend.agent.cases import cases
from backend.agent.deps import FollowUps
from backend.agent.eval_models import FallBack, MusicAgentInput, NoNames, OptionsRule
from backend.agent.llm_judges import judges

logfire.configure()
logfire.instrument_pydantic_ai()

# EVALUATORS
dataset = Dataset(
    name="follow_ups_rules",
    # cases is imported from cases.py
    cases=cases,
    evaluators=[
        # Code based evaluators
        OptionsRule(),
        NoNames(),
        FallBack(),
        # LLM Judges from llm_judges.py
        *judges,
        # Built in evaluators
        MaxDuration(60),
        MaxModelRequests(3),
    ],
)


async def run_agent(inp: MusicAgentInput) -> FollowUps:
    message = build_message(inp.client) + " " + inp.prompt
    result = await music_agent.run(message, deps=inp.client)
    return result.output


async def main():
    report = await dataset.evaluate(run_agent, max_concurrency=1)  # one case at a time, the free NVIDIA tier returns 429 otherwise.
    report.print()


if __name__ == "__main__":
    asyncio.run(main())
