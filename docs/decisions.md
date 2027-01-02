# Registre de decisions

Cada decisió té data, motiu i alternatives descartades.

## 2026-12-10 · Interpretació de la consulta amb un model de llenguatge extern
- **Decisió:** el model només s'usa per convertir el text en una consulta estructurada. Els algorismes de tria de parades, ordre i aparcament són propis.
- **Motiu:** és la part on el llenguatge natural aporta més valor i la resta s'ha de poder explicar i validar.
- **Alternatives:** parser basat en regles (fràgil davant la varietat de frases). Es pot provar com a experiment si hi ha temps.
- **Condició:** la quota gratuïta canvia sovint, així que el model s'aïlla en una única funció per poder canviar-lo.

## 2026-12-10 · Idioma, plataformes i cost
- **Decisió:** interfície en castellà, i en català si el cost és baix. Mòbil i ordinador. Cost objectiu inferior a 10 €/mes, amb marge fins a 15–20 € si hi ha justificació.

## 2026-12-10 · Límit de parades als enllaços de Google Maps
- **Decisió:** màxim de 3 parades intermèdies per enllaç. Si en calen més, es divideix la ruta en trams, un enllaç per tram, tallant a la parada on l'usuari passa més temps.
- **Motiu:** Google Maps admet 3 parades intermèdies en navegadors mòbils, 9 en la resta, i 2.048 caràcters per enllaç.
- **Limitació:** canviar de tram exigeix un toc de l'usuari. Eliminar-lo demanaria navegació pròpia, fora de l'abast.

## 2026-12-10 · Aparcament: criteri de cost i càrrega i descàrrega
- **Decisió:** prioritat per cost (primer gratuïts, després de pagament del més barat al més car). Es dona pes especial a les zones de càrrega i descàrrega, considerades gratuïtes a partir de les 20 h i en cap de setmana segons el criteri del projecte.
- **Estat:** el criteri s'ha de verificar amb una font oficial.
- **Fora de l'MVP:** tarifa de residents (l'usuari es tracta com a visitant) i la probabilitat d'ocupació com a dada. L'ocupació només és una hipòtesi.

## 2026-12-10 · Inici de sessió
- **Decisió:** correu i contrasenya, i Google. No hi ha administrador de l'aplicació.
- **Retall previst si falta temps:** començar només amb correu.

## 2026-12-11 · Aplicació web instal·lable (PWA)
- **Decisió:** aplicació web responsive instal·lable (PWA), sense botigues d'aplicacions.
- **Motiu:** el mateix codi serveix per a mòbil i ordinador, i cobreix el requisit de compatibilitat amb poc esforç.

## 2026-12-11 · Pila tecnològica i desplegament
- **Decisió:** frontend amb React, TypeScript i Vite a Cloudflare Pages. Backend en Python amb FastAPI a Render. Base de dades a Neon.
- **Motiu:** cost baix i serveis separats. Cloudflare Workers es descarta per al backend per les limitacions de temps de CPU.
- **Conseqüència:** arrencada en fred de Render i Neon, mitigada amb la crida prèvia al frontend.
- **Frontend:** instal·lacions només en local, amb `package-lock.json`, `npm ci` i `npm audit`.

## 2026-12-11 · Repositori únic (monorepo) i flux de treball amb Git
- **Decisió:** un sol repositori amb `backend/`, `frontend/`, `data/`, `docs/` i `memoria/`. Branques per funcionalitat, Pull Requests i fusió amb squash. Missatges de commit amb el format `tipus --> missatge`.

## 2026-12-14 · Categories de parada
- **Decisió:** el sistema cobreix com a mínim les 30 categories de lloc que el projecte considera bàsiques (restauració, farmàcia, supermercat, roba, hotels, bancs, etc.), en lloc de només els exemples inicials.

## 2026-12-16 · Entorn de desenvolupament del backend
- **Decisió:** el backend té el seu propi entorn virtual (`backend/.venv`) amb Python 3.15.3, separat de l'entorn dels notebooks, que és el de la resta del projecte.
- **Motiu:** el fitxer `requirements.txt` del backend ha de tenir només les llibreries necessàries.
- **Pendent:** fixar la mateixa versió de Python a Render (variable `PYTHON_VERSION`).

## 2026-12-16 · Gestió de secrets
- **Decisió:** `DATABASE_URL` no es desa en cap fitxer del repositori ni en `.env`. En local s'introdueix a la terminal de manera oculta, o es llegeix del clauer de macOS. Als serveis es desa com a variable d'entorn o secret.
- **Motiu:** una cadena de connexió es va enganxar per error en un xat i es va haver de rotar.

## 2026-12-16 · Descàrrega diària de preus de combustible des d'un equip local
- **Decisió:** el treball diari d'actualització s'executa en un Mac amb IP d'Espanya (programat amb launchd), no a GitHub Actions.
- **Motiu:** des dels servidors de GitHub, el servei del Ministeri no respon (`ConnectTimeout`). El servei original va canviar de domini el 2026 i el nou funciona des d'Espanya.
- **Limitació:** només s'executa si l'ordinador està encès. Es documentarà a la memòria.
- **Nota:** si ja tens aquest punt a la documentació de dades, ometeu-lo.

## Ordre de retalls si falta temps
1. Inici de sessió amb Google.
2. Alternativa en aparcament tancat.
3. Actualització periòdica de les dades urbanes.
4. Heurística d'ocupació.

## 2027-01-02 · La tasca diària surt de l'Escriptori
- **Decisió:** el treball diari s'executa des de `~/voram-diari`, amb el seu propi entorn de Python, cada dia a les 10.00 i en iniciar sessió.
- **Motiu:** macOS no deixa que una tasca automàtica llegeixi l'Escriptori (`Operation not permitted`). Del 18 de desembre a l'1 de gener no es va actualitzar cap preu.
- **Conseqüència:** si es canvia algun dels dos scripts, cal tornar-los a copiar a `~/voram-diari`.