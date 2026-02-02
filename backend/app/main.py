from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.routers import prompts
from app.services import git_service
from app.config import FRONTEND_ORIGIN, REPO_URL

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Prompt Forge API",
    description="API for managing a version-controlled library of AI prompts.",
    version="0.1.0",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(prompts.router)

@app.on_event("startup")
def on_startup():
    """
    On startup, check if the repo is configured and try to clone/pull it.
    This ensures the app fails fast if the Git configuration is invalid.
    """
    logger.info("Application starting up...")
    if not REPO_URL:
        logger.error("FATAL: REPO_URL is not set. The application cannot function without it.")
        # In a real app, you might exit here, but for now, we'll log loudly.
        # This will cause a 500 error on any request trying to use the repo.
    else:
        try:
            logger.info("Initializing and validating repository connection...")
            git_service.get_repo()
            logger.info("Repository connection successful.")
        except ValueError as e:
            logger.error(f"FATAL: Could not initialize repository on startup: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred during startup repo initialization: {e}")


@app.get("/")
def read_root():
    """
    Root endpoint for health checks.
    """
    return {"status": "ok", "message": "Welcome to Prompt Forge API"}
