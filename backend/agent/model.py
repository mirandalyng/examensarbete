# --- Imports ---
import os

from dotenv import load_dotenv
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

# --- Environment Setup ---
load_dotenv()


# --- Model Factory ---
def nvidia_model(model_name: str) -> OpenAIChatModel:
    """Initializes an OpenAI-compatible chat model configured for the NVIDIA NIM API."""
    return OpenAIChatModel(
        model_name=model_name,
        provider=OpenAIProvider(base_url="https://integrate.api.nvidia.com/v1", api_key=os.environ["NVIDIA_API"]),
    )
