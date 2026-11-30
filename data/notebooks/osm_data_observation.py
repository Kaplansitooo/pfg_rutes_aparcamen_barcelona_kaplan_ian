#!/usr/bin/env python
# coding: utf-8

# ## Parking data

# ### Part 0 - Setup

# In[57]:


import pandas as pd 
import os
import geopandas as gpd
import matplotlib.pyplot as plt
from IPython.display import display
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from sqlalchemy.engine import URL


load_dotenv(override=True)
url = URL.create(
    "postgresql+psycopg2",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host="127.0.0.1",
    port=5432,
    database="explore",
)
engine = create_engine(url)

def q(sql):
    return pd.read_sql(text(sql), engine)
    


# In[58]:


q("SELECT postgis_version();")


# In[59]:


print(q("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;"))
print(q("SELECT extname FROM pg_extension ORDER BY extname"))


# In[60]:


import shutil
from pathlib import Path 
ROOT = Path(__file__).resolve().parents[2]
PBF = ROOT / "data" / "osm" / "barcelona.osm.pbf"
OSM2PGSQL = shutil.which("osm2pgsql")

if not PBF.exists():
    raise shutil.Error(f"Missing OSM File: {PBF}")
if OSM2PGSQL is None:
    raise shutil.Error("osm2pgsql not found in Path")

print(f"OSM file: {PBF}")
print(f"osm2pgsql: {OSM2PGSQL}")

with engine.connect() as conn:
    conn.execute(text("CREATE EXTENSION IF NOT EXISTS hstore;"))

q("SELECT extname FROM pg_extension")


# In[61]:


import subprocess

cmd = [
    OSM2PGSQL,
    "--create",
    "--slim",
    "-d", "explore",
    "-U", os.getenv("POSTGRES_USER"),
    "-H", "127.0.0.1",
    "-O", "pgsql",
    "--hstore-all",
    str(PBF)]

result = subprocess.run(cmd, env={**os.environ, 'PGPASSWORD': os.getenv('POSTGRES_PASSWORD')}, capture_output=True, text=True)
print("stdout:", result.stdout)
print("stderr:", result.stderr)


# In[62]:


q("SELECT table_name, table_type FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;")


# ### Part 1 - Table inventory

# In[63]:


tables = ["planet_osm_line", "planet_osm_point", "planet_osm_polygon", "planet_osm_roads"]
for t in tables:
    rows = q(f"SELECT COUNT(*) as rows FROM {t};")["rows"][0]
    print(f"Table {t} has {rows} rows")


# In[64]:


cols = {}
for t in tables:
    df = q(f"""
    SELECT column_name, data_type
    FROM information_schema.columns
    WHERE table_name = '{t}'
    ORDER BY ordinal_position
    """)
    cols[t] = df["column_name"]     
pd.concat(cols, axis=1)


# In[65]:


pd.set_option('display.max_columns', None)
q("""
SELECT osm_id, name, highway, tags
FROM planet_osm_line
WHERE highway IS NOT NULL
LIMIT 20""")


# In[66]:


pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)              
pd.set_option("display.max_colwidth", 60)


# #### Visualitzar taula "planet_osm_line"
# 

# In[67]:


all_cols = q("""
SELECT column_name FROM information_schema.columns
WHERE table_name = 'planet_osm_line' ORDER BY ordinal_position
""")["column_name"].tolist()
cols_line = [c for c in all_cols if c not in ("way", "tags")]
sql_cols = ", ".join(f'"{c}"' for c in cols_line)
df_line = q(f"SELECT {sql_cols} FROM planet_osm_line")
df_line = df_line.dropna(axis=1, how="all")
print(df_line.shape)
df_line.info()

MAX_SHOW = 30
for c in df_line.columns:
    vals = sorted(df_line[c].dropna().unique().tolist(), key=str)
    shown = vals if len(vals) <= MAX_SHOW else vals[:MAX_SHOW]
    print(f"--- {c} ({len(vals)} valors) ---")
    print(vals)



# #### Visualitzar taula "planet_osm_point"

# In[68]:


all_cols = q("""
SELECT column_name FROM information_schema.columns
WHERE table_name = 'planet_osm_point' ORDER BY ordinal_position
""")["column_name"].tolist()
cols_point = [c for c in all_cols if c not in ("way", "tags")]
sql_cols = ", ".join(f'"{c}"' for c in cols_point)
df_point = q(f"SELECT {sql_cols} FROM planet_osm_point")
df_point = df_point.dropna(axis=1, how="all")
print(df_point.shape)
df_point.info()

