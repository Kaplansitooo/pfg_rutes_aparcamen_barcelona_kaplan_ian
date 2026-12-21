from datetime import datetime

from app.algorismes.cost_aparcament import avaluar_aparcament
from app.repositoris.repositori_urba import obtenir_zones

IDS_TRAM = [7, 19, 6819, 8, 8507]
ARRIBADA = datetime(2026, 12, 28, 10, 0)

zones = obtenir_zones(IDS_TRAM)
for id_tram in IDS_TRAM:
    zona = zones[id_tram]
    resultat = avaluar_aparcament(zona, ARRIBADA, 60)
    print(id_tram, zona.tipus, resultat.estat.value, resultat.cost_euros, resultat.motiu)