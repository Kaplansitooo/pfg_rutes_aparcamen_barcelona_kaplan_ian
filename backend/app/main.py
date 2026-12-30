import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.rutes_api import comptes, llocs, ruta, salut

ORIGENS_LOCALS = "http://localhost:5173"

app = FastAPI(title="Rutes i aparcament a Barcelona")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origen.strip().rstrip("/")
        for origen in os.environ.get("ORIGENS_PERMESOS", ORIGENS_LOCALS).split(",")
        if origen.strip()
    ],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(salut.router)
app.include_router(ruta.router)
app.include_router(comptes.router)
app.include_router(llocs.router)