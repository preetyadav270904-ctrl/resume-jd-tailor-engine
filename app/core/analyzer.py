from groq import Groq, BadRequestError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_not_exception_type
from app.config import settings, logger
from app.schemas import AnalysisResult

PROMPT_SYSTEM = """You are an ATS resume optimization engine. Compare the candidate's resume with the target job description.

Instructions:
1. Calculate an objective match score (0-100).
2. List matching technical and soft skills.
3. List missing or weak skills required by the job description.
4. Rewrite up to 4 bullet points using the Google X-Y-Z formula: "Accomplished [X] as measured by [Y], by doing [Z]".
5. Provide 2-3 concise recruiter observations.

CRITICAL: Return your output strictly as a valid json object with these exact keys:
{
  "match_score": 85,
  "matching_skills": ["Python", "FastAPI"],
  "missing_skills": ["Docker", "Terraform"],
  "tailored_bullets": [
    {
      "original": "Worked on backend services",
      "rewritten": "Engineered FastAPI microservices handling 2,000 req/sec with sub-50ms latency",
      "reasoning": "Quantifies scale and demonstrates direct framework proficiency"
    }
  ],
  "recruiter_notes": ["Move skills block above education"]
}"""


def _get_client() -> Groq:
    settings.check_credentials()
    return Groq(api_key=settings.groq_api_key)


# Do NOT retry 400 Bad Request errors (they won't change on retry)
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1.5, min=2, max=10),
    retry=retry_if_not_exception_type(BadRequestError),
    reraise=True,
)
def evaluate_resume(resume_text: str, job_description: str) -> AnalysisResult:
    """Executes the LLM analysis via Groq with structured JSON output."""
    client = _get_client()

    user_payload = (
        f"--- TARGET JOB DESCRIPTION ---\n{job_description.strip()}\n\n"
        f"--- CANDIDATE RESUME ---\n{resume_text.strip()}\n\n"
        f"Respond with a valid json object adhering to the schema."
    )

    # Use llama-3.1-8b-instant for instant response, or llama-3.3-70b-versatile
    active_model = settings.model_name
    logger.info("Dispatching prompt to %s", active_model)

    try:
        completion = client.chat.completions.create(
            model=active_model,
            messages=[
                {"role": "system", "content": PROMPT_SYSTEM},
                {"role": "user", "content": user_payload},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    except BadRequestError as err:
        logger.error("Groq 400 Bad Request error detail: %s", err.message)
        raise err

    raw_text = completion.choices[0].message.content
    if not raw_text:
        raise RuntimeError("Received empty payload from Groq.")

    return AnalysisResult.model_validate_json(raw_text)
