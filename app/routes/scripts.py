from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.gemini_service import (
    GeminiConfigurationError,
    GeminiGenerationError,
    generate_script,
)
from app.services.usage_service import UsageLimitExceeded, usage_tracker

from app.config import get_settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter(prefix="/scripts")
settings = get_settings()


@router.post("/generate", response_class=HTMLResponse)
async def create_script(
    request: Request,
    description: str = Form(...),
    duration: str = Form(...),
    audience: str = Form(...),
    tone: str = Form(...),
    language: str = Form(...),
):
    user = request.session.get("user")
    if not user:
        return templates.TemplateResponse(
            "partials/script_result.html",
            {
                "request": request,
                "script": None,
                "error": "Please log in to generate scripts.",
                "settings": settings,
                "script_generation_state": usage_tracker.get_generation_state(None),
            },
        )

    user_id = user.get("id")
    script_generation_state = usage_tracker.get_generation_state(user_id)

    try:
        usage_tracker.consume(user_id)
        script_generation_state = usage_tracker.get_generation_state(user_id)
        script_data = await generate_script(
            description=description,
            duration=duration,
            audience=audience,
            tone=tone,
            language=language,
        )
        return templates.TemplateResponse(
            "partials/script_result.html",
            {
                "request": request,
                "script": script_data,
                "error": None,
                "settings": settings,
                "script_generation_state": script_generation_state,
            },
        )
    except UsageLimitExceeded as exc:
        return templates.TemplateResponse(
            "partials/script_result.html",
            {
                "request": request,
                "script": None,
                "error": str(exc),
                "settings": settings,
                "script_generation_state": script_generation_state,
            },
        )
    except (GeminiConfigurationError, GeminiGenerationError) as exc:
        return templates.TemplateResponse(
            "partials/script_result.html",
            {
                "request": request,
                "script": None,
                "error": str(exc),
                "settings": settings,
                "script_generation_state": script_generation_state,
            },
        )