df_point.sample(15, random_state=1).T.stack()

MAX_SHOW = 30
for c in df_point.columns:
    vals = sorted(df_point[c].dropna().unique().tolist(), key=str)
    shown = vals if len(vals) <= MAX_SHOW else vals[:MAX_SHOW]
    print(f"--- {c} ({len(vals)} valors) ---")
    print(vals)



# #### Veure taula "planet_osm_roads"

# In[69]:


all_cols = q("""
SELECT column_name FROM information_schema.columns
WHERE table_name = 'planet_osm_roads' ORDER BY ordinal_position
""")["column_name"].tolist()
cols_road = [c for c in all_cols if c not in ("way", "tags")]
sql_cols = ", ".join(f'"{c}"' for c in cols_road)
df_road = q(f"SELECT {sql_cols} FROM planet_osm_roads")
df_road = df_road.dropna(axis=1, how="all")
print(df_road.shape)
df_road.info()

df_road.sample(15, random_state=1).T.stack()

MAX_SHOW = 30
for c in df_road.columns:
    vals = sorted(df_road[c].dropna().unique().tolist(), key=str)
    shown = vals if len(vals) <= MAX_SHOW else vals[:MAX_SHOW]
    print(f"--- {c} ({len(vals)} valors) ---")
    print(vals)


# ### Part 2 - Tags

# In[70]:


import json
from collections import Counter

tags_df = q("SELECt osm_id, tags FROM planet_osm_line WHERE tags IS NOT NULL")
print(tags_df.columns)
tags_df.head()
key_counts = Counter(key for d in tags_df["tags"] for key in d.keys())
pd.Series(key_counts).sort_values(ascending=False).head(30)


# ### Part 3 - Parking related data

# In[71]:


parking_keys = [key for key in key_counts if key.startswith("parking")]
print("Conteig de claus")
pd.Series(parking_keys).sort_values(ascending=False).head(30)
print("Conteig de claus amb valor")
count_with_val = Counter(key for d in tags_df["tags"] for key, val in d.items() if key.startswith("parking") and val is not None)
count_with_val.most_common(30)


# In[72]:


sides = ["parking:both", "parking:left", "parking:right"]
no_values = {"no", "separate"}

sides_old = ["parking:lane:both", "parking:lane:left", "parking:lane:right"]
no_restricions = ["no_parking", "no_stopping", "no"]

def has_parking(d):
    if d is None:
        return False
    for key in sides:
        value = d.get(key)
        if value is not None and value not in no_values:
            return True
    for key in sides_old:
        value = d.get(key)
        if value is not None and value not in no_restricions:
            return True
    return False

tags_df["has_parking"] = tags_df["tags"].apply(has_parking)
carrers_parking = tags_df["has_parking"].sum()
per = carrers_parking / len(tags_df) * 100
print(carrers_parking, round(per, 2))


# In[73]:


parking_keys = Counter({k: v for k, v in key_counts.items() if k.startswith("parking")})
display(pd.Series(parking_keys).sort_values(ascending=False))

for k in parking_keys:
    print(f"--- {k} in {parking_keys[k]} ways ---")
    print(tags_df["tags"].apply(lambda d: d.get(k) if d is not None else None).value_counts())



# In[74]:


print(tags_df["tags"].apply(lambda d: d.get("parking:both")).value_counts())
print(tags_df["tags"].apply(lambda d: d.get("parking:left")).value_counts())
print(tags_df["tags"].apply(lambda d: d.get("parking:right")).value_counts())


# In[ ]:





# ### Map

# In[75]:


q_ = "SELECT osm_id, way FROM planet_osm_line WHERE highway IS NOT NULL"
gdf = gpd.read_postgis(q_, engine, geom_col="way")
gdf_m = gpd.read_postgis(q_, engine, geom_col="way").to_crs("25831")
duplicated = gdf.duplicated(subset=["osm_id"]).sum()
print(f"Duplicated osm_id: {duplicated}")
print(gdf.head())
print(gdf.crs)
print(gdf.shape)


# In[76]:


map_df = gdf[["osm_id", "way"]].merge(tags_df[["osm_id", "has_parking"]], on="osm_id", how="inner")
map_df.shape
map_df.head()
map_df["length_m"] = map_df["way"].to_crs(epsg=25831).length
print(map_df.head())


# In[77]:


