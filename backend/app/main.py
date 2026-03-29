from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_videos import router as video_router
from app.api.routes_channel import router as channel_router
from app.api.routes_progress import router as progress_router
from app.api.routes_popularity import router as popularity_router
from app.api.routes_settings import router as settings_router

app = FastAPI(title="YouTube Data Weaver API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:8080"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(video_router, prefix="/api/scrape", tags=["scrape"])
app.include_router(channel_router, prefix="/api/scrape", tags=["scrape"])
app.include_router(progress_router, prefix="/api/scrape", tags=["progress"])
app.include_router(popularity_router, prefix="/api/scrape", tags=["scrape"])
app.include_router(settings_router, prefix="/api/settings", tags=["settings"])

# Mount static files
# Navigate up from backend/app/main.py -> backend/app -> backend -> root -> dist
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "dist")

if os.path.exists(static_dir):
    app.mount("/assets", StaticFiles(directory=os.path.join(static_dir, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        file_path = os.path.join(static_dir, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
             return FileResponse(file_path)
        
        # Fallback to index.html for SPA routing
        return FileResponse(os.path.join(static_dir, "index.html"))
else:
    print(f"Warning: Static directory not found at {static_dir}. Frontend will not be served.")

@app.get("/health")
def health():
    return {"status": "healthy"}
