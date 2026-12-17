# Disseny

## Arquitectura
El sistema té quatre capes: frontend (aplicació web instal·lable), API, algorismes i capa de dades, amb una base de dades PostgreSQL/PostGIS a Neon. El detall i el diagrama es troben a `docs/arquitectura.md`.

La separació en capes permet provar els algorismes sense base de dades i canviar una tecnologia sense reescriure la resta.

## Tecnologies i justificació
- **Python i FastAPI:** llenguatge adequat per als algorismes i la connexió amb la base de dades, i documentació automàtica de l'API.
- **SQLAlchemy:** accés a la base de dades.
- **React i TypeScript:** interfície web. El desenvolupament del frontend es fa amb ajuda d'IA, i es declara al registre.
- **PWA:** una sola aplicació per a mòbil i ordinador, sense botigues.
- **Cloudflare Pages, Render i Neon:** serveis amb nivell gratuït que mantenen el cost per sota de l'objectiu.
- **pytest:** proves automàtiques dels algorismes.

## Algorismes
- **A0:** estimació de distància i temps amb la distància geogràfica corregida per un factor de rodeig i una velocitat mitjana, calibrada amb unes 100 rutes de Google.
- **A1:** interpretació de la consulta amb un model de llenguatge, aïllat en un únic mòdul.
- **A2:** tria i ordre de les parades respectant horaris i restriccions.
- **A3:** cost i gratuïtat de l'aparcament segons dia, hora i durada.
- **A4:** circuit d'aparcament prioritzant el temps a peu i el preu.
- **A5:** enllaç de Google Maps i divisió en trams.

## Seguretat i privacitat
Claus fora del repositori, rols de base de dades amb permisos mínims, hash de contrasenyes, CORS restringit i substitució dels llocs desats per etiquetes abans de contactar amb el model de llenguatge.

## Costos
L'estimació és de 0 a 7 USD al mes, segons si el servei de backend roman actiu. Es mesurarà amb el registre d'ús de les APIs i s'explicarà a la memòria.

## Limitacions assumides
El sistema no garanteix l'ocupació real dels aparcaments, els temps de parada són valors aproximats i l'abast es limita a Barcelona.