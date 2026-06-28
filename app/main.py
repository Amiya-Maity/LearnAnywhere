from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import topics, milestones, lessons, api_keys

app = FastAPI(
    title="LearnTracker API",
    description="A universal AI-powered learning tracker with MCP support.",
    version="0.1.0",
)

# CORS — allows your future Next.js frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # we'll restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check (no auth needed) — useful to confirm server is up
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "LearnTracker API"}


# Register routers
app.include_router(topics.router)
app.include_router(milestones.router)
app.include_router(lessons.router)
app.include_router(api_keys.router)