import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.health import router as health_router
from app.api.signals import router as signals_router
from app.api.problems import router as problems_router
from app.api.similarity import router as similarity_router
from app.api.explanations import router as explanations_router
from app.api.analytics import router as analytics_router

app = FastAPI(
    title="SHADOWNET API",
    description="AI-Powered College Problem Early-Warning Platform Backend",
    version="1.0.0",
)

allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "*")
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]
if allowed_origins_env and allowed_origins_env != "*":
    origins.extend([o.strip() for o in allowed_origins_env.split(",") if o.strip()])
elif allowed_origins_env == "*":
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(health_router, prefix="/api")
app.include_router(signals_router, prefix="/api")
app.include_router(problems_router, prefix="/api")
app.include_router(similarity_router, prefix="/api")
app.include_router(explanations_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
