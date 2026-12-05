"""Application factory / CORS; mathematical logic is kept in app.math."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router
from .api.chaos_routes import router as chaos_router

app = FastAPI(
    title="Logistic Map — Stability, Bifurcations & Chaos API",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173',
                   'http://localhost:3000', 'http://127.0.0.1:3000'],
    allow_credentials=False,
    allow_methods=['GET', 'POST'],
    allow_headers=['Content-Type'],
)
app.include_router(router)
app.include_router(chaos_router)