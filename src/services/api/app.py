import sys

from fastapi import FastAPI

if sys.version_info[:2] != (3, 11):
    raise RuntimeError(
        "CogniTwin backend requires Python 3.11.x for the pinned "
        "ChromaDB/Pydantic stack. Please recreate the venv with Python 3.11."
    )

from src.services.api.routes import router
from src.services.api.openai_routes import openai_router

app = FastAPI(title="CogniTwin Middleware API")
app.include_router(router)
app.include_router(openai_router)
