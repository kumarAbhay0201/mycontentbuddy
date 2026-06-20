from fastapi import APIRouter, Request, HTTPException, Body
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from app.services.seo_service import SEOService
from app.config import get_settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter(prefix="/auth")
settings = get_settings()

@router.post("/session")
async def set_session(request: Request, data: dict = Body(...)):
    """
    This endpoint is called by the frontend after a successful Supabase login.
    It syncs the Supabase user data into the FastAPI session.
    """
    user_data = data.get("user")
    if not user_data:
        return JSONResponse({"status": "error", "message": "No user data"}, status_code=400)
    
    # Extract metadata safely
    metadata = user_data.get("user_metadata", {})
    
    request.session["user"] = {
        "id": user_data.get("id"),
        "email": user_data.get("email"),
        "name": metadata.get("full_name") or metadata.get("name") or user_data.get("email").split('@')[0],
        "picture": metadata.get("avatar_url") or metadata.get("picture")
    }
    return JSONResponse({"status": "success"})

@router.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
