# --- Imports ---
import asyncio

import logfire
from pydantic_evals import Dataset
from pydantic_evals.evaluators import MaxDuration, MaxModelRequests

from backend.agent.agent import build_message, music_agent
from backend.agent.cases import cases
from backend.agent.deps import FollowUps
from backend.agent.eval_models import FallBack, MusicAgentInput, NoNames, OptionsRule
from backend.agent.llm_judges import judges

# --- Logging & Instrumentation ---
logfire.configure()
logfire.instrument_pydantic_ai()

# --- Dataset & Evaluators ---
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


# --- Evaluation Runner ---
async def run_agent(inp: MusicAgentInput) -> FollowUps:
    """Builds the input message from case data and executes the music agent."""
    message = build_message(inp.client) + " " + inp.prompt
    result = await music_agent.run(message, deps=inp.client)
    return result.output


# --- Entrypoint ---
async def main():
    """Runs the evaluation dataset sequentially and prints the summary report."""
    report = await dataset.evaluate(run_agent, max_concurrency=1)  # one case at a time, the free NVIDIA tier returns 429 otherwise.
    report.print()


if __name__ == "__main__":
    asyncio.run(main())
