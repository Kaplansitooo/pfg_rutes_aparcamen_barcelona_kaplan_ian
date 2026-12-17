from fastapi import APIRouter
from sqlalchemy import text
from app.bd import obtenir_motor

router = APIRouter()

@router.get("/salut")
def salut():
    return {"estat": "ok"}

@router.get("/salut/bd")
def salut_bd():
    with obtenir_motor().connect() as connexio:
        connexio.execute(text("SELECT 1"))
    return {"estat": "ok", "bd": "ok"}