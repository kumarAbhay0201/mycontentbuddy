import asyncio
import json
import os
from typing import Dict, List

from app.config import get_settings

# Force pure Python implementation for protobuf to avoid C-extension issues on experimental Python versions
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"


class GeminiConfigurationError(Exception):
    pass


class GeminiGenerationError(Exception):
    pass


async def generate_script(description: str, duration: str, audience: str, tone: str, language: str) -> List[Dict[str, str]]:
    settings = get_settings()

    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "script_prompt.md")
    try:
        with open(prompt_path, "r", encoding="utf-8") as f:
            template = f.read()
    except Exception as exc:
        raise GeminiConfigurationError(f"Could not load script prompt: {exc}") from exc

    prompt = template.format(
        description=description,
        duration=duration,
        audience=audience,
        tone=tone,
        language=language,
    )

    if not settings.gemini_api_key:
        raise GeminiConfigurationError("GEMINI_API_KEY is not configured.")

    try:
        import google.generativeai as genai
    except ImportError as exc:
        raise GeminiConfigurationError(
            "The google-generativeai package is not installed."
        ) from exc

    try:
        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel("gemini-3.5-flash")

        print(f"Generating script for: {description[:50]}...")
        response = await asyncio.to_thread(model.generate_content, prompt)

        text = getattr(response, "text", "") or ""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:].lstrip()
        if text.startswith("```"):
            text = text[3:].lstrip()
        if text.endswith("```"):
            text = text[:-3].rstrip()

        script_data = json.loads(text)
        if not isinstance(script_data, list):
            raise GeminiGenerationError("Gemini returned data in an unexpected format.")
        return script_data
    except (json.JSONDecodeError, ValueError) as exc:
        raise GeminiGenerationError("Gemini returned invalid JSON.") from exc
    except Exception as exc:
        raise GeminiGenerationError(f"Gemini generation failed: {exc}") from exc
