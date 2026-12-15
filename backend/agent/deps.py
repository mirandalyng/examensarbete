# --- Imports ---
from pydantic import BaseModel, model_validator


# --- Input Data Models ---
# The structured data that the agent recives
class MusicData(BaseModel):
    """Input schema representing normalized Spotify track and artist metadata."""

    spotify_url: str
    track_name: str
    title_normalized: str  # search + validation
    primary_artist: str  # for search
    artist_list: list[str]  # validator
    # artist_id: str
    # artist_names: str
    genres: list[str]
    release_year: int
    decade: int
    album: str
    artist_popularity: int
    track_popularity: int


# --- Output Data Models ---
# The structure for the follow-up questions.
# Some questions are multiple choice (with options), others are open
# questions where the user types the answer (options is None).
class FollowUps(BaseModel):
    """Output schema for generated trivia questions, answer options, and source attribution."""

    question: str
    # Optional: None (or left out) means an open question without alternatives
    options: list[str] | None = None
    correct_answer: str
    source_title: str  # Wikipedia-article title, or "metadata"
    source_fact: str  # lines that confirm the answerr
    used_fallback: bool  # True if the question is from the 'metadata'

    # --- Validators ---
    # Validator: runs automatically after the model has returned its answer
    # (mode="after" means all fields are already filled in and type-checked)
    @model_validator(mode="after")
    def check_option(self):
        """Ensures multiple-choice questions contain exactly 3 unique options including the correct answer."""
        if self.options is not None:
            if len(self.options) != 3 or len(set(self.options)) != 3:
                raise ValueError("options must be 3 unique alternatives")
            if self.correct_answer not in self.options:
                raise ValueError("correct_answer must be one of options")
        return self
