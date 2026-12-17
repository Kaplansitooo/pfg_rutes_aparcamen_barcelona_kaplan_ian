# Implementació

## Organització del repositori
Un únic repositori amb `backend/`, `frontend/`, `data/`, `docs/` i `memoria/`. El treball es fa en branques per funcionalitat, amb Pull Requests i fusió amb squash. Els missatges de commit segueixen el format `tipus --> missatge`.

## Entorn de desenvolupament
El backend té el seu propi entorn virtual amb Python 3.15.3, separat del dels notebooks. Les dependències (FastAPI, Uvicorn, SQLAlchemy, psycopg2 i pytest) es desen a `backend/requirements.txt` amb les versions exactes. Els secrets no són al repositori.

## Esquelet del backend
- **`configuracio.py`:** llegeix la variable d'entorn `DATABASE_URL` dins d'una funció, no en importar el fitxer, per poder provar els algorismes sense base de dades. Si no existeix, llança un error clar.
- **`bd.py`:** crea el motor de SQLAlchemy una sola vegada i el reutilitza. Activa `pool_pre_ping` perquè Neon tanca les connexions després de 5 minuts d'inactivitat.
- **`rutes_api/salut.py`:** dos endpoints, `/salut` (el servidor és actiu) i `/salut/bd` (el servidor arriba a la base de dades). Serveixen també per despertar els serveis abans de la primera consulta.
- **`main.py`:** crea l'aplicació FastAPI i hi enganxa els routers.

Verificació: les respostes de `/salut` i `/salut/bd` retornen el codi 200, i la documentació automàtica és a `/docs`. [Afegiu aquí les captures.]

## Algorismes
- **A5, enllaç i trams:** [pendent]
- **A0, distància i temps:** [pendent]
- **A3, cost de l'aparcament:** [pendent]

## Capa de dades
[pendent]

## Desplegament
[pendent]

## Proves
[pendent: nombre de proves, resultat de pytest i captura.]