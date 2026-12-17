from fastapi import FastAPI
from app.rutes_api import salut

app = FastAPI(title="Rutes i aparcament a Barcelona")
app.include_router(salut.router)