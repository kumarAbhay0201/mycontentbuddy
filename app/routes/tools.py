from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool

from app.services.download_service import DownloadError, start_download, get_download_state
from app.services.youtube_service import extract_video_id, get_video_summary
from app.services.seo_service import SEOService

from app.config import get_settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter(prefix="/tools")
settings = get_settings()


@router.get("", response_class=HTMLResponse)
async def tools_page(request: Request, tool: str = "mp3"):
    seo_key = "youtube-to-mp3"
    if tool == "mp4":
        seo_key = "youtube-to-mp4"
    elif tool == "thumbnail":
        seo_key = "thumbnail-downloader"
    
    seo = SEOService.get_metadata(seo_key)
    # Combine Organization and SoftwareApplication schema
    org_schema = SEOService.get_organization_schema()
    soft_schema = SEOService.get_software_schema(seo["title"], seo["description"], f"/tools?tool={tool}")
    
    # We can pass multiple schemas in an array
    combined_schema = f"[{org_schema}, {soft_schema}]"
    
    return templates.TemplateResponse("tools.html", {
        "request": request, 
        "seo": seo, 
        "schema": combined_schema, 
        "active_tool": tool,
        "settings": settings
    })


@router.post("/options", response_class=HTMLResponse)
async def download_options(request: Request, url: str = Form(...)):
    return templates.TemplateResponse(
        "partials/download_options.html",
        {"request": request, "url": url}
    )


@router.get("/progress/{job_id}", response_class=HTMLResponse)
async def download_progress(request: Request, job_id: str):
    state = get_download_state(job_id)
    if not state:
        return HTMLResponse("Download not found.", status_code=404)
    
    if state.status == "complete":
        return templates.TemplateResponse(
            "partials/download_result.html",
            {"request": request, "download": state.result, "error": None}
        )
    
    return templates.TemplateResponse(
        "partials/download_progress.html",
        {"request": request, "job_id": job_id, "state": state}
    )


@router.post("/video-summary")
async def video_summary(request: Request, url: str = Form(...)):
    video_id = extract_video_id(url)
    summary = await get_video_summary(video_id) if video_id else None
    return templates.TemplateResponse(
        "partials/script_result.html",
        {
            "request": request,
            "script": summary,
            "error": None if summary else "Enter a valid YouTube video URL.",
        },
    )


@router.post("/download")
async def download(request: Request, url: str = Form(...), quality: str = Form("best")):
    try:
        job_id = start_download(url, quality)
        state = get_download_state(job_id)
        return templates.TemplateResponse(
            "partials/download_progress.html",
            {"request": request, "job_id": job_id, "state": state},
        )
    except Exception as exc:
        return templates.TemplateResponse(
            "partials/download_result.html",
            {"request": request, "download": None, "error": str(exc)},
            status_code=400,
        )
