# Arquitectura del sistema

## Visió general
L'aplicació és una aplicació web per a conductors de Barcelona. L'usuari escriu una consulta en llenguatge natural i el sistema retorna un o diversos enllaços de Google Maps amb la ruta i les parades, i un circuit d'aparcament al voltant del destí.

## Capes
- **Frontend (aplicació web instal·lable, PWA):** formulari de consulta, pantalla de resultat, registre i inici de sessió. Fet amb React i TypeScript.
- **API (backend):** aplicació en Python amb FastAPI. Rep les peticions del frontend i les dirigeix als algorismes.
- **Algorismes:** codi propi, sense accés directe a la base de dades, per poder provar-lo amb dades inventades. Són A0 (distància i temps), A1 (interpretació de la consulta), A2 (tria i ordre de parades), A3 (cost de l'aparcament), A4 (circuit d'aparcament) i A5 (enllaç de Google Maps i divisió en trams).
- **Capa de dades (serveis):** funcions que consulten la base de dades i retornen objectes de Python. Els algorismes només parlen amb aquesta capa.
- **Base de dades:** PostgreSQL amb PostGIS, allotjada a Neon.
- **Serveis externs:** model de llenguatge (només per entendre el text), geocodificació d'adreces i Google Maps (només enllaços).

## Flux d'una consulta
1. L'usuari escriu la consulta al formulari.
2. El frontend l'envia a l'API (`POST /ruta`).
3. L'API substitueix els llocs desats de l'usuari per etiquetes i envia el text al model de llenguatge, que retorna una consulta estructurada (A1).
4. Es trien les parades i l'ordre (A2, A0) i es calcula el circuit d'aparcament (A3, A4).
5. Es construeixen els enllaços i el resum (A5) i es retornen al frontend.
6. L'usuari obre l'enllaç a Google Maps.

## Desplegament previst
- **Frontend:** Cloudflare Pages (continguts estàtics).
- **Backend:** Render (servei web gratuït o de pagament mínim).
- **Base de dades:** Neon.
- **Tasques programades:** un treball local amb launchd descarrega els preus de les gasolineres cada dia (vegeu decisions).

## Arrencada en fred
Neon i Render s'aturen després d'un temps sense ús. Per reduir l'espera de la primera petició, el frontend fa una crida prèvia als endpoints `/salut` i `/salut/bd` en carregar la pàgina.

## Seguretat
- Les claus i la cadena de connexió no són al repositori: viuen en variables d'entorn, secrets de GitHub i, en local, el clauer del sistema.
- La base de dades té rols amb permisos mínims: lectura de les dades urbanes i escriptura només a l'esquema d'usuaris.
- El backend només accepta peticions del domini del frontend (CORS).
- Les contrasenyes es desen amb hash, mai en text pla.

## Privacitat
Al model de llenguatge no s'envien noms ni adreces reals: els llocs desats es substitueixen per etiquetes abans d'enviar el text.

## Estructura del repositori
- `backend/app/`: `main.py`, `configuracio.py`, `bd.py`, i les carpetes `models/`, `algorismes/`, `serveis/` i `rutes_api/`.
- `backend/tests/`: proves automàtiques amb pytest.
- `frontend/`: aplicació web.
- `data/`: notebooks i scripts de dades.
- `docs/`: documentació del projecte.
- `memoria/`: text de la memòria.