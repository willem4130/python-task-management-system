"""FastAPI application for Task Management System."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from ..core.config import settings
from .routes import (
    tasks,
    stats,
    organizations,
    projects,
    werkgroepen,
    categories,
    users,
)


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title="Task Management System",
        description="A powerful task management API with beautiful web UI",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    app.include_router(tasks.router, tags=["Tasks"])
    app.include_router(stats.router, tags=["Statistics"])
    app.include_router(organizations.router, tags=["Organizations"])
    app.include_router(projects.router, tags=["Projects"])
    app.include_router(werkgroepen.router, tags=["Werkgroepen"])
    app.include_router(categories.router, tags=["Categories"])
    app.include_router(users.router, tags=["Users"])

    # Static files
    static_path = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

    # Serve index.html at root
    @app.get("/")
    async def read_index():
        """Serve the main web UI."""
        index_path = static_path / "index.html"
        return FileResponse(str(index_path))

    @app.get("/favicon.ico")
    async def favicon():
        """Serve favicon.ico."""
        # Return a simple 1x1 transparent PNG
        from fastapi.responses import Response

        # 1x1 transparent PNG data
        png_data = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xdb\x00\x00\x00\x00IEND\xaeB`\x82"
        return Response(content=png_data, media_type="image/png")

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "service": "Task Management System"}

    return app


# Create app instance
app = create_app()
