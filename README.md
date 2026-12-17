# Rutes i aparcament a Barcelona

Aplicació web per a conductors de Barcelona. A partir d'una consulta en llenguatge natural genera una ruta amb diverses parades, enllaços de Google Maps i un circuit d'aparcament al carrer prop del destí, amb prioritat per les places gratuïtes.

Projecte final de grau en Enginyeria Informàtica (Universitat de Girona). Autor: Ian Kaplan. Tutor: Jerónimo Hernández.

## Estat
En desenvolupament. Entrega: 12 de gener de 2027.

## Estructura
- `backend/`: API en Python (FastAPI), algorismes i proves.
- `frontend/`: aplicació web (React i TypeScript).
- `data/`: notebooks i scripts de dades.
- `docs/`: requisits, arquitectura, decisions i registre d'ús d'IA.
- `memoria/`: text de la memòria.

## Posada en marxa del backend
Requereix Python 3.11 o superior.

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

La connexió a la base de dades es defineix amb la variable d'entorn `DATABASE_URL`, que no es desa mai al repositori. Es pot introduir a la terminal sense que es mostri:

    read -s "DATABASE_URL?Enganxa la cadena: "
    export DATABASE_URL
    uvicorn app.main:app --reload

La documentació interactiva de l'API és a `http://127.0.0.1:8000/docs`.

## Proves
Des de `backend/`:

    pytest

## Seguretat
- No es publiquen claus ni cadenes de connexió. La plantilla de variables és a `.env.example`.
- Els fitxers pesats i els volcats de dades estan al `.gitignore`.

## Documentació
Vegeu `docs/`: requisits, arquitectura, decisions i registre d'ús d'IA.


## Comandes
"actualitza-gasolineres" actualitza les dades dels preus de les gasolineres