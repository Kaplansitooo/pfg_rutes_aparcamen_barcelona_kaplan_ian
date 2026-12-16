import os, time, json
import requests
import pandas as pd
import geopandas as gpd
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL

url_bd = (os.getenv("DATABASE_URL") or "").strip().strip("'\"")
if url_bd.startswith("postgresql://"):
    url_bd = url_bd.replace("postgresql://", "postgresql+psycopg2://", 1)
    
if url_bd:
    engine = create_engine(url_bd)
else:
    carpeta = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(os.path.join(carpeta, "..", "..", ".env"), override=True)
    engine = create_engine(URL.create("postgresql+psycopg2", username=os.getenv("POSTGRES_USER"), password=os.getenv("POSTGRES_PASSWORD"), host="127.0.0.1", port=5432, database="explore"))

url = "https://sedeaplicaciones.minetur.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/"
fitxer = os.getenv("FITXER_PROVA")
if fitxer:
    with open(fitxer, encoding="utf-8") as f:
        dades = json.load(f)
else:
    for intent in range(4):
        resposta = requests.get(url, timeout=60)
        if resposta.status_code == 200:
            break
        time.sleep(30 * (intent + 1))
    resposta.raise_for_status()
    dades = resposta.json()
data = pd.to_datetime(dades["Fecha"], format="%d/%m/%Y %H:%M:%S").date()

brut = pd.DataFrame(dades["ListaEESSPrecio"])
bcn = brut[brut["Municipio"].str.upper() == "BARCELONA"].copy()
columnes_preu = {"Precio Gasolina 95 E5": "preu_95", "Precio Gasolina 98 E5": "preu_98", "Precio Gasoleo A": "preu_gasoil"}

gasolineres = pd.DataFrame({"id_estacio": bcn["IDEESS"], "rotul": bcn["Rótulo"], "adreca": bcn["Dirección"], "horari": bcn["Horario"], "tipus_venda": bcn["Tipo Venta"]})
for original, nou in columnes_preu.items():
    gasolineres[nou] = pd.to_numeric(bcn[original].str.replace(",", "."), errors="coerce")
gasolineres["latitud"] = pd.to_numeric(bcn["Latitud"].str.replace(",", "."), errors="coerce")
gasolineres["longitud"] = pd.to_numeric(bcn["Longitud (WGS84)"].str.replace(",", "."), errors="coerce")

sense_coord = (gasolineres["id_estacio"] == "11988") & (gasolineres["latitud"] == 0)
gasolineres.loc[sense_coord, ["latitud", "longitud"]] = [41.3225, 2.13412]

dins_bcn = gasolineres["latitud"].between(41.3, 41.5) & gasolineres["longitud"].between(2.0, 2.3)
gasolineres = gasolineres[dins_bcn]
if len(gasolineres) < 50:
    raise ValueError(f"Només {len(gasolineres)} estacions, no actualitzo")

punts = gpd.points_from_xy(gasolineres["longitud"], gasolineres["latitud"], crs=4326)
gasolineres = gpd.GeoDataFrame(gasolineres.drop(columns=["latitud", "longitud"]), geometry=punts).to_crs(25831)

with engine.begin() as con:
    con.execute(text("TRUNCATE opendata.gasolineres"))
    gasolineres.to_postgis("gasolineres", con, schema="opendata", if_exists="append", index=False)

preus = pd.DataFrame(gasolineres.drop(columns="geometry"))[["id_estacio", "preu_95", "preu_98", "preu_gasoil"]]
preus.insert(0, "data", data)
if inspect(engine).has_table("gasolineres_historic", schema="opendata"):
    with engine.begin() as con:
        con.execute(text("DELETE FROM opendata.gasolineres_historic WHERE data = :d"), {"d": data})
preus.to_sql("gasolineres_historic", engine, schema="opendata", if_exists="append", index=False)
print(data, len(gasolineres), "estacions")