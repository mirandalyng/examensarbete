# --- Imports ---
import logfire
from dotenv import load_dotenv
from logfire import VariablesOptions

# --- Environment & Logfire Setup ---
load_dotenv()

# Configurate Logfire with API-key and support for variables (prompts)
logfire.configure(variables=VariablesOptions())


# --- Prompt Retrieval ---
# Fetches prompt from Logfire with given name and version (label)
def get_prompt(name: str = "music_agent_instructions", default: str = "music assistant", label: str = "latest"):
    """Fetches and refreshes a managed prompt variable from Logfire by name and label."""
    # Defines label in Logfire; default is used if missing
    prompt = logfire.var(name=f"prompt__{name}", type=str, default=default)
    # Forces a new fetch so that we get the latest version
    prompt.refresh_sync(force=True)
    # Fetches the value for selected label (e.g "latest")
    resolved = prompt.get(label=label)
    return resolved.value


# --- Local Test Entrypoint ---
# Test: writes out production-version of prompt when file is run directly
if __name__ == "__main__":
    prompt = get_prompt(label="latest")
    print(prompt)
