from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import analysis, courses, events, games, sessions

app = FastAPI(title="AI Game Coach", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # hackathon demo — frontend runs on a different local port
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(games.router)
app.include_router(sessions.router)
app.include_router(events.router)
app.include_router(analysis.router)
app.include_router(courses.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
