import os
import logging
from groq import Groq

logger = logging.getLogger(__name__)

# Groq client initialization
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")

# If GROQ_MODEL in .env is retired (e.g. llama-3.3-70b-versatile), these are
# tried automatically so the app keeps working.
FALLBACK_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]

# Legacy/Compatibility constants & helpers
BASE_URL = "https://api.groq.com/openai/v1"

class AIError(Exception):
    """Custom exception for AI related errors"""
    pass

def check_response(resp):
    """Compatibility helper for response checking"""
    return resp

def post_with_retry(*args, **kwargs):
    """Compatibility helper for API requests with flexible arguments"""
    return None


def ask_ai(
    prompt,
    system_prompt: str = "You are a helpful study assistant.",
    *args,
    **kwargs,
) -> str:
    """Generate an AI response using the Groq API."""

    json_output = kwargs.pop("json_output", False)

    # Accept a plain string OR a list of {"role", "content"} messages,
    # and always send Groq a non-empty string as the user content.
    if isinstance(prompt, list):
        prompt = "\n\n".join(str(m.get("content", "")) for m in prompt)
    prompt = str(prompt or "").strip()
    if not prompt:
        raise AIError("Nothing to send to the AI (the text is empty).")

    try:
        request_options = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.7,
        }

        if json_output:
            request_options["response_format"] = {"type": "json_object"}

        completion = None
        last_error = None
        for model in [GROQ_MODEL] + [m for m in FALLBACK_MODELS if m != GROQ_MODEL]:
            request_options["model"] = model
            try:
                completion = client.chat.completions.create(**request_options)
                break
            except Exception as e:  # try the next model only if this one is gone
                last_error = e
                text = str(e)
                if "model_not_found" in text or "decommissioned" in text or "does not exist" in text:
                    logger.warning("Groq model %s is not available, trying next.", model)
                    continue
                raise
        if completion is None:
            raise last_error
        content = completion.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        return content

    except Exception as e:
        logger.error("Groq API Error in ask_ai: %s", e)
        raise AIError(f"Groq API Error: {str(e)}") from e