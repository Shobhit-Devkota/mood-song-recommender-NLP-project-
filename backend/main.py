"""
The web API. It only receives requests and calls recommender.py.

Run from the project root:
    uvicorn backend.main:app --reload
Then open  http://127.0.0.1:8000/app/   (website)
       or  http://127.0.0.1:8000/docs   (test page made by FastAPI)
"""
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend import recommender

app = FastAPI(title="Mood Song_Recommender")

# CORS lets a browser page from another address call this API
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class MoodRequest(BaseModel):
    text: str = Field(..., min_length=2, max_length=300, description="How do you feel?")
    singers: List[str] = Field(..., min_length=1, description="Selected singers")
    mood: Optional[str] = Field(None, description="Optional: choose the mood yourself")


@app.get("/")
def home():
    return {"message": "Mood Song Recommender API is running", "open": "/app/ or /docs"}


@app.get("/singers")
def get_singers():
    return {"singers": recommender.list_singers()}


@app.post("/recommend")
def get_recommendations(req: MoodRequest):
    if req.mood and req.mood not in recommender.MOODS:
        raise HTTPException(status_code=422, detail=f"mood must be one of {recommender.MOODS}")
    unknown = [s for s in req.singers if s not in recommender.list_singers()]
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown singer(s): {unknown}")
    try:
        return recommender.recommend(req.text, req.singers, req.mood)
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="Model not found. Run data/download_data.py, then run the whole notebook first.")


# serve the website from the frontend folder
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/app", StaticFiles(directory=FRONTEND, html=True), name="frontend")
