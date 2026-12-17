# Anàlisi

## Context i objectiu
Els conductors de Barcelona perden temps combinant diverses gestions en un mateix recorregut i buscant aparcament. L'objectiu del projecte és una aplicació web que converteix una consulta en llenguatge natural en una ruta amb diverses parades, i que proposa un circuit d'aparcament al carrer prop del destí, prioritzant les places gratuïtes.

## Abast
L'origen de la ruta ha de ser dins de Barcelona. Queden fora de l'abast les rutes turístiques, la seguretat dels barris, els perfils de vehicle, un mapa propi, la navegació pròpia, els avisos de zones de baixes emissions, altres vehicles i les rutes a peu.

## Actors
- **Visitant:** es registra i inicia sessió.
- **Usuari registrat:** demana rutes, consulta el circuit, gestiona llocs desats i elimina el compte.
- **Planificador de tasques:** procés programat que actualitza les dades.
- **Serveis externs:** Google, model de llenguatge, MITECO i Open Data BCN.

## Requisits
Els requisits funcionals (RF1 a RF21) i no funcionals (RNF1 a RNF9) es recullen a `docs/requisits.md` i s'inclouran com a annex. Els no funcionals principals són:
- Cost inferior a 10 €/mes.
- Rendiment: ruta en pocs segons (objectiu inicial de 10 s, a validar).
- Privacitat: no s'envien noms ni adreces reals al model de llenguatge.
- Compatibilitat amb mòbil i ordinador, amb aplicació web instal·lable.
- Robustesa: si una font cau, s'usa l'última dada vàlida.

## Casos d'ús
Hi ha nou casos d'ús: registre i inici de sessió (CU-01), llocs desats (CU-02), sol·licitud de ruta (CU-03), aclariment de consultes ambigües (CU-04), circuit d'aparcament (CU-05), eliminació del compte (CU-06), actualització de preus (CU-07), actualització de dades urbanes (CU-08) i registre d'ús de les APIs (CU-09). El detall es troba a l'annex.

## Restriccions
- Google Maps admet 3 parades intermèdies en mòbil, 9 en ordinador, i 2.048 caràcters per enllaç. Es dividirà la ruta en trams quan calgui.
- No es pot passar el nom del lloc a Google Maps de manera gratuïta. S'usen coordenades i els detalls es mostren a l'aplicació.
- Els horaris d'alguns locals no consten. S'inclou la parada avisant que l'horari no està confirmat.
- Els horaris i tarifes canvien en festius. Cal incorporar el calendari de festius de Barcelona.
- Cal conèixer el tipus de combustible de l'usuari per triar la gasolinera més barata.

## Referències
- Google, *Maps URLs*: https://developers.google.com/maps/documentation/urls/get-started
- [Afegiu aquí les referències de les fonts de dades.]