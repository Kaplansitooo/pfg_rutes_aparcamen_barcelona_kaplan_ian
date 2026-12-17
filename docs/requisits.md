REQUISITS

Funcionals:
Estan relacionades amb les consultes, la generació de la ruta, l'aparcament, l'usuari i les dades, en aquest ordre.
RF1 - Interpretar la consulta → Converteix text lliure en destí, parades, hora d'arribada i preferències. (Alta)
RF2 - Resoldre llocs desats → Reconeix per nom llocs com casa, feina, casa d'algú. (Alta)
RF3 - Resoldre categories de parada → Farmàcia, supermercat, botiga d'alimentació i fins a 30 tipus de lloc d'OpenStreetMap. (Alta)
RF4 - Aclarir consultes ambigües → Demana a l'usuari la dada que falta. (Mitjana)
RF5 - Ordenar les parades respectant les restriccions d'ordre. (Alta)
RF6 - Triar l'establiment concret que minimitza el desviament. (Alta)
RF7 - Respectar horaris → hora d'arribada i establiments oberts en el moment de la visita. (Alta)
RF8 - Gasolinera més barata → equilibra preu i desviament. (Alta)
RF9 - Generar l'enllaç de Google Maps, dins els límits de parades i de longitud. (Alta)
RF10 - Resum de la ruta → temps, desviament i cost previst. (Mitjana)
RF11 - Candidats d'aparcament dins d'uns 5 minuts a peu del destí (paràmetre fix, no configurable). (Alta)
RF12 - Prioritat per cost → primer gratuïts, després de pagament del més barat al més car. (Alta)
RF13 - Cost i gratuïtat segons dia, hora i durada, amb pes especial a càrrega i descàrrega (gratuïta segons el criteri del projecte a partir de les 20 h i en cap de setmana). (Alta)
RF14 - Circuit d'aparcament ordenat al voltant del destí, amb una estimació mínima de la probabilitat de trobar lloc. (Alta)
RF15 - Alternativa en aparcament tancat si falla el carrer. (Mitjana)
RF16 - Registre i inici de sessió amb correu i contrasenya o amb Google. (Alta)
RF17 - Gestió de llocs desats → crear, editar, eliminar. (Alta)
RF18 - Eliminació del compte i de totes les dades. (Alta)
RF19 - Actualització diària dels preus de gasolineres. (Alta)
RF20 - Actualització periòdica de zones, tarifes i horaris. (Mitjana)
RF21 - Registre d'ús i cost de les APIs, per a l'estudi de costos. (Mitjana)


No funcionals:
RNF1 - Cost: objectiu de 10 €/mes → fins a 15–20 € si hi ha justificació.
RNF2 - Rendiment: ruta en pocs segons → objectiu inicial de 10 s, a validar.
RNF3 - Privacitat → només la informació mínima, no s'envien noms ni adreces reals al model de llenguatge (LOPDGDD).
RNF4 - Seguretat → claus fora del repositori, usuaris de base de dades amb permisos mínims: lectura de les dades urbanes i escriptura només a l'esquema d'usuaris.
RNF5 - Compatibilitat → mòbil i ordinador, amb navegador i aplicació web instal·lable (PWA).
RNF6 - Idioma → castellà; català si el cost és baix.
RNF7 - Robustesa → si una font cau, s'usa l'última dada vàlida (cas real: error 503 de MITECO durant les proves).
RNF8 - Mantenibilitat → codi propi, reproduïble, amb noms en català.
RNF9 - Usabilitat → un usuari nou completa una consulta sense ajuda; la prova es vol fer amb 5 a 10 usuaris.
