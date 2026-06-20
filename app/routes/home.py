from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from app.services.seo_service import SEOService
from app.services.usage_service import usage_tracker

from app.config import get_settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter()
settings = get_settings()


@router.get("/")
async def index(request: Request):
    seo = SEOService.get_metadata("home")
    schema = SEOService.get_organization_schema()
    user = request.session.get("user")
    script_generation_state = usage_tracker.get_generation_state(user.get("id") if user else None)
    return templates.TemplateResponse("home.html", {
        "request": request, 
        "seo": seo, 
        "schema": schema,
        "settings": settings,
        "script_generation_state": script_generation_state,
    })


@router.get("/pricing")
async def pricing(request: Request):
    seo = SEOService.get_metadata("pricing")
    schema = SEOService.get_pricing_schema()
    return templates.TemplateResponse("pricing.html", {
        "request": request, 
        "seo": seo, 
        "schema": schema,
        "settings": settings
    })
