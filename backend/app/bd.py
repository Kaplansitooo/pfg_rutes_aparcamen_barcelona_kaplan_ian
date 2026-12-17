from sqlalchemy import create_engine
from app.configuracio import obtenir_url_bd

_motor = None

def obtenir_motor():
    global _motor
    if _motor is None:
        _motor = create_engine(obtenir_url_bd(), pool_pre_ping=True)
    return _motor