fig, ax = plt.subplots(figsize=(12, 12))
map_df[~map_df["has_parking"]].plot(ax=ax, color="lightgrey", linewidth=0.3)
map_df[map_df["has_parking"]].plot(ax=ax, color="tab:blue", linewidth=1)
ax.set_title("Streets with parking data in OSM")
ax.set_axis_off()
fig.savefig("../data/map_parking_osm.png", dpi=200)
plt.show()


# # Map points data
# 

# ### Part 1 - Places

# In[78]:


df_p = gpd.read_postgis("SELECT * FROM planet_osm_point", engine, geom_col="way").dropna(axis=1, how="all")
df_point = df_p.drop(columns = ["way", "osm_id"])
print(df_point.shape)
df_point.info()

cols = ["amenity", "shop", "tourism", "office"]
df_point["amenity"].value_counts(dropna=False)

types = (
    df_point[cols]
    .melt(var_name="category", value_name="type")
    .dropna()
    .value_counts()
    .reset_index(name="n")
    .sort_values(["category", "n"], ascending=[True, False])
    .assign(
        valor=lambda d: d["type"] + " (" + d["n"].astype(str) + ")",
        rank=lambda d: d.groupby("category").cumcount(),
    )
    .pivot(index="rank", columns="category", values="valor")
    .fillna("")
)
types


# In[79]:


tags_point = q("SELECT osm_id, tags FROM planet_osm_point")
point_key_counts = Counter(k for d in tags_point["tags"] if d is not None for k in d)
display(pd.Series(point_key_counts).sort_values(ascending=False).head(60))

type_cols = ["amenity", "shop", "highway", "barrier", "public_transport", "tourism", "office", "leisure", "railway", "man_made", "natural"]

for c in type_cols:
    print(f"--- {c} ({df_point[c].notna().sum()} points, {df_point[c].nunique()} values) ---")
    print(df_point[c].value_counts().head(40))


# In[80]:


df_places = gpd.read_postgis(
    "SELECT osm_id, way, name, amenity, shop, tourism, brand, operator FROM planet_osm_point "
    "WHERE amenity IS NOT NULL OR shop IS NOT NULL OR tourism IS NOT NULL",
    engine, geom_col="way")

sql_points = """
SELECT osm_id, way, highway, amenity
FROM planet_osm_point
WHERE highway IN ('crossing', 'bus_stop')
   OR amenity IN ('parking_entrance', 'parking', 'taxi', 'motorcycle_parking', 'charging_station')
"""
df_parking = gpd.read_postgis(sql_points, engine, geom_col="way")

sql_addr = """
SELECT osm_id, way,
       tags->'addr:street'       AS street,
       tags->'addr:housenumber'  AS housenumber,
       tags->'addr:postcode'     AS postcode,
       tags->'addr:city'         AS city
FROM planet_osm_point
WHERE tags ?| ARRAY['addr:street', 'addr:housenumber', 'addr:postcode', 'addr:city']
"""
df_directions = gpd.read_postgis(sql_addr, engine, geom_col="way")


keys = ["opening_hours", "addr:street", "addr:housenumber", "phone", "website", "wheelchair", "cuisine", "name:ca", "check_date"]
for key in keys:
    tags_point[key] = tags_point["tags"].apply(lambda d: d.get(key) if d is not None else None)

df_places = df_places.merge(tags_point[["osm_id"] + keys], on="osm_id", how="left")
df_places.info()
df_parking.info()
df_directions.info()


#Afrer having this kind of implementation in the final osm_data_observation.py i will 
#use this distribution for the 3 dataframes and tables so they have the same structure



# ### Part 2 - Name and Brands

# In[82]:


type_cols = ["amenity", "shop", "tourism"]
df_places["type"] = df_places[type_cols].apply(lambda r: ", ".join(r.dropna().astype(str)), axis=1)

df_stops = df_places[["osm_id", "way", "name", "type", "opening_hours", "phone", "website", "wheelchair", "check_date"]].copy()


df_stops = df_places[["osm_id", "way", "name", "type", "opening_hours", "phone", "website", "wheelchair", "check_date"]].copy()
df_stops["has_addr"] = df_places["addr:street"].notna() & df_places["addr:housenumber"].notna()

flags = df_stops[["name", "opening_hours", "phone", "website"]].notna()
flags["addr"] = df_stops["has_addr"]
info_cols = ["name", "opening_hours", "phone", "website", "addr"]

print((flags[info_cols].mean() * 100).round(1))
print(f"Name and opening hours: {(flags['name'] & flags['opening_hours']).mean() * 100:.1f}%")
print(f"With all the information: {flags[info_cols].all(axis=1).mean() * 100:.1f}%")

flags["type"] = df_stops["type"]
by_type = flags.groupby("type")[info_cols].mean() * 100
by_type["n"] = flags.groupby("type").size()
by_type.sort_values("n", ascending=False).round(1).head(40)


# In[84]:


fig, ax = plt.subplots(figsize=(12, 12))
map_df.plot(ax=ax, color="lightgrey", linewidth=0.3)
for t, color in [("pharmacy", "tab:green"), ("supermarket", "tab:blue"), ("fuel", "tab:red")]:
    df_stops[df_stops["type"] == t].plot(ax=ax, color=color, markersize=8, label=t)
ax.legend()
ax.set_title("Stops in OSM")
ax.set_axis_off()
fig.savefig("../data/map_stops.png", dpi=200)
plt.show()


# ## Polygons

# In[85]:


poly = q("SELECT osm_id, name, amenity, building, landuse, leisure, shop, tourism, access, operator, surface, way_area, tags FROM planet_osm_polygon")
print(poly.shape)

poly_profile = pd.DataFrame({"pct_filled": poly.drop(columns="tags").notna().mean() * 100, "n_unique": poly.drop(columns="tags").nunique()}).round(2)
poly_profile.sort_values("pct_filled", ascending=False)

for c in ["amenity", "building", "landuse", "leisure", "shop", "tourism"]:
    print(f"--- {c}: {poly[c].notna().sum()} polygons, {poly[c].nunique()} values ---")
    print(poly[c].value_counts().head(40))

poly_key_counts = Counter(k for d in poly["tags"] if d is not None for k in d)
pd.Series(poly_key_counts).sort_values(ascending=False).head(60)


# In[86]:


parking_keys = {k: v for k, v in poly_key_counts.items() if "parking" in k or k in ["capacity", "fee", "maxstay", "supervised", "access"]}
pd.Series(parking_keys).sort_values(ascending=False)

poly["tag_parking"] = poly["tags"].apply(lambda d: d is not None and "parking" in d)

criteria = pd.DataFrame({
    "amenity_parking": poly["amenity"] == "parking",
    "amenity_parking_space": poly["amenity"] == "parking_space",
    "building_parking": poly["building"].isin(["parking", "garage", "garages"]),
    "landuse_garages": poly["landuse"] == "garages",
    "tag_parking": poly["tag_parking"],
})
print(criteria.sum())

print(pd.crosstab(criteria["amenity_parking"], criteria["building_parking"]))
print(pd.crosstab(criteria["amenity_parking"], criteria["tag_parking"]))

poly["is_lot"] = criteria[["amenity_parking", "building_parking", "landuse_garages", "tag_parking"]].any(axis=1)
poly["is_space"] = criteria["amenity_parking_space"]
print(poly[["is_lot", "is_space"]].sum())

df_lots = poly[poly["is_lot"]].copy()
for key in ["parking", "capacity", "capacity:disabled", "fee", "maxstay", "opening_hours", "supervised"]:
    df_lots[key] = df_lots["tags"].apply(lambda d: d.get(key) if d is not None else None)
df_lots.drop(columns="tags").head(20)

for c in ["amenity", "building", "parking", "fee", "access", "supervised"]:
    print(f"--- {c} ---")
    print(df_lots[c].value_counts(dropna=False).head(20))

info_cols = ["name", "capacity", "fee", "access", "maxstay", "opening_hours", "operator"]
print((df_lots[info_cols].notna().mean() * 100).round(1))
print(f"total parkings: {len(df_lots)}")

df_lots["capacity_num"] = pd.to_numeric(df_lots["capacity"], errors="coerce")
print(df_lots["capacity_num"].describe())
print(df_lots["capacity_num"].sum())


# In[87]:


streets = gpd.read_postgis("SELECT osm_id, highway, way FROM planet_osm_line WHERE highway IS NOT NULL", engine, geom_col="way", crs=3857).to_crs(25831)

lots_geo = gpd.read_postgis("""
SELECT osm_id, name, amenity, way
FROM planet_osm_polygon
WHERE amenity = 'parking' OR building IN ('parking', 'garage', 'garages') OR landuse = 'garages' OR tags ? 'parking'
""", engine, geom_col="way", crs=3857).to_crs(25831)

