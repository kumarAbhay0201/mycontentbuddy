from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import get_settings
from app.routes import auth, home, scripts, tools
from app.services.seo_service import SEOService


settings = get_settings()

app = FastAPI(title=settings.app_name)
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/robots.txt")
async def robots():
    content = f"User-agent: *\nAllow: /\nDisallow: /auth/\nSitemap: {SEOService.DOMAIN}/sitemap.xml"
    return Response(content=content, media_type="text/plain")

@app.get("/sitemap.xml")
async def sitemap():
    urls = [
        {"loc": f"{SEOService.DOMAIN}/", "changefreq": "daily", "priority": "1.0"},
        {"loc": f"{SEOService.DOMAIN}/pricing", "changefreq": "weekly", "priority": "0.8"},
        {"loc": f"{SEOService.DOMAIN}/tools?tool=mp3", "changefreq": "weekly", "priority": "0.9"},
        {"loc": f"{SEOService.DOMAIN}/tools?tool=mp4", "changefreq": "weekly", "priority": "0.9"},
        {"loc": f"{SEOService.DOMAIN}/tools?tool=thumbnail", "changefreq": "weekly", "priority": "0.9"},
    ]
    
    xml_content = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml_content += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for url in urls:
        xml_content += f'  <url>\n    <loc>{url["loc"]}</loc>\n    <changefreq>{url["changefreq"]}</changefreq>\n    <priority>{url["priority"]}</priority>\n  </url>\n'
    xml_content += '</urlset>'
    return Response(content=xml_content, media_type="application/xml")

app.include_router(home.router)
app.include_router(auth.router)
app.include_router(scripts.router)
app.include_router(tools.router)
