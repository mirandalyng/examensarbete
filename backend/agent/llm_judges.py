# --- Imports ---
from pydantic_evals.evaluators import LLMJudge

from backend.agent.model import nvidia_model

# --- Judge Model Configuration ---
# Model used as the LLM Judge
model = nvidia_model("thinkingmachines/inkling-2-small")

# --- LLM Judge Evaluators ---
judges = [
    # Factuality & source grounding check
    LLMJudge(
        rubric=(
            "The question and the correct answer must follow from source_fact. FAIL if the question or answer contains information that is not supported by source_fact, "
            "even if it seems reasonable. PASS if used_fallback is true and the question is based only on the song metadata. "
            "FAIL if the question changes the meaning of source_fact, for example by turning 'only number one in the United States' into 'only number one in one country'."
        ),
        model=model,
        include_input=True,
        assertion={"evaluation_name": "grounded", "include_reason": True},
    ),
    # Tone & sensitive topic filter
    LLMJudge(
        rubric=("The question must have a light and playful tone. FAIL if it is about illness, mental health issues, abuse, legal problems or other painful or private matters. PASS otherwise."), model=model, include_input=True, assertion={"evaluation_name": "light_tone", "include_reason": True}
    ),
    # Wikipedia article entity match verification
    LLMJudge(rubric=("source_title is about the right artist or song. Not a similar name or namesake. This is for the wikipedia data"), model=model, include_input=True, assertion={"evaluation_name": "right_article", "include_reason": True}),
    # Multiple-choice distractor quality check
    LLMJudge(rubric=("When options are provided, incorrect options must be plausible yet clearly wrong, and none of them may also be correct."), model=model, include_input=True, assertion={"evaluation_name": "distractors", "include_reason": True}),
    # Swedish output language verification
    LLMJudge(
        rubric=(
            "Only judge question, options and correct_answer. Ignore source_title and source_fact, "
            "which are intentionally in the original language of the source. "
            "The question, options (if any), and answer must be written in Swedish. "
            "FAIL if the output is written in English or another language. "
            "PASS if it is in Swedish, even if proper nouns or common music terms appear. "
            "Do not judge whether the content is correct, only the language."
        ),
        model=model,
        include_input=False,
        assertion={"evaluation_name": "language_swe", "include_reason": True},
    ),
]
