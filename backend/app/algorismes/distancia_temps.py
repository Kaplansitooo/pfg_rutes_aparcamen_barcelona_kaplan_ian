from math import asin, cos, radians, sin, sqrt

from app.models.geografia import Punt

RADI_TERRA_KM = 6371.0 #per passar de angles a km
FACTOR_CIRCUITOSITAT = 1.3 #a calibrar amb rutes reals
VELOCITAT_MITJANA_KMH = 20.0 #es pot calibrar tambe

#Aquest algorisme s'encarrega de, apartir de dos punts donats per parametre, donar el temps estimat
# en minuts i la distancia en metres. Apartir de un factor de rodeig tenint en compte que els
# carrers no son rectes, i una dada mitja de velocitat a la ciutat extraurem la heuristica 

def distancia_recta_km(a: Punt, b: Punt) -> float: #formula haversine per escalabilitat futura (es podria fer com si fos un pla per distancies curtes surt el mateix resultat)
    lat_a = radians(a.latitud)
    lat_b = radians(b.latitud)
    dif_lat = lat_b - lat_a
    dif_lon = radians(b.longitud - a.longitud)
    h = sin(dif_lat / 2) ** 2 + cos(lat_a) * cos(lat_b) * sin(dif_lon / 2) ** 2
    return 2 * RADI_TERRA_KM * asin(sqrt(h))


def temps_minuts(a: Punt, b: Punt) -> float:
    return (distancia_recta_km(a, b) * FACTOR_CIRCUITOSITAT) / VELOCITAT_MITJANA_KMH * 60   


def desviacio_minuts(origen: Punt, parada: Punt, desti: Punt) -> float:
    return temps_minuts(origen, parada) + temps_minuts(parada, desti) - temps_minuts(origen, desti)