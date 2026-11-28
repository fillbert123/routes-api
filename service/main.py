from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from service.routes import router as routes_router

app = FastAPI(
    title="Route API",
    version="2.0.0",
    description="Route API (Reykjavik)",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_router)
