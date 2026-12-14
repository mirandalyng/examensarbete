from backend.agent.model import nvidia_model
from pydantic_evals.evaluators import LLMJudge

# Model used as the LLM Judge
model = nvidia_model("thinkingmachines/inkling-2-small")

judges = [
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
            "Only judge question, options and correct_answer. Ignore source_title and source_fact,"
            "which are intentionally in the original language of the source."
            "The question, options (if any), and answer must be written in Swedish. "
            "FAIL if the output is written in English or another language. "
            "PASS if it is in Swedish, even if proper nouns or common music terms appear. "
           
        ),
        model=model,
        include_input=False,
        assertion={"evaluation_name": "language_swe",
                   "include_reason": True}
    ),


]