parking_pts = gpd.read_postgis("""
SELECT osm_id, amenity, name, way
FROM planet_osm_point
WHERE amenity IN ('parking', 'parking_entrance', 'motorcycle_parking', 'charging_station', 'taxi')
""", engine, geom_col="way", crs=3857).to_crs(25831)

stops_pts = gpd.read_postgis("""
SELECT osm_id, COALESCE(amenity, shop) AS type, name, way
FROM planet_osm_point
WHERE amenity IN ('pharmacy', 'fuel') OR shop = 'supermarket'
""", engine, geom_col="way", crs=3857).to_crs(25831)

print(len(streets), len(lots_geo), len(parking_pts), len(stops_pts))


# In[89]:


from matplotlib.patches import Patch

df_lots = gpd.read_postgis("SELECT osm_id, way, name FROM planet_osm_polygon WHERE amenity = 'parking'", engine, geom_col="way")

fig, ax = plt.subplots(figsize=(12, 12))
map_df.plot(ax=ax, color="lightgrey", linewidth=0.3)
df_lots.plot(ax=ax, color="tab:orange", alpha=0.8)
df_parking[df_parking["amenity"] == "parking_entrance"].plot(ax=ax, color="tab:red", markersize=6, label="parking entrances")
handles, _ = ax.get_legend_handles_labels()
ax.legend(handles=[Patch(color="tab:orange", alpha=0.8, label="parking lots")] + handles)
ax.set_title("Parkings in OSM")
ax.set_axis_off()
fig.savefig("../data/map_parkings.png", dpi=200)
plt.show()


# ### Poligon and point comparation
# 

# In[90]:


pts = q("SELECT osm_id, name, amenity, shop, tourism, tags FROM planet_osm_point")
pol = q("SELECT osm_id, name, amenity, shop, tourism, tags FROM planet_osm_polygon")

for d in [pts, pol]:
    d["type"] = d["amenity"].fillna(d["shop"]).fillna(d["tourism"])

print(len(pts), len(pol))
print(pts["type"].notna().sum(), pol["type"].notna().sum())


# In[91]:


cmp_counts = pd.DataFrame({
    "points": pts["type"].value_counts(),
    "polygons": pol["type"].value_counts(),
}).fillna(0).astype(int)
cmp_counts["total"] = cmp_counts["points"] + cmp_counts["polygons"]
cmp_counts["pct_polygons"] = (cmp_counts["polygons"] / cmp_counts["total"] * 100).round(1)
cmp_counts.sort_values("total", ascending=False).head(40)


# In[92]:


stop_types = ["pharmacy", "supermarket", "fuel", "restaurant", "cafe", "bank", "atm", "post_office", "bakery", "convenience"]
cmp_counts.loc[cmp_counts.index.isin(stop_types)].sort_values("total", ascending=False)


# In[93]:


pts_stops = pts[pts["type"].isin(stop_types)].copy()
pol_stops = pol[pol["type"].isin(stop_types)].copy()

keys = ["name", "opening_hours", "phone", "website", "addr:street", "addr:housenumber"]
for d in [pts_stops, pol_stops]:
    for k in keys:
        d[k] = d["tags"].apply(lambda t: t.get(k) if t is not None else None)
    d["name"] = d["name"].fillna(d["tags"].apply(lambda t: t.get("name") if t is not None else None))

completeness = pd.DataFrame({
    "points": pts_stops[keys].notna().mean() * 100,
    "polygons": pol_stops[keys].notna().mean() * 100,
}).round(1)
print(len(pts_stops), len(pol_stops))
completeness


# In[94]:


rows = []
for t in stop_types:
    for src, d in [("points", pts_stops), ("polygons", pol_stops)]:
        sub = d[d["type"] == t]
        if len(sub) == 0:
            continue
        row = {"type": t, "source": src, "n": len(sub)}
        for k in ["name", "opening_hours", "phone", "website"]:
            row[k] = round(sub[k].notna().mean() * 100, 1)
        rows.append(row)
pd.DataFrame(rows).sort_values(["type", "source"])


# ### Map

# In[95]:


fig, ax = plt.subplots(figsize=(14, 14))
streets.plot(ax=ax, color="lightgrey", linewidth=0.3)
lots_geo.plot(ax=ax, color="tab:orange", alpha=0.8, label="parking lots")
stops_pts.plot(ax=ax, color="tab:blue", markersize=5, label="stops")
ax.legend()
ax.set_axis_off()
fig.savefig("../outputs/map_all.png", dpi=200)
plt.show()

