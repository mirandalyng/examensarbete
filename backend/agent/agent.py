# --- Imports ---
import logfire
from pydantic_ai import Agent, RunContext

from .deps import FollowUps, MusicData
from .model import nvidia_model
from .prompts import get_prompt
from .tools import search_wikipedia

# --- Logging & Instrumentation ---
logfire.instrument_pydantic_ai()
logfire.instrument_httpx()


# --- Agent Configuration ---
model = nvidia_model("nvidia/nemotron-3.5-super-vl-120b-a12b")

music_agent = Agent(
    model=model,
    deps_type=MusicData,
    output_type=FollowUps,
    instructions=(get_prompt()),
    tools=[search_wikipedia],
)


# --- Helper Functions ---
def build_message(track: MusicData) -> str:
    """Formats track data into an input string for the agent."""
    return f"Låtdata: {track.model_dump()}"


# --- Dynamic Instructions ---
@music_agent.instructions
def track_context(ctx: RunContext[MusicData]) -> str:
    """Injects current track data and question format into the agent's context at runtime."""
    d = ctx.deps
    is_famous = d.artist_popularity > 90 and d.track_popularity > 90
    mode = "Give no options (options = null). correct_answer should be short with only one answer " if is_famous else "Give EXACTLY 3 options"
    lines = [
        f"Låt: {d.title_normalized}",
        f"Huvudartist: {d.primary_artist}",
        f"Alla artister: {', '.join(d.artist_list)}",
        f"År: {d.release_year}",
        f"Genrer: {', '.join(d.genres)}",
    ]
    # Only include album if a valid value is present
    if d.album != "Missing album":
        lines.insert(3, f"Album: {d.album}")
    lines.append(f"Frågeformat: {mode}")
    return "\n".join(lines)
