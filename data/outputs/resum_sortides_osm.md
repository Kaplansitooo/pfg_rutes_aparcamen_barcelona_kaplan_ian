# Sortides del notebook `osm_data_observation.ipynb`

## Parking data

### Part 0 - Setup

**Cel·la 3** — `q("SELECT postgis_version();")`

```text
                         postgis_version
0  3.4 USE_GEOS=1 USE_PROJ=1 USE_STATS=1
```

**Cel·la 4** — `print(q("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY tab`

```text
              table_name
0      geography_columns
1       geometry_columns
2   osm2pgsql_properties
3        planet_osm_line
4       planet_osm_nodes
5       planet_osm_point
6     planet_osm_polygon
7        planet_osm_rels
8       planet_osm_roads
9        planet_osm_ways
10       spatial_ref_sys
   extname
0   hstore
1  plpgsql
2  postgis
```

**Cel·la 5** — `import shutil`

```text
OSM file: ../osm/barcelona.osm.pbf
osm2pgsql: /opt/homebrew/bin/osm2pgsql
```

```text
   extname
0  plpgsql
1  postgis
2   hstore
```

**Cel·la 6** — `import subprocess`

```text
stdout: 
stderr: 2026-11-16 12:49:45  osm2pgsql version 2.3.1
2026-11-16 12:49:45  Database version: 16.4 (Debian 16.4-1.pgdg110+2)
2026-11-16 12:49:45  PostGIS version: 3.4
2026-11-16 12:49:45  WARNING: The pgsql (default) output is deprecated. For details see https://osm2pgsql.org/doc/faq.html#the-pgsql-output-is-deprecated-what-does-that-mean
2026-11-16 12:49:45  Initializing properties table '"public"."osm2pgsql_properties"'.
2026-11-16 12:49:45  Storing properties to table '"public"."osm2pgsql_properties"'.
2026-11-16 12:49:45  Setting up table 'planet_osm_point'
2026-11-16 12:49:45  Setting up table 'planet_osm_line'
2026-11-16 12:49:45  Setting up table 'planet_osm_polygon'
2026-11-16 12:49:45  Setting up table 'planet_osm_roads'

Processing: Node(340k 340.0k/s) Way(0k 0.00k/s) Relation(0 0.0/s)
Processing: Node(2190k 1095.0k/s) Way(0k 0.00k/s) Relation(0 0.0/s)
Processing: Node(2402k 800.7k/s) Way(1k 1.00k/s) Relation(0 0.0/s)
Processing: Node(2402k 800.7k/s) Way(20k 20.00k/s) Relation(0 0.0/s)
Processing: Node(2402k 800.7k/s) Way(187k 93.50k/s) Relation(0 0.0/s)
Processing: Node(2402k 800.7k/s) Way(369k 123.00k/s) Relation(0 0.0/s)
Processing: Node(2402k 800.7k/s) Way(488k 122.00k/s) Relation(10 10.0/s)
Processing: Node(2402k 800.7k/s) Way(488k 122.00k/s) Relation(2870 2870.0/s)
Processing: Node(2402k 800.7k/s) Way(488k 122.00k/s) Relation(9050 4525.0/s)
Processing: Node(2402k 800.7k/s) Way(488k 122.00k/s) Relation(15130 5043.3/s)
Processing: Node(2402k 800.7k/s) Way(488k 122.00k/s) Relation(22690 5672.5/s)
                                                                                          
2026-11-16 12:49:57  Reading input files done in 12s.
2026-11-16 12:49:57    Processed 2402319 nodes in 3s - 801k/s
2026-11-16 12:49:57    Processed 488683 ways in 4s - 122k/s
2026-11-16 12:49:57    Processed 28327 relations in 5s - 6k/s
2026-11-16 12:49:57  Clustering table 'planet_osm_point' by geometry...
2026-11-16 12:49:57  Clustering table 'planet_osm_polygon' by geometry...
2026-11-16 12:49:57  Clustering table 'planet_osm_line' by geometry...
2026-11-16 12:49:57  Clustering table 'planet_osm_roads' by geometry...
2026-11-16 12:49:57  Building index on middle ways table
2026-11-16 12:49:57  Building indexes on middle rels table
2026-11-16 12:49:57  Done postprocessing on table 'planet_osm_nodes' in 0s
2026-11-16 12:49:57  Creating geometry index on table 'planet_osm_roads'...
2026-11-16 12:49:57  Creating osm_id index on table 'planet_osm_roads'...
2026-11-16 12:49:57  Analyzing table 'planet_osm_roads'...
2026-11-16 12:49:58  Creating geometry index on table 'planet_osm_polygon'...
2026-11-16 12:49:58  Creating osm_id index on table 'planet_osm_polygon'...
2026-11-16 12:49:58  Analyzing table 'planet_osm_polygon'...
2026-11-16 12:49:58  Creating geometry index on table 'planet_osm_point'...
2026-11-16 12:49:58  Creating geometry index on table 'planet_osm_line'...
2026-11-16 12:49:59  Creating osm_id index on table 'planet_osm_line'...
2026-11-16 12:49:59  Creating osm_id index on table 'planet_osm_point'...
2026-11-16 12:49:59  Analyzing table 'planet_osm_line'...
2026-11-16 12:49:59  Analyzing table 'planet_osm_point'...
2026-11-16 12:50:00  Done postprocessing on table 'planet_osm_ways' in 3s
2026-11-16 12:50:00  Done postprocessing on table 'planet_osm_rels' in 0s
2026-11-16 12:50:00  All postprocessing on table 'planet_osm_point' done in 2s.
2026-11-16 12:50:00  All postprocessing on table 'planet_osm_line' done in 2s.
2026-11-16 12:50:00  All postprocessing on table 'planet_osm_polygon' done in 1s.
2026-11-16 12:50:00  All postprocessing on table 'planet_osm_roads' done in 0s.
2026-11-16 12:50:00  Storing properties to table '"public"."osm2pgsql_properties"'.
2026-11-16 12:50:00  osm2pgsql took 15s overall.
```

**Cel·la 7** — `q("SELECT table_name, table_type FROM information_schema.tables WHERE table_schema = 'public' ORDER `

```text
              table_name  table_type
0      geography_columns        VIEW
1       geometry_columns        VIEW
2   osm2pgsql_properties  BASE TABLE
3        planet_osm_line  BASE TABLE
4       planet_osm_nodes  BASE TABLE
5       planet_osm_point  BASE TABLE
6     planet_osm_polygon  BASE TABLE
7        planet_osm_rels  BASE TABLE
8       planet_osm_roads  BASE TABLE
9        planet_osm_ways  BASE TABLE
10       spatial_ref_sys  BASE TABLE
```

### Part 1 - Table inventory

**Cel·la 9** — `tables = ["planet_osm_line", "planet_osm_point", "planet_osm_polygon", "planet_osm_roads"]`

```text
Table planet_osm_line has 322017 rows
Table planet_osm_point has 405065 rows
Table planet_osm_polygon has 144747 rows
Table planet_osm_roads has 9321 rows
```

**Cel·la 10** — `cols = {}`

```text
       planet_osm_line    planet_osm_point  planet_osm_polygon  \
0               osm_id              osm_id              osm_id   
1               access              access              access   
2       addr:housename      addr:housename      addr:housename   
3     addr:housenumber    addr:housenumber    addr:housenumber   
4   addr:interpolation  addr:interpolation  addr:interpolation   
..                 ...                 ...                 ...   
65                wood               width                wood   
66             z_order                wood             z_order   
67            way_area             z_order            way_area   
68                tags                tags                tags   
69                 way                 way                 way   

      planet_osm_roads  
0               osm_id  
1               access  
2       addr:housename  
3     addr:housenumber  
4   addr:interpolation  
..                 ...  
65                wood  
66             z_order  
67            way_area  
68                tags  
69                 way  

[70 rows x 4 columns]
```

**Cel·la 11** — `pd.set_option('display.max_columns', None)`

```text
        osm_id  name highway  \
0   1357895472  None    path   
1    373725474  None    path   
2   1545716448  None    path   
3   1357895473  None    path   
4   1413299775  None    path   
5    373725469  None    path   
6   1545716449  None    path   
7    112004192  None    path   
8    275839561  None    path   
9   1545716451  None    path   
10   499142416  None    path   
11   499142414  None    path   
12   499142418  None    path   
13  1053997361  None    path   
14   499142422  None    path   
15  1010338750  None    path   
16   212506613  None    path   
17   389969531  None    path   
18  1039566917  None    path   
19  1039566916  None    path   

                                                 tags  
0   {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
1   {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
2              {'highway': 'path', 'informal': 'yes'}  
3   {'lit': 'no', 'highway': 'path', 'surface': 'd...  
4   {'lit': 'no', 'highway': 'path', 'surface': 'd...  
5   {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
6              {'highway': 'path', 'informal': 'yes'}  
7   {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
8   {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
9              {'highway': 'path', 'informal': 'yes'}  
10  {'lit': 'no', 'highway': 'path', 'surface': 'd...  
11  {'lit': 'no', 'highway': 'path', 'surface': 'd...  
12  {'lit': 'no', 'highway': 'path', 'surface': 'd...  
13  {'lit': 'no', 'highway': 'path', 'surface': 'd...  
14  {'lit': 'no', 'highway': 'path', 'surface': 'd...  
15  {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
16  {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
17  {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
18  {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...  
19  {'lit': 'no', 'foot': 'yes', 'bicycle': 'yes',...
```

#### Visualitzar taula "planet_osm_line"

**Cel·la 14** — `all_cols = q("""`

```text
(322017, 54)
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 322017 entries, 0 to 322016
Data columns (total 54 columns):
 #   Column            Non-Null Count   Dtype 
---  ------            --------------   ----- 
 0   osm_id            322017 non-null  int64 
 1   access            5308 non-null    object
 2   addr:housename    2 non-null       object
 3   addr:housenumber  49 non-null      object
 4   admin_level       477 non-null     object
 5   aerialway         2 non-null       object
 6   amenity           132 non-null     object
 7   area              7 non-null       object
 8   barrier           11410 non-null   object
 9   bicycle           8576 non-null    object
 10  brand             2 non-null       object
 11  bridge            1346 non-null    object
 12  boundary          575 non-null     object
 13  construction      207 non-null     object
 14  covered           745 non-null     object
 15  cutting           67 non-null      object
 16  denomination      2 non-null       object
 17  disused           12 non-null      object
 18  embankment        20 non-null      object
 19  foot              6318 non-null    object
 20  highway           122746 non-null  object
 21  historic          36 non-null      object
 22  horse             716 non-null     object
 23  intermittent      840 non-null     object
 24  junction          1639 non-null    object
 25  landuse           7 non-null       object
 26  layer             5834 non-null    object
 27  leisure           88 non-null      object
 28  man_made          817 non-null     object
 29  motorcar          29 non-null      object
 30  name              85479 non-null   object
 31  natural           377 non-null     object
 32  oneway            31246 non-null   object
 33  operator          4172 non-null    object
 34  place             46 non-null      object
 35  population        60 non-null      object
 36  power             174 non-null     object
 37  public_transport  106 non-null     object
 38  railway           2414 non-null    object
 39  ref               5795 non-null    object
 40  religion          3 non-null       object
 41  route             2203 non-null    object
 42  service           5644 non-null    object
 43  sport             5 non-null       object
 44  surface           70428 non-null   object
 45  toll              81 non-null      object
 46  tourism           22 non-null      object
 47  tower:type        4 non-null       object
 48  tracktype         1189 non-null    object
 49  tunnel            3931 non-null    object
 50  water             1 non-null       object
 51  waterway          1393 non-null    object
 52  width             6364 non-null    object
 53  z_order           322017 non-null  int64 
dtypes: int64(2), object(52)
memory usage: 132.7+ MB
--- osm_id (320836 valors) ---
[-10016533, -10206653, -10255412, -1026922, -10328631, -10328706, -10330656, -10330736, -10371802, -10401698, -10401708, -10401733, -10401782, -10401792, -10401822, -10401944, -10402638, -10402653, -10402659, -10402685, -10402691, -10402697, -10402753, -10402824, -10402859, -10402904, -10402940, -10402964, -10479987, -10479988, -10532485, -10578983, -10579134, -10654972, -10706029, -10754484, -1076403, -1076404, -11082425, -11087891, -11097079, -11111293, -11154966, -11155160, -11319530, -11351045, -11351046, -11351398, -11351399, -1147249, -11485534, -11487075, -11487682, -11487683, -11487993, -11522614, -11523154, -11530478, -11592117, -1165307, -11746917, -11747082, -11776751, -11778845, -11780906, -11783451, -11783610, -11785685, -11787010, -11788667, -11789722, -11789723, -11792816, -11793784, -11793871, -11797165, -11799465, -11799466, -11799467, -11799468, -11804765, -11804828, -11813011, -11817235, -11829856, -11829857, -11839982, -11840092, -1185892, -11860780, -11860781, -11860782, -11860783, -11860784, -11860785, -11865490, -11865671, -11890854, -12014109, -12014110, -12014111, -12014112, -12015720, -12015721, -12025203, -12025204, -12025205, -12025206, -12025207, -12026405, -12035733, -12035734, -12035735, -12035736, -12035737, -12315243, -12315244, -12553168, -12555858, -12556222, -12556537, -12569137, -12590739, -12636102, -12636199, -12663117, -12847487, -12847551, -13234455, -13268906, -13280214, -13280819, -13283695, -13398437, -13398438, -13398439, -13431684 … [línia retallada: 3,614,320 caràcters en total]
--- access (18 valors) ---
['agricultural', 'bus', 'customers', 'delivery', 'designated', 'destination', 'emergency', 'employees', 'foot', 'forestry', 'no', 'no|no', 'permissive', 'permit', 'private', 'psv', 'residents', 'yes']
--- addr:housename (2 valors) ---
['Pavelló Helios I', 'Pavelló Helios II']
--- addr:housenumber (37 valors) ---
['1', '13', '138', '15', '159', '182-190', '183-181-179', '193', '195', '197', '199', '20, 21', '20-22', '208, 216', '23B', '242', '244', '246', '248', '250', '252', '254', '256', '258', '26', '27-29', '279B', '30, 32', '4', '43', '5', '7', '79', '9', '92', '94', '96']
--- admin_level (9 valors) ---
['10', '11', '2', '3', '4', '6', '7', '8', '9']
--- aerialway (2 valors) ---
['cable_car', 'gondola']
--- amenity (2 valors) ---
['bench', 'bicycle_parking']
--- area (2 valors) ---
['no', 'yes']
--- barrier (23 valors) ---
['armadillo', 'block', 'bollard', 'chain', 'city_wall', 'delineators', 'entrance', 'fence', 'fence;gate', 'gate', 'guard_rail', 'handrail', 'hedge', 'jersey_barrier', 'kerb', 'planter', 'retaining_wall', 'rope', 'sliding_gate', 'step', 'steps', 'wall', 'yes']
--- bicycle (11 valors) ---
['designated', 'destination', 'discouraged', 'dismount', 'mtb', 'no', 'permissive', 'private', 'unknown', 'use_sidepath', 'yes']
--- brand (1 valors) ---
['Barcelona Bus Turístic']
--- bridge (8 valors) ---
['aqueduct', 'bent', 'boardwalk', 'covered', 'low_water_crossing', 'movable', 'viaduct', 'yes']
--- boundary (13 valors) ---
['administrative', 'civil', 'historic', 'land_area', 'local_authority', 'low_emission_zone', 'maritime', 'place', 'political', 'protected_area', 'religious_administration', 'special_economic_zone', 'statistical']
--- construction (16 valors) ---
['crossing', 'cycleway', 'footway', 'living_street', 'minor', 'path', 'pedestrian', 'primary', 'rail', 'residential', 'secondary', 'service', 'steps', 'subway', 'tertiary_link', 'tram']
--- covered (5 valors) ---
['arcade', 'building_arcade', 'colonnade', 'no', 'yes']
--- cutting (4 valors) ---
['left', 'no', 'right', 'yes']
--- denomination (1 valors) ---
['roman_catholic']
--- disused (3 valors) ---
['highway', 'industrial', 'yes']
--- embankment (2 valors) ---
['no', 'yes']
--- foot (9 valors) ---
['customers', 'designated', 'destination', 'no', 'permissive', 'permit', 'private', 'use_sidepath', 'yes']
--- highway (29 valors) ---
['busway', 'construction', 'corridor', 'cycleway', 'elevator', 'emergency_bay', 'footway', 'ladder', 'living_street', 'motorway', 'motorway_link', 'path', 'pedestrian', 'platform', 'primary', 'primary_link', 'proposed', 'raceway', 'residential', 'secondary', 'secondary_link', 'service', 'steps', 'tertiary', 'tertiary_link', 'track', 'trunk', 'trunk_link', 'unclassified']
--- historic (5 valors) ---
['aqueduct', 'castle_wall', 'citywalls', 'railway', 'yes']
--- horse (6 valors) ---
['designated', 'no', 'permissive', 'permit', 'private', 'yes']
--- intermittent (2 valors) ---
['no', 'yes']
--- junction (2 valors) ---
['circular', 'roundabout']
--- landuse (2 valors) ---
['grass', 'greenfield']
--- layer (10 valors) ---
['-0.5;-1', '-1', '-2', '-3', '-4', '-5', '0', '1', '2', '3']
--- leisure (9 valors) ---
['climbing_wall', 'garden', 'nature_reserve', 'park', 'playground', 'slipway', 'sports_centre', 'sunbathing', 'track']
--- man_made (9 valors) ---
['breakwater', 'crane', 'embankment', 'gantry', 'goods_conveyor', 'groyne', 'pier', 'pipeline', 'quay']
--- motorcar (4 valors) ---
['delivery', 'no', 'private', 'yes']
--- name (8027 valors) ---
['"Un batuffolo di luce lanciato delle stelle pui lontano"', '1', '1 Aeroport BCN => Barcelona => Costa Brava Centre', '1 Costa Brava Centre => Barcelona => Aeroport BCN', '100: Barcelona Bus Turístic - Ruta Vermella', '101: Barcelona Bus Turístic - Ruta Blava', '102: Cementiri de Collserola => Pl. Eivissa', '102: Pl. Eivissa => Cementiri de Collserola', '104: Cementiri de Collserola => Fabra i Puig', '104: Fabra i Puig => Cementiri de Collserola', '107: Cementiri Montjuïc (Pg. Can Tunis => Pg. del Migdia)', '107: Cementiri Montjuïc (Pg. del Migdia => Pg. Can Tunis)', '109: Hospital Clínic => Polígon Zona Franca', '109: Polígon Zona Franca => Hospital Clínic', '111: Tibidabo (Tibidabo => Vallvidrera)', '111: Tibidabo (Vallvidrera => Tibidabo)', '112: Sant Genís (Horta => Sant Genís)', '112: Sant Genís (Sant Genís => Horta)', '113: La Mercè (Barri de la Mercè => Pl. Pius XII)', '113: La Mercè (Pl. Pius XII => Barri de la Mercè)', '114: Can Baró => Gràcia', '114: Gràcia => Can Baró', '115: La Bordeta (Estació de Sants => La Bordeta)', '115: La Bordeta (La Bordeta => Estació de Sants)', '116: La Salut (Gràcia => La Salut)', '116: La Salut (La Salut => Gràcia)', "117: Guinardó (Font d'en Fargas => Guinardó)", "117: Guinardó (Guinardó => Font d'en Fargas)", '118: Mas Guimbau (Mas Guimbau => Vallvidrera)', '118: Mas Guimbau (Vallvidrera => Mas Guimbau)', '119: La Teixonera (Carmel => Penitents)', '119: La Teixonera (Penitents => Carmel)', '120: Ciutat Vella (Ciutat Vella => Mercat  … [línia retallada: 226,159 caràcters en total]
--- natural (7 valors) ---
['cliff', 'embankment', 'peninsula', 'ridge', 'tree_row', 'valley', 'water']
--- oneway (3 valors) ---
['alternating', 'no', 'yes']
--- operator (75 valors) ---
['Adif', 'Adif AV', 'Ajuntament de Barcelona', "Ajuntament de l'Hospitalet de Llobregat", 'Alsa', "Asociación del Camino de Santiago de L'Hospitalet", 'Autocorb', 'Autoritat Portuària de Barcelona', 'Avanza', 'BSM', 'Baleària', 'Barcelona Bus Turístic', 'Barcelona de Serveis Municipals', 'BusGarraf (Plana)', 'Can Batlló', 'Club Muntanyenc Sant Cugat 1994 - 1994', 'Consorci de la Zona Franca de Barcelona', 'Consorci del Parc Agrari del Baix Llobregat', 'Consorci del Parc Natural de la Serra de Collserola', 'Consorci del Parc de la Serralada de Marina', 'Cuerpo Nacional de Policía', 'DIREXIS TGO', 'DIREXIS TUSGSAL', 'Diputació de Barcelona', 'Diputació de Barcelona;FEEC;Generalitat de Catalunya', 'Enagas', 'Endesa', 'Exolum', 'FEEC', 'FGC', 'Falck VL', 'Ferrocarrils de la Generalitat de Catalunya', 'Flixbus', 'Font', 'Generalitat de Catalunya', 'Grimaldi Lines', 'Gruppo STAT Turismo', 'Guàrdia Urbana de Barcelona', 'Hife', 'Hillsa', 'Intermodalidad de Levante', 'Ministerio de Agricultura, Alimentación y Medio Ambiente', 'Ministerio de Transportes y Movilidad Sostenible', 'Monbus', 'Monbus (Aerobús)', 'Monbus (Horta)', 'Monbus i Julià', 'Moventis', 'Moventis - Port', 'Moventis - Sarbus', 'Moventis / Soler i Sauret', 'Moventis Casas', 'Moventis Casas / Sagalés', 'Moventis Sarbus', 'Moventis Sarbus / Font', 'Ouigo España', 'Parc Natural de Collserola', 'Parc de Collserola', 'Parc natural de Collserola', 'Pas: Amics del Camí', 'Red Eléctrica de España', 'Red Nacional de los Ferroca … [línia retallada: 1,813 caràcters en total]
--- place (4 valors) ---
['borough', 'neighbourhood', 'province', 'region']
--- population (36 valors) ---
['10538', '107858', '10930', '123250', '123614', '142598', '150888', '1713247', '173864', '174447', '187425', '21045', '2280967', '230642', '231855', '262485', '27291', '2834', '292161', '35811', '37446', '38980', '46688', '48424', '5524', '5704697', '58264', '66251', '7739758', '82532', '85317', '892260', '906', '9145', '92255', '97959']
--- power (4 valors) ---
['cable', 'line', 'minor_line', 'portal']
--- public_transport (1 valors) ---
['platform']
--- railway (15 valors) ---
['abandoned', 'construction', 'disused', 'funicular', 'miniature', 'narrow_gauge', 'platform', 'platform_edge', 'proposed', 'rail', 'razed', 'subway', 'tram', 'turntable', 'ventilation_shaft']
--- ref (662 valors) ---
['01', '03', '04', '05', '050', '06', '066', '08', '09', '1', '10', '100', '101', '102', '104', '107', '109', '11', '111', '112', '113', '114', '115', '116', '117', '118', '119', '12', '120', '121', '122', '123', '124', '125', '126', '127', '128', '129', '13', '130', '131', '132', '133', '134', '136', '137', '138', '14', '141', '15', '150', '157', '16', '16B', '17', '1721', '1728', '175', '18', '180', '182', '183', '185', '19', '191', '192', '196', '2', '20', '200', '201', '202', '203', '21', '22', '220', '23', '238', '24', '240', '25', '254', '256', '26', '264', '27', '270', '276', '28', '29', '3', '30', '31', '310', '32', '320', '33', '332', '34', '35', '36', '37', '38', '39', '4', '40', '400', '405', '41', '42', '43', '430', '44', '45', '46', '47', '48', '49', '5', '50', '500', '501', '502', '51', '52', '53', '530', '54', '55', '56', '566', '567', '57', '58', '59', '6', '60', '602', '603', '604', '61', '618', '62', '620', '621', '63', '64', '644', '65', '66', '67', '68', '69', '690', '7', '70', '71', '714', '72', '721', '728', '73', '76', '78', '788', '8', '803', '804', '805', '806', '807', '808', '86', '87', '88', '89', '9', '902', '91', '94', '95', '96', '97', '9704', '9713', '9736', '9743', 'A-2', 'A01', 'A03', 'A04', 'A05', 'A06', 'A07', 'A1', 'A10', 'A11', 'A13', 'A14', 'A15', 'A16', 'A19', 'A2', 'A20', 'A21', 'A22', 'A23', 'A24', 'A30', 'A4', 'A6', 'A7', 'AVE', 'Alvia 00621', 'Alvia 00626', 'Alvia 00661', 'Alvia 00664', 'B-10', 'B-20', 'B-200', 'B-201', 'B-201z', 'B- … [línia retallada: 5,077 caràcters en total]
--- religion (1 valors) ---
['christian']
--- route (14 valors) ---
['aerialway', 'bicycle', 'bus', 'ferry', 'foot', 'funicular', 'hiking', 'mtb', 'pipeline', 'railway', 'road', 'subway', 'train', 'tram']
--- service (17 valors) ---
['Aeroport Terminal T1', 'alley', 'commuter', 'crossover', 'drive-through', 'driveway', 'emergency_access', 'high_speed', 'international', 'irrigation', 'long_distance', 'national', 'parking_aisle', 'regional', 'siding', 'spur', 'yard']
--- sport (3 valors) ---
['athletics', 'cycling', 'rc_car']
--- surface (34 valors) ---
['Escales_del_Polvorí', 'artificial_turf', 'asphalt', 'bricks', 'cobblestone', 'cobblestone:flattened', 'compacted', 'concrete', 'concrete:lanes', 'concrete:plates', 'dirt', 'earth', 'fine_gravel', 'grass', 'grass_paver', 'gravel', 'ground', 'ground;dirt', 'metal', 'metal_grid', 'mud', 'paved', 'pavedasphalt', 'paving_stones', 'paving_stones;asphalt', 'pebblestone', 'rock', 'sand', 'sett', 'stepping_stones', 'stone', 'unhewn_cobblestone', 'unpaved', 'wood']
--- toll (2 valors) ---
['no', 'yes']
--- tourism (3 valors) ---
['artwork', 'attraction', 'yes']
--- tower:type (1 valors) ---
['bell_tower']
--- tracktype (5 valors) ---
['grade1', 'grade2', 'grade3', 'grade4', 'grade5']
--- tunnel (4 valors) ---
['building_passage', 'culvert', 'no', 'yes']
--- water (1 valors) ---
['wastewater']
--- waterway (6 valors) ---
['canal', 'ditch', 'drain', 'river', 'stream', 'weir']
--- width (98 valors) ---
['0.2', '0.3', '0.4', '0.5', '0.6', '0.8', '0.9', '1', '1.2', '1.3', '1.4', '1.5', '1.6', '1.7', '1.8', '1.9', '10', '10.5', '10.7', '11', '11.2', '11.4', '11.5', '12', '12.5', '12.7', '13', '14', '15', '15.2', '16', '17', '18', '19', '19.5', '2', '2.1', '2.2', '2.3', '2.4', '2.5', '2.50', '2.6', '2.7', '2.8', '2.9', '20', '21', '22', '23', '3', '3.1', '3.2', '3.3', '3.4', '3.5', '3.6', '3.7', '3.8', '3.9', '3m', '4', '4.1', '4.2', '4.4', '4.5', '4.6', '4.7', '4.8', '4.9', '5', '5.1', '5.2', '5.25', '5.3', '5.5', '5.6', '5.7', '5.9', '5m', '6', '6.2', '6.3', '6.5', '6.6', '6.8', '6.9', '7', '7.3', '7.5', '7.6', '7.7', '8', '8.1', '8.5', '8.7', '9', '9.6']
--- z_order (125 valors) ---
[-100, -161, -162, -163, -164, -165, -166, -167, -168, -169, -171, -172, -173, -176, -185, -189, -190, -200, -261, -262, -263, -265, -266, -268, -269, -271, -272, -273, -285, -290, -300, -361, -365, -371, -385, -390, -400, -463, -465, -490, -500, -563, -565, -61, -62, -63, -64, -65, -66, -67, -68, -69, -72, -73, -76, -85, -89, -90, 0, 1, 10, 100, 101, 102, 11, 110, 111, 115, 128, 129, 131, 133, 134, 135, 139, 15, 2, 200, 201, 202, 210, 211, 215, 224, 225, 227, 228, 229, 231, 232, 233, 234, 235, 236, 237, 238, 239, 24, 25, 27, 28, 29, 30, 300, 31, 310, 315, 32, 33, 331, 333, 334, 335, 338, 339, 34, 35, 36, 37, 38, 39, 410, 428, 435, 438]
```

#### Visualitzar taula "planet_osm_point"

**Cel·la 16** — `all_cols = q("""`

```text
(405065, 51)
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 405065 entries, 0 to 405064
Data columns (total 51 columns):
 #   Column            Non-Null Count   Dtype 
---  ------            --------------   ----- 
 0   osm_id            405065 non-null  int64 
 1   access            11442 non-null   object
 2   addr:housename    68 non-null      object
 3   addr:housenumber  126149 non-null  object
 4   aerialway         18 non-null      object
 5   amenity           42365 non-null   object
 6   barrier           9006 non-null    object
 7   bicycle           3697 non-null    object
 8   brand             3888 non-null    object
 9   building          168 non-null     object
 10  capital           141 non-null     object
 11  construction      21 non-null      object
 12  covered           2798 non-null    object
 13  denomination      66 non-null      object
 14  disused           14 non-null      object
 15  ele               500 non-null     object
 16  foot              1292 non-null    object
 17  generator:source  7 non-null       object
 18  highway           77954 non-null   object
 19  historic          881 non-null     object
 20  horse             34 non-null      object
 21  intermittent      6 non-null       object
 22  junction          21 non-null      object
 23  landuse           5 non-null       object
 24  layer             319 non-null     object
 25  leisure           2473 non-null    object
 26  man_made          3154 non-null    object
 27  military          3 non-null       object
 28  motorcar          58 non-null      object
 29  name              40309 non-null   object
 30  natural           121461 non-null  object
 31  office            2607 non-null    object
 32  oneway            3 non-null       object
 33  operator          13655 non-null   object
 34  place             389 non-null     object
 35  population        42 non-null      object
 36  power             2225 non-null    object
 37  public_transport  8486 non-null    object
 38  railway           3752 non-null    object
 39  ref               13123 non-null   object
 40  religion          120 non-null     object
 41  service           7 non-null       object
 42  shop              11377 non-null   object
 43  sport             553 non-null     object
 44  surface           217 non-null     object
 45  tourism           3587 non-null    object
 46  tower:type        149 non-null     object
 47  tunnel            1 non-null       object
 48  water             1 non-null       object
 49  waterway          17 non-null      object
 50  width             8 non-null       object
dtypes: int64(1), object(50)
memory usage: 157.6+ MB
--- osm_id (405065 valors) ---
[10000259337, 10001403891, 10001438875, 10001547025, 10001947681, 10002215810, 10002215811, 10002238062, 10002238067, 10002238117, 10002382317, 10002999289, 10003698928, 10003698931, 10003801586, 10003807549, 10003807550, 10003807551, 10003856657, 10003871386, 10003871387, 10003871388, 10003871389, 10003871390, 10003871392, 10003871393, 10003881268, 10004052722, 10004052756, 10004052757, 10004052758, 10004052759, 10004052760, 10004052761, 10004052762, 10004052763, 10004052764, 10004052765, 10004052766, 10004052767, 10004052768, 10004052769, 10004052770, 10004052771, 10004052772, 10004052773, 10004052774, 10004052775, 10004052776, 10004052777, 10004225185, 10004542427, 10004542428, 10004542429, 10004681427, 10004682563, 10004682564, 10005044179, 10005596265, 10005694219, 1000573382, 10005758422, 10005802317, 10005802318, 10005802517, 10005802518, 10005861017, 10005861118, 10005861217, 10005861319, 10005861417, 10005876220, 10005882218, 10005884017, 10005884117, 10006015518, 10006020317, 10006029790, 10006029791, 10006029792, 10006185805, 10006194261, 10006211949, 10006211950, 10006211951, 10006233124, 10006575269, 10006575272, 10006575273, 10006575274, 10006575275, 10006575276, 10006575277, 10006575278, 10006575279, 10006575280, 10006575281, 10006575282, 10006575283, 10006575284, 10006575285, 10006672190, 10006714019, 10006930217, 10007314986, 10008275818, 10009224979, 10009224980, 10009224981, 10009243208, 10009350142, 1001107276, 1001122131, 1001228541, 10013041227, 10013041 … [línia retallada: 5,051,461 caràcters en total]
--- access (13 valors) ---
['customers', 'delivery', 'designated', 'destination', 'discouraged', 'emergency', 'foot', 'military', 'no', 'permissive', 'permit', 'private', 'yes']
--- addr:housename (58 valors) ---
['Abogados de Barcelona', 'Arxiu Comarcal del baix Llobregat', 'Avinguda de Francesc Cambó', 'Cal Borinot', 'Can Cortès', 'Can Munné', 'Can Mussons', 'Can Pascual', 'Can Sisteré', 'Can Valldaura', 'Casa Bloc', 'Casa Bofarull', 'Casa Lorenzo Fradera', 'Casa Mònaco', 'Casa Mónaco', 'Castillo Motors', 'Centre Collserola', 'Centre Cívic Mas Lluí', 'Chica Club', 'Condis', 'Condonia', 'Conesa', 'Edificio Brasilia', 'Edificio Colon', "Edificio L'Illa", 'El Brosí', 'El Petit Saló', 'ElectroMotor', 'Escola Montseny', 'Farmàcia Ferreres', 'Floristeria Jacaranda', 'Horno Sant Jordi S.L.', "L'Auditori", 'Llibreria Aldarull', 'Merca-2 Bellvitge', 'Mercat del Born', 'Merce', 'Meson Castilla', 'Mestral', 'Nou de Zurbano 8', 'Palau Montaner', 'Palau Requesens', 'Palau Savassona', 'Palau de la Generalitat de Catalunya', 'Palau del Lloctinent', 'Passeig de Picasso', 'Pavelló Ave Maria', 'Pier 01', 'Pis 3', 'Pompeu Lab', 'Puerto Hurrako', 'Radio', 'Sala Tango', 'Stucom', 'Torres R+D+I', 'Tramuntana', 'interior', 'sBO']
--- addr:housenumber (8717 valors) ---
['0', '07', '1', '1 - 11', '1 - 3', '1 - 9', '1 - local 3', '1 B', '1 Baix 2', '1 Bis', '1 bis', '1, 2 sobreático 2', '1, 2º', '1, 3', '1, 6º', '1, principal 4ª', '1,1B', '1,1C', '1,1X', '1,3', '1,3,3B', '1,3,5', '1,3,5,7', '1,3,5,7,9', '1,3,5,7,9,11', '1,3,5,7,9,11,13', '1,3,5,7,9,11,13,15', '1,3,5,7,9,11,13,15,17,19', '1,5', '1,5,7,9', '1-11', '1-123', '1-13', '1-14', '1-15', '1-16', '1-17', '1-19', '1-19B', '1-1B', '1-1I', '1-1X', '1-2', '1-2-3', '1-21', '1-23', '1-25', '1-27', '1-29', '1-3', '1-3-5', '1-31', '1-33', '1-37', '1-39', '1-3B', '1-3C', '1-4', '1-41', '1-43', '1-45', '1-47', '1-5', '1-5B', '1-6', '1-7', '1-8', '1-9', '1-J', '1.X', '10', '10 B', '10 bis', '10,12', '10,12,14', '10-', '10-10B', '10-11', '10-12', '10-13', '10-14', '10-16', '10-18', '10-2', '10-20', '10-22', '10-2B', '10-4', '10-48', '10-5', '10-6', '10-6B', '10-8', '10-8B', '10-8X', '10-9', '100', '100,102', '100,102,104,106', '100,104', '100-102', '100-104', '100-108', '100-110', '100-42', '100-80', '100-86', '100-88', '100-92', '100-94', '100-96', '100-98', '1000', '1002', '1003', '1004', '1005', '1006', '1008', '100A', '100B', '100C', '100I', '100I,102I', '100P', '100X', '100X-88X', '101', '101,103,105,107,109,111,113', '101-103', '101-105', '101-107', '101-109', '101-115', '101-119', '101-135', '101-137', '101-139', '101-89', '101-95', '1010', '1012', '1014-1022', '1015', '1017', '101A', '101B', '101C', '101D', '101F-101H', '101I', '101J', '101K-101R', '101U', '101V', '101X', '102', '102 baixos … [línia retallada: 86,779 caràcters en total]
--- aerialway (3 valors) ---
['pylon', 'station', 'yes']
--- amenity (159 valors) ---
['animal_shelter', 'aparthotel', 'apartments', 'archive', 'arts_centre', 'atm', 'bank', 'bar', 'bbq', 'beauty_school', 'bell', 'bench', 'bicycle_parking', 'bicycle_rental', 'bicycle_rental;left_luggage', 'bicycle_repair_station', 'biergarten', 'boat_rental', 'boat_storage', 'brothel', 'bureau_de_change', 'bus_station', 'cafe', 'car_rental', 'car_sharing', 'car_wash', 'casino', 'charging_station', 'childcare', 'cinema', 'clinic', 'clock', 'coliving', 'college', 'community_centre', 'community_centre;social_facility', 'company', 'compressed_air', 'conference_centre', 'courthouse', 'coworking_space', 'dance_school', 'dancing_school', 'dentist', 'dive_centre', 'doctors', 'dojo', 'dormitory', 'dressing_room', 'drinking_water', 'driving_school', 'events_centre', 'events_venue', 'exhibition_centre', 'fast_food', 'ferry_terminal', 'fire_station', 'fixme', 'flight_attendant', 'food_court', 'fountain', 'freeshop', 'fuel', 'funeral_home', 'gambling', 'grit_bin', 'grocery', 'hitching_post', 'hookah_lounge', 'hospital', 'hydrant', 'ice_cream', 'internet_cafe', 'karaoke_box', 'kick-scooter_parking', 'kindergarten', 'kitchen', 'language_school', 'letter_box', 'library', 'loading_dock', 'locker', 'lost_property_office', 'lounger', 'love_hotel', 'luggage_locker', 'marketplace', 'monastery', 'money_transfer', 'motorcycle_parking', 'motorcycle_rental', 'music_school', 'music_venue', 'nightclub', 'nursing_home', 'office', 'parcel_locker', 'parking', 'parking_entrance', 'parking_exit', 'parking_sp … [línia retallada: 2,334 caràcters en total]
--- barrier (28 valors) ---
['bar', 'barrier_board', 'block', 'bollard', 'cattle_grid', 'chain', 'cycle_barrier', 'entrance', 'fence', 'flowerpot', 'full-height_turnstile', 'gate', 'height_restrictor', 'jersey_barrier', 'kerb', 'lift_gate', 'log', 'planter', 'rope', 'sally_port', 'sliding_gate', 'step', 'swing_gate', 'toll_booth', 'turnstile', 'wall', 'wicket_gate', 'yes']
--- bicycle (7 valors) ---
['designated', 'destination', 'dismount', 'no', 'permissive', 'private', 'yes']
--- brand (594 valors) ---
['& Other Stories', '100 Montaditos', '365', '7-Eleven', 'ALDI', 'ALE-HOP', 'AMBici', 'ASICS', 'AW LAB', 'AXA', 'Abacus', 'Abanca', 'Ace & Tate', 'Action', 'Adidas', 'Agatha', 'Alain Afflelou', 'Alcampo', 'Aldi', 'Alice', 'Allianz', 'Aloha Poké', 'Alphega Farmacia', 'Amazon Hub', 'Amazon Hub Locker', 'Amazon Locker', 'Ambici', 'American Vintage', 'Ametller Origen', 'Amorino', 'Amplifon', 'Anytime Fitness', 'Apple Store', 'Asepeyo', 'Auchan', 'Audi', 'B Oil', 'BBVA', 'BLESS Collection Hotels', 'BMW;Harley-Davidson;Honda;Kawasaki;KTM;Suzuki;Triumph;Yamaha', 'BOGGI Milano', 'BP', 'Ba&sh', 'Balenciaga', 'Ballenoil', 'Banca March', 'Banco Mediolanum', 'Banco Sabadell', 'Banco Santander', 'Bankinter', 'Barceló', 'Barceló Hotels & Resorts', 'Barimueble', 'Bayer', 'Belros', "Belushi's", "Ben & Jerry's", 'Berlitz', 'Bershka', 'Best Western Premier', 'Best budged Hotel Barcelona', 'Bestprice', 'Bijou Brigitte', 'Bike43', 'Billabong', 'Bimba y Lola', 'Boboli', 'Bolia', 'Bon Area', 'Bon Granel', 'Bonpreu', 'BonÀrea', 'Bose', 'Bottega Veneta', 'Brandy Melville', 'BrewDog', 'Bricoman', 'Budget', 'Buenas Migas', 'Bulgari', 'Burberry', 'Burger King', 'C&A', 'CASA', 'CATALONIA Hotels & Resorts', 'COS', 'Cadena 88', 'Caixa Bank', 'Caixa Catalunya', 'Caixabanc', 'Caixabank', 'Cajamar', 'Calzedonia', 'Camper', 'Caprabo', 'Carglass', 'Caritas', "Carl's Jr.", 'Carlin', 'Carrefour', 'Carrefour Express', 'Carrefour Market', 'Cartier', 'Casa', 'Casa del Libro', 'Caser', 'CashZone', 'Casual Hoteles',  … [línia retallada: 7,915 caràcters en total]
--- building (23 valors) ---
['air_shaft', 'apartments', 'bunker', 'cabin', 'chapel', 'church', 'civic', 'college', 'commercial', 'construction', 'dormitory', 'hotel', 'house', 'industrial', 'kiosk', 'office', 'proposed', 'public', 'residential', 'restaurant', 'ruins', 'warehouse', 'yes']
--- capital (4 valors) ---
['10', '4', '8', '9']
--- construction (3 valors) ---
['public_transport', 'station', 'yes']
--- covered (3 valors) ---
['arcade', 'no', 'yes']
--- denomination (17 valors) ---
['Hare_Krishna', 'apostolic', 'catholic', 'evangelical', 'greek_orthodox', 'jehovahs_witness', 'lectorium_rosicrucianum', 'mormon', 'new_apostolic', 'pentecostal', 'protestant', 'reformed', 'roman_catholic', 'romanian_orthodox', 'seventh_day_adventist', 'shia', 'soto']
--- disused (2 valors) ---
['internet_call_shop', 'yes']
--- ele (229 valors) ---
['10', '10.06', '10.14', '10.35', '10.64', '103', '104', '106', '108', '11', '11.07', '110', '111', '111.343', '112', '115', '12', '12.11', '12.23', '120', '121', '127', '128.4', '13', '133', '138', '14', '14.50', '15', '16', '16.74', '16.9', '166', '169.4', '17', '17.83', '173.263', '177', '18', '182.63', '184.68', '185', '187.4', '19', '190.99', '192.42', '195.40', '197', '198', '2', '20', '201.9', '209.61', '21', '22', '22.52', '222.2', '224.9', '23', '24', '24.36', '240', '246', '246.6', '25', '251', '251.6', '257.62', '259.13', '26', '262', '264.9', '265.6', '266', '27', '274.7', '277.066', '28', '280.3', '283.7', '286.0', '286.894', '287.39', '289.8', '29', '293.7', '295.3', '3', '30', '30.79', '304.1', '309.305', '309.9', '31', '31.3', '313.5', '318', '32', '325.756', '326.1', '33', '337', '34', '346.8', '347', '349.27', '35', '352.0', '353.3', '353.8', '354.19', '357.4', '358.10', '36', '36.45', '36.98', '360', '364.06', '365.4', '366', '368.2', '37', '372.3', '374.9', '376.4', '38', '381', '382.64', '383', '384.55', '386', '389', '39', '390', '394.08', '395.8', '396.0', '398.7', '4', '404.6', '405.2', '405.3', '408.8', '41', '411', '412.84', '416.7', '42', '422.4', '43', '430.3', '431.35', '432.6', '436.4', '438.8', '44', '440', '445.8', '448.41', '45', '450.3', '46', '460.58', '467.6', '469.91', '47', '475', '476.2', '48', '49', '5', '50', '50.24', '50.57', '51', '512', '52', '53', '54', '55', '56', '57', '58', '6', '60.07', '61', '63', '64', '65', '66', '67', '69', … [línia retallada: 1,754 caràcters en total]
--- foot (7 valors) ---
['customers', 'designated', 'destination', 'no', 'permissive', 'private', 'yes']
--- generator:source (1 valors) ---
['solar']
--- highway (25 valors) ---
['bus_stop', 'crossing', 'crossing;stop', 'crossing;traffic_signals', 'elevator', 'footway', 'give_way', 'ladder', 'milestone', 'motorway_junction', 'passing_place', 'proposed', 'rest_area', 'speed_camera', 'speed_display', 'steps', 'stop', 'street_lamp', 'traffic_mirror', 'traffic_sign', 'traffic_signals', 'traffic_signals;crossing', 'trailhead', 'turning_circle', 'turning_loop']
--- historic (27 valors) ---
['anchor', 'arcada_romanica', 'archaeological_site', 'boundary_stone', 'building', 'cannon', 'castle', 'church', 'city_gate', 'citywalls', 'district', 'folly', 'fountain', 'heritage', 'house', 'lime_kiln', 'manor', 'memorial', 'mine', 'monument', 'ruins', 'ship', 'temple', 'tomb', 'wayside_cross', 'wayside_shrine', 'yes']
--- horse (3 valors) ---
['no', 'private', 'yes']
--- intermittent (2 valors) ---
['no', 'yes']
--- junction (1 valors) ---
['yes']
--- landuse (2 valors) ---
['industrial', 'residential']
--- layer (6 valors) ---
['-1', '-2', '-3', '0', '1', '2']
--- leisure (31 valors) ---
['Consulting_in_Social_Innovation', 'Espacio_de_ocio', 'adult_gaming_centre', 'amusement_arcade', 'bowling_alley', 'common', 'dance', 'dog_park', 'escape_game', 'esplai', 'fitness_centre', 'fitness_station', 'flight_simulator', 'garden', 'hackerspace', 'horse_riding', 'indoor_play', 'outdoor_seating', 'park', 'picnic_table', 'pitch', 'playground', 'sauna', 'skill_game', 'slipway', 'sports', 'sports_centre', 'sports_hall', 'swimming_pool', 'tanning_salon', 'yard']
--- man_made (38 valors) ---
['advertising', 'antenna', 'chimney', 'column', 'compass_rose', 'crane', 'cross', 'drinking_fountain', 'electric_transformer', 'flagpole', 'flare', 'fuel_pump', 'gantry', 'geoglyph', 'insect_hotel', 'kiln', 'lighthouse', 'loudspeaker', 'manhole', 'mast', 'monitoring_station', 'planter', 'pole', 'reservoir_covered', 'soccer_goal', 'storage_tank', 'street_cabinet', 'surveillance', 'survey_point', 'tower', 'utility_pole', 'ventilation_shaft', 'wall', 'water_tap', 'water_well', 'waterfall', 'windpump', 'works']
--- military (2 valors) ---
['barracks', 'bunker']
--- motorcar (4 valors) ---
['designated', 'no', 'private', 'yes']
--- name (29846 valors) ---
['"Ca la Pepi" - Vermouth i tapes', '"viure és provar-ho infinites vegades"', '#Bubita', '& Other Stories', '+ Bernat Librería', '+ Salut', '+Calida:d', '+D CONTI', '+Visión', '+ke bó panaderia', '+pilus cooperativa de consum ecològic', '.Ai.CHa', '.IT', '.paradero', '004 Rambla Jujol / Pl. Ciutat Gegantera', '006 Camp de Futbol Barri Centre', '008 Centre Cívic Torreblanca', '0086', '010 Tennis Sant Joan Despí', '011 Edifici Conata', '015 Plaça Antonio Machado', '016 Centre Mercè Rodoreda', '017 Poliesportiu Francesc Calvet', "035 Plaça de l'Estació", '037 Plaça del Sol', '038 Ctra. Esplugues / Ignasi Iglesias', '039 Centre Cultural García Nieto', '041 Metro Gavarra', '043 Parc Esportiu Llobregat', '044 FGC - Cornellà Riera', '052 CEM La Plana', '053 TRAM Can Clota', '054 Molí - Parc Can Vidalet', '055 Can Vidalet - Pl. Bòbila', '056 Walden', '057 Sant Just - Porta Diagonal', "060 FGC L'Hospitalet- Av. Carrilet", '061 METRO L1 - R. Just Oliveras - Renfe', '062 Poliesportiu Municipal del Centre', "063 Poliesportiu Piscines L'H", '068 FGC- Ildefons Cerdà', '071 Poliesportiu municipal Santa Eulàlia', '074 Poliesportiu Municipal Sergio Manzano', '075 METRO L1 - Hospital de Bellvitge', '076 METRO L1 - Bellvitge', '078 Poliesportiu Gornal', '08028 Apartments', '082 Cal Gana', '083 El Prat Estació 2', '084 Cèntric', '087 CEM Sagnier', '088 CEM Estruch', '1 - Gran Via 760', '1+2+3=caprici', '10 - C/ Número 60, 25', '10- Entrada principal (VHIO)', '100 - Tarragona 159', '100 Montadito … [línia retallada: 648,539 caràcters en total]
--- natural (13 valors) ---
['Salvador Puig Antich', 'cave_entrance', 'hill', 'peak', 'rock', 'saddle', 'shrub', 'spring', 'stone', 'tree', 'tree_stump', 'water', 'wood']
--- office (95 valors) ---
['Manpower', 'accountant', 'advertising_agency', 'airline', 'apartment_rental', 'architect', 'archive', 'art_appraiser', 'association', 'audit', 'builder', 'call_centre', 'cargo', 'chamber', 'club', 'coaching', 'company', 'comunication', 'concert_promoter', 'construction_company', 'consulting', 'consulting_finance', 'consulting_legal', 'cooperative', 'courier', 'coworking', 'craft', 'culture', 'debt_collection', 'diplomatic', 'educational_institution', 'employment_agency', 'energy_supplier', 'engineer', 'engineering', 'estate_agent', 'financial', 'financial_advisor', 'financial_consulting', 'foundation', 'government', 'graphic_design', 'guide', 'human_resources', 'information', 'insurance', 'insurance_broker', 'interior_design', 'investment', 'investment_advisor', 'it', 'lawyer', 'literary_agency', 'locksmith', 'lost_property', 'marketing', 'military', 'model_agency', 'moving_company', 'multi_media', 'multimedia_production', 'music', 'newspaper', 'ngo', 'notary', 'physician', 'political_party', 'private_investigator', 'product_design_branding', 'property_management', 'public_relations', 'publisher', 'religion', 'research', 'software', 'stockbroker', 'stylist', 'tax_advisor', 'telecommunication', 'television', 'terapist', 'therapist', 'therapist, podiatrist, speech_therapist', 'toys_rental', 'trade_union', 'translator', 'transport', 'transportation', 'travel_agent', 'union', 'university', 'vacant', 'video_games', 'visa', 'yes']
--- oneway (1 valors) ---
['yes']
--- operator (825 valors) ---
['+34 680804048', '2theloo', '365', 'AB Apartments Barcelona', 'ABANCA', 'ABIX', 'AEIRaval', 'ALDI', 'ALSA', 'AMB', 'AMB (Area Metropolitana de Barcelona)', 'AMB Electrolineres', 'AMT (Autoritat Metropolitana del Transport)', 'ARTespaña', 'ATTIQ Brothers S.L.', 'AUDENIS S.L.', 'AVE', 'Abanca', 'Abba Hoteles', 'Acadèmia Cultura, S.L.', 'Acauto', 'Acciona Energía', 'Activitats i realitats S.L.', 'Ada Cuscó Pérez', 'Addicted', 'Adeslas', 'Adif', 'Adoración Huertas Ruz', 'Agencia Estatal de Administración Tributaría', 'Agu-Punt S.L', 'Aigües de Barcelona', 'Ajntament de Barcelona', 'Ajuntament El Prat del Llobregat', 'Ajuntament Sant Boi de Llobregat', "Ajuntament d'El Prat del Llobregat", "Ajuntament d'Esplugues", "Ajuntament d'Esplugues de Llobregat", 'Ajuntament de Badalona', 'Ajuntament de Barcelona', 'Ajuntament de Cornellà', 'Ajuntament de Cornellà de Llobregat', 'Ajuntament de El Prat de Llobregat', "Ajuntament de L'Hospitalet de Llobregat", 'Ajuntament de Sant Adrià de Besòs', 'Ajuntament de Sant Adrià del Besòs', 'Ajuntament de Sant Boi de Llobregat', 'Ajuntament de Sant Cugat del Vallès', 'Ajuntament de Sant Joan Despí', 'Ajuntament de Sant Just Desvern', 'Ajuntament de SantCugat', 'Ajuntament de Santa Coloma de Gramenet', "Ajuntament de l'Hospitalet de Llobregat", 'Ajuntament del Prat de Llobregat', 'Akasha Barcelona', 'Al Sur Café', 'Alain Afflelou', 'Alcampo S.A.', 'Aldi', 'Alex', 'Alexis Fasoli- unique handmade accessories', 'Aliaga gestoria', 'Allianz', 'Alpha Publ … [línia retallada: 17,768 caràcters en total]
--- place (12 valors) ---
['city', 'city_block', 'farm', 'hamlet', 'isolated_dwelling', 'locality', 'neighbourhood', 'plot', 'quarter', 'square', 'suburb', 'town']
--- population (42 valors) ---
['10244', '11375', '123250', '13141', '1353', '13902', '1442', '15379', '15936', '16666', '1713247', '18421', '20179', '21045', '21917', '2260', '24802', '269185', '2733', '2818', '28278', '292161', '29457', '30010', '3039', '326', '32775', '33390', '3348', '35627', '3633', '38980', '4401', '47028', '48424', '4846', '4961', '5627', '65980', '6825', '7420', '78614']
--- power (10 valors) ---
['catenary_mast', 'generator', 'insulator', 'pole', 'portal', 'substation', 'terminal', 'tower', 'transformer', 'yes']
--- public_transport (3 valors) ---
['platform', 'station', 'stop_position']
--- railway (22 valors) ---
['buffer_stop', 'construction', 'crossing', 'crossing;tram_crossing', 'entrance', 'gauge_conversion', 'halt', 'junction', 'level_crossing', 'milestone', 'proposed', 'railway_crossing', 'signal', 'signal;tram_crossing', 'station', 'stop', 'subway_entrance', 'switch', 'train_station_entrance', 'tram_crossing', 'tram_level_crossing', 'tram_stop']
--- ref (7799 valors) ---
['0', '00', '000041', '000064', '000084', '000085', '000088', '000089', '000090', '000091', '000092', '000108', '000151', '000153', '000163', '000185', '000191', '000194', '000203', '000276', '000324', '000329', '000334', '000352', '000353', '000354', '000355', '000357', '000358', '000407', '000408', '000470', '000472', '000506', '000536', '000537', '000581', '000585', '000590', '000591', '000592', '000595', '000597', '000598', '000599', '000609', '000632', '000637', '000642', '000643', '000644', '000645', '000647', '000648', '000659', '000663', '000666', '000671', '000673', '000674', '000675', '000676', '000678', '000679', '000728', '000729', '000748', '000771', '000786', '000821', '000831', '000838', '000854', '000868', '000879', '000883', '000893', '000895', '000899', '000902', '000903', '000904', '000905', '000906', '000916', '000917', '000967', '000968', '001', '001014', '001015', '001016', '001017', '001018', '001034', '001042', '001043', '001044', '001052', '001053', '001054', '001075', '001097', '001100', '001101', '001102', '001152', '001153', '001155', '001156', '001157', '001197', '001198', '001199', '001200', '001201', '001202', '001203', '001209', '001211', '001212', '001240', '001275', '001303', '001336', '001348', '001361', '001411', '001434', '001439', '001442', '001443', '001456', '001458', '001459', '001460', '001461', '001463', '001485', '001486', '001550', '001551', '001553', '001611', '001612', '001613', '001633', '001653', '001654', '001655', '001656', ' … [línia retallada: 73,653 caràcters en total]
--- religion (11 valors) ---
['buddhist', 'christian', 'hindu', 'jewish', 'mahikari', 'muslim', 'none', 'scientologist', 'sikh', 'spiritualist', 'unitarian_universalist']
--- service (6 valors) ---
['dealer', 'luggage storage', 'parts;repair;tyres', 'repair', 'repair;dealer', 'repair;tyres']
--- shop (203 valors) ---
['accessories', 'agrarian', 'alcohol', 'anime', 'antiques', 'appliance', 'art', 'baby_goods', 'bag', 'bakery', 'bathroom_furnishing', 'beauty', 'bed', 'beverages', 'bicycle', 'bicycle_repair', 'bikes', 'boat', 'boat_parts', 'bookmaker', 'books', 'boutique', 'bus_tickets', 'butcher', 'butcher;cheese', 'camera', 'candles', 'cannabis', 'car', 'car;car_repair', 'car_parts', 'car_repair', 'carpet', 'catalogue', 'charcutier;cheese;wine;butcher', 'charity', 'cheese', 'chemist', 'chocolate', 'clothes', 'coffee', 'collector', 'computer', 'confectionery', 'confectionery;ice_cream', 'convenience', 'copyshop', 'copyshop;books', 'cosmetics', 'craft', 'curtain', 'dairy', 'deli', 'delivery', 'department_store', 'dog_wash', 'doityourself', 'doors', 'dry_cleaning', 'e-cigarette', 'electric_scooter', 'electric_supplies', 'electrical', 'electronics', 'erotic', 'estate_agent', 'fabric', 'farm', 'fashion_accessories', 'fishing', 'flooring', 'florist', 'food', 'frame', 'frozen_food', 'funeral_directors', 'furniture', 'galician', 'games', 'garden_centre', 'gas', 'general', 'gift', 'glaziery', 'gold_buyer', 'greengrocer', 'greengrocer;health_food', 'grocery', 'haberdashery', 'hairdresser', 'hairdresser_supply', 'hammock', 'hardware', 'head_shop', 'health_food', 'hearing_aids', 'herbalist', 'hifi', 'honey', 'hookah', 'household_linen', 'household_supply_store', 'houseware', 'hvac', 'ice_cream', 'interior_decoration', 'jewelry', 'junk_yard', 'kiosk', 'kitchen', 'knives', 'laundry', 'leather', 'lightin … [línia retallada: 2,690 caràcters en total]
--- sport (77 valors) ---
['aikido', 'badminton;basketball;table_tennis', 'barre', 'basketball', 'basketball;multi', 'basketball;soccer', 'basketball;volleyball;futsal;handball', 'beachvolleyball', 'billiard;snooker', 'billiards', 'billiards;darts', 'billiards;table_soccer;darts', 'board_games', 'boules', 'bowls', 'boxing', 'capoiera', 'castells', 'chess', 'climbing', 'climbing;crossfit', 'climbing;orienteering;swimming;hiking', 'climbing;scuba_diving;skiing', 'crossfit', 'cycling', 'dog_agility', 'equestrian', 'exercice', 'exercise', 'fencing', 'fitness', 'fitness;bodybuilding;boxing;mixed_martial_arts;brazilian_jiu-jitsu;muay_thai;k1;kickboxing', 'fitness;swimming', 'fitness;swimming;gymnastics;yoga;multi', 'footpong', 'futtoc', 'golf', 'gymnastics', 'gymnastics;dance;acrobatycs', 'hiking', 'judo', 'karate', 'karate;yoga;kendo', 'kayaking', 'kickboxing', 'lucha;boxeo;mma;muai_thai', 'martial_arts', 'martial_arts;fitness', 'muay_thai', 'multi', 'no', 'orienteering', 'padel', 'paintball', 'pilates', 'rc_car', 'roller_skating', 'running', 'running;fitness', 'sailing', 'scuba_diving;apnea', 'shooting', 'skateboard', 'skating', 'soccer', 'soccer;basketball', 'soccer;domino', 'sup;skateboard', 'surfing;skate;snowboard', 'swimming', 'swimming;fitness', 'table_tennis', 'taekwondo;aikido;kickboxing;boxing', 'teakwondo', 'yoga', 'yoga;stand_up_paddle_surf;sup_yoga', 'yoga;sup']
--- surface (14 valors) ---
['asphalt', 'compacted', 'concrete', 'concrete:plates', 'dirt', 'grass', 'ground', 'paved', 'paving_stones', 'plastic', 'plastichttps://aerohotel.es/', 'rubber', 'sand', 'wood']
--- tourism (16 valors) ---
['anchor', 'apartment', 'artwork', 'attraction', 'caravan_site', 'chalet', 'gallery', 'guest_house', 'hostel', 'hotel', 'information', 'motel', 'museum', 'picnic_site', 'viewpoint', 'winery']
--- tower:type (9 valors) ---
['bell_tower', 'climbing', 'communication', 'firefighter_training', 'lighting', 'observation', 'pagoda', 'ventilation', 'watchtower']
--- tunnel (1 valors) ---
['yes']
--- water (1 valors) ---
['pond']
--- waterway (6 valors) ---
['fuel', 'sewer', 'stream_end', 'turning_point', 'waterfall', 'weir']
--- width (5 valors) ---
['0.1', '0.10', '0.15', '6', '9.26']
```

#### Veure taula "planet_osm_roads"

**Cel·la 18** — `all_cols = q("""`

```text
(9321, 30)
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 9321 entries, 0 to 9320
Data columns (total 30 columns):
 #   Column            Non-Null Count  Dtype 
---  ------            --------------  ----- 
 0   osm_id            9321 non-null   int64 
 1   access            402 non-null    object
 2   admin_level       460 non-null    object
 3   bicycle           2249 non-null   object
 4   bridge            471 non-null    object
 5   boundary          460 non-null    object
 6   construction      84 non-null     object
 7   covered           172 non-null    object
 8   cutting           19 non-null     object
 9   embankment        11 non-null     object
 10  foot              2067 non-null   object
 11  highway           6451 non-null   object
 12  historic          1 non-null      object
 13  horse             39 non-null     object
 14  junction          480 non-null    object
 15  layer             1675 non-null   object
 16  name              6222 non-null   object
 17  oneway            5995 non-null   object
 18  operator          2188 non-null   object
 19  place             41 non-null     object
 20  population        60 non-null     object
 21  public_transport  100 non-null    object
 22  railway           2414 non-null   object
 23  ref               3012 non-null   object
 24  service           1056 non-null   object
 25  surface           6039 non-null   object
 26  toll              69 non-null     object
 27  tunnel            1123 non-null   object
 28  width             1094 non-null   object
 29  z_order           9321 non-null   int64 
dtypes: int64(2), object(28)
memory usage: 2.1+ MB
--- osm_id (9291 valors) ---
[-10401698, -10401708, -10401733, -10401782, -10401792, -10401822, -10401944, -10402638, -10402653, -10402659, -10402685, -10402691, -10402697, -10402753, -10402824, -10402859, -10402904, -10402940, -10402964, -11860780, -11860781, -11860782, -11860783, -11860785, -12014109, -12014110, -12014111, -12014112, -12015720, -12015721, -12025203, -12025204, -12025205, -12025206, -12025207, -12026405, -12035733, -12035734, -12035735, -12035736, -12035737, -13714576, -13714577, -13714578, -13714579, -13714580, -13714581, -16028943, -16028944, -16028945, -16028946, -16028947, -16028948, -16028949, -16028950, -16028978, -16028979, -16028980, -16029012, -16029013, -16029014, -16029015, -16029043, -16029044, -20452267, -20452268, -20452269, -20452270, -20452271, -20452273, -20665226, -20665621, -20666036, -20666037, -20666204, -20666205, -20670412, -20670413, -20670414, -20670415, -21021364, -21235903, -2350067, -2417889, -2809457, -3008998, -339968, -339972, -343436, -343449, -345401, -345583, -345761, -346037, -346442, -347180, -347480, -347540, -347545, -347950, -347954, -348950, -349035, -349053, -3765380, -3765489, -3765619, -3772890, -3773080, -3773133, -3775065, -3775146, -3775150, -4127652, -4127655, -4127656, -4127657, -4127729, -4127730, -4127732, -4129473, -4129474, -4129475, -4129495, -4129573, -4129574, -4129620, -4130114, -4130115, -4130116, -4130117, -4130190, -4130191, -4130192, -4132156, -4132213, -4139955, -4139956, -4139957, -4139958, -4140023, -4140024, -4140186, -4140 … [línia retallada: 103,879 caràcters en total]
--- access (5 valors) ---
['designated', 'no', 'no|no', 'psv', 'yes']
--- admin_level (7 valors) ---
['10', '11', '4', '6', '7', '8', '9']
--- bicycle (4 valors) ---
['designated', 'no', 'use_sidepath', 'yes']
--- bridge (2 valors) ---
['viaduct', 'yes']
--- boundary (1 valors) ---
['administrative']
--- construction (4 valors) ---
['minor', 'rail', 'subway', 'tram']
--- covered (2 valors) ---
['no', 'yes']
--- cutting (2 valors) ---
['right', 'yes']
--- embankment (2 valors) ---
['no', 'yes']
--- foot (3 valors) ---
['no', 'use_sidepath', 'yes']
--- highway (9 valors) ---
['busway', 'motorway', 'motorway_link', 'primary', 'primary_link', 'secondary', 'secondary_link', 'trunk', 'trunk_link']
--- historic (1 valors) ---
['railway']
--- horse (1 valors) ---
['permissive']
--- junction (2 valors) ---
['circular', 'roundabout']
--- layer (8 valors) ---
['-1', '-2', '-3', '-4', '-5', '1', '2', '3']
--- name (650 valors) ---
['Alfons el Magnànim', 'Artigues', 'Auditori | Teatre Nacional', 'Autopista Barcelona-Manresa', 'Autopista Pau Casals', "Autopista a la T2 de l'Aeroport del Prat", 'Autopista del Maresme', 'Autopista dels Túnels de Vallvidrera', 'Autovia de Castelldefels', 'Autovia de Castelldefels C-31', "Autovia de l'Ametlla", 'Autovia del Nord-est', 'Avinguda Diagonal', 'Avinguda Diagonal (central)', 'Avinguda Diagonal (lateral mar)', 'Avinguda Diagonal (lateral muntanya)', 'Avinguda Meridiana', 'Avinguda Pallaresa', 'Avinguda Ricardo Bofill i Levy', 'Avinguda Verge de Montserrat', "Avinguda d'Albert Bastardas", "Avinguda d'Alfons XIII", "Avinguda d'Eduard Maristany", 'Avinguda de Josep Tarradellas', 'Avinguda de Madrid', 'Avinguda de Montejurra', 'Avinguda de Pi i Margall', 'Avinguda de Rio de Janeiro', 'Avinguda de Roma', 'Avinguda de Sarrià', 'Avinguda de Vallcarca', 'Avinguda de Vallvidrera', 'Avinguda de Vilanova', 'Avinguda de Xile', "Avinguda de l'Alzinar", "Avinguda de l'Estatut de Catalunya", "Avinguda de l'Onze de Setembre", "Avinguda de la Granvia de l'Hospitalet", 'Avinguda de la República Argentina', 'Avinguda de la Torre Blanca', 'Avinguda del Baix Llobregat', 'Avinguda del Camp de la Bota', 'Avinguda del Carrilet', 'Avinguda del Doctor Marañón', 'Avinguda del Litoral', 'Avinguda del Maresme', 'Avinguda del Paral·lel', 'Avinguda del Santuari de Sant Josep de la Muntanya', 'Avinguda del Tibidabo', "Avinguda dels Ports d'Europa", 'Avinguda dels Quinze', 'Badalona', 'Baix Llobre … [línia retallada: 14,904 caràcters en total]
--- oneway (2 valors) ---
['no', 'yes']
--- operator (10 valors) ---
['Adif', 'Autoritat Portuària de Barcelona', 'Barcelona de Serveis Municipals', 'Consorci de la Zona Franca de Barcelona', 'FGC', 'Ferrocarrils de la Generalitat de Catalunya', 'Red Nacional de los Ferrocarriles Españoles', 'Renfe', 'TRAM', 'Transports Metropolitans de Barcelona']
--- place (3 valors) ---
['borough', 'neighbourhood', 'province']
--- population (36 valors) ---
['10538', '107858', '10930', '123250', '123614', '142598', '150888', '1713247', '173864', '174447', '187425', '21045', '2280967', '230642', '231855', '262485', '27291', '2834', '292161', '35811', '37446', '38980', '46688', '48424', '5524', '5704697', '58264', '66251', '7739758', '82532', '85317', '892260', '906', '9145', '92255', '97959']
--- public_transport (1 valors) ---
['platform']
--- railway (15 valors) ---
['abandoned', 'construction', 'disused', 'funicular', 'miniature', 'narrow_gauge', 'platform', 'platform_edge', 'proposed', 'rail', 'razed', 'subway', 'tram', 'turntable', 'ventilation_shaft']
--- ref (149 valors) ---
['050', '066', '1', '10', '11', '12', '13', '14', '15', '16', '16B', '17', '18', '19', '2', '20', '200', '21', '22', '220', '23', '238', '24', '25', '254', '256', '26', '264', '27', '270', '276', '28', '29', '3', '30', '31', '32', '33', '34', '35', '36', '37', '38', '39', '4', '40', '41', '42', '43', '44', '45', '46', '47', '48', '49', '5', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '6', '60', '61', '62', '63', '64', '65', '66', '67', '68', '69', '7', '70', '71', '72', '73', '8', '9', 'A-2', 'B-10', 'B-20', 'B-200', 'B-201', 'B-201z', 'B-22', 'B-23', 'B-25', 'B-250', 'B-250a', 'B-250b', 'B-25;C-245', 'BP-1417', 'BV-1462', 'BV-1468', 'C-16', 'C-17', 'C-17;N-150', 'C-31', 'C-31C', 'C-31LD', 'C-31LE', 'C-32', 'C-32B', 'C-33', 'C-58', 'C-58cc', 'L1', 'L10N', 'L10S', 'L11', 'L12', 'L2', 'L3', 'L4', 'L5', 'L6', 'L6;S1;S2', 'L7', 'L8;S3;S4;S8;R5;R50;R6;R60', 'L8;S3;S4;S8;S9;R5;R50;R6;R60', 'L8;S3;S9', 'L9N', 'L9N;L10N', 'L9S', 'L9S;L10S', 'N-150', 'N-340', 'N-II', 'R1;R3;R4;R7', 'R1;R3;R4;RG1', 'R1;R4', 'R1;R4;R7', 'R2;R2N;R11', 'R2;R2N;R2S;R11;R13;R14;R15;R16;R17', 'R2;R2Nord;R2Sud;R11;R13;R14;R15;R16', 'R2;R2Nord;R2Sud;R13;R14;R15;R16', 'R2;R2Sud;R13;R14;R15;R16', 'R3;R4;R7', 'R4', 'S1;S2', 'S4;S8;R5;R6;R50;R60', 'T3', 'T5;T6']
--- service (5 valors) ---
['crossover', 'driveway', 'siding', 'spur', 'yard']
--- surface (4 valors) ---
['asphalt', 'concrete', 'paved', 'paving_stones']
--- toll (2 valors) ---
['no', 'yes']
--- tunnel (3 valors) ---
['building_passage', 'no', 'yes']
--- width (32 valors) ---
['10', '10.7', '11', '11.2', '12', '13', '14', '15', '15.2', '16', '17', '18', '19.5', '2.50', '20', '21', '22', '23', '3', '3.5', '4', '5', '5.25', '5.5', '6', '7', '7.5', '7.6', '8', '8.1', '8.5', '9']
--- z_order (58 valors) ---
[-161, -162, -163, -164, -165, -171, -172, -173, -261, -262, -263, -265, -271, -272, -273, -361, -365, -371, -463, -465, -563, -565, -61, -62, -63, -64, -65, -72, -73, 0, 128, 129, 135, 139, 225, 227, 228, 229, 235, 236, 237, 238, 239, 25, 27, 28, 29, 335, 338, 339, 35, 36, 37, 38, 39, 428, 435, 438]
```

### Part 2 - Tags

**Cel·la 20** — `import json`

```text
Index(['osm_id', 'tags'], dtype='object')
```

```text
building:part                  179002
building:levels                155759
highway                        122746
name                            85479
name:ca                         81167
surface                         70428
footway                         52076
building:levels:underground     39222
oneway                          31246
lit                             30893
name:etymology:wikidata         24507
maxspeed                        20912
lanes                           19715
barrier                         11410
crossing                        10388
bicycle                          8576
crossing:markings                7314
width                            6364
foot                             6318
layer                            5834
ref                              5795
service                          5644
access                           5308
wikidata                         5153
incline                          5075
segregated                       4790
smoothness                       4620
operator                         4172
tunnel                           3931
cycleway                         3794
dtype: int64
```

### Part 3 - Parking related data

**Cel·la 22** — `parking_keys = [key for key in key_counts if key.startswith("parking")]`

```text
Conteig de claus
Conteig de claus amb valor
```

```text
[('parking:both', 1595),
 ('parking:both:restriction', 771),
 ('parking:left', 695),
 ('parking:right', 692),
 ('parking:right:orientation', 445),
 ('parking:left:restriction', 314),
 ('parking:right:fee', 295),
 ('parking:left:orientation', 282),
 ('parking:both:orientation', 223),
 ('parking:both:fee', 192),
 ('parking:right:restriction', 181),
 ('parking:left:fee', 167),
 ('parking:lane:both', 69),
 ('parking:right:access', 41),
 ('parking:right:motorcar', 39),
 ('parking:left:access', 27),
 ('parking:lane', 27),
 ('parking:condition:right', 25),
 ('parking:both:motorcar', 25),
 ('parking:both:access', 24),
 ('parking:left:motorcar', 19),
 ('parking:right:maxstay', 14),
 ('parking:condition:left', 12),
 ('parking:both:maxstay', 12),
 ('parking:lane:right', 9),
 ('parking:lane:left', 7),
 ('parking:condition:both', 7),
 ('parking:condition:right:vehicles', 7),
 ('parking:left:motorcycle', 7),
 ('parking:both:fee:conditional', 7)]
```

**Cel·la 23** — `sides = ["parking:both", "parking:left", "parking:right"]`

```text
944 0.29
```

**Cel·la 24** — `parking_keys = Counter({k: v for k, v in key_counts.items() if k.startswith("parking")})`

```text
parking:both                             1595
parking:both:restriction                  771
parking:left                              695
parking:right                             692
parking:right:orientation                 445
parking:left:restriction                  314
parking:right:fee                         295
parking:left:orientation                  282
parking:both:orientation                  223
parking:both:fee                          192
parking:right:restriction                 181
parking:left:fee                          167
parking:lane:both                          69
parking:right:access                       41
parking:right:motorcar                     39
parking:lane                               27
parking:left:access                        27
parking:both:motorcar                      25
parking:condition:right                    25
parking:both:access                        24
parking:left:motorcar                      19
parking:right:maxstay                      14
parking:condition:left                     12
parking:both:maxstay                       12
parking:lane:right                          9
parking:condition:both                      7
parking:both:fee:conditional                7
parking:condition:right:vehicles            7
parking:left:motorcycle                     7
parking:lane:left                           7
parking:left:zone                           4
parking:street_side                         3
parking:both:restriction:reason             3
parking:condition:right:maxstay             3
parking:condition:right:time_interval       3
parking:-2023                               2
parking:lane:left:parallel                  2
parking:left:restriction:reason             2
parking:capacity                            2
parking:both:staggered                      2
parking:left:maxstay                        2
parking:left:markings                       2
parking:left:authentication:disc            2
parking:right:authentication:disc           2
parking                                     2
parking:right:bus                           1
parking:right:motorcycle                    1
parking:condition:left:residents            1
parking:lanes:both                          1
parking:right:fee:conditional               1
parking:right:markings                      1
parking:side:restriction                    1
parking:lane:right:diagonal                 1
parking:left:restriction:conditional        1
dtype: int64
```

```text
--- parking:both in 1595 ways ---
tags
no             1330
yes             144
lane             85
separate         23
on_kerb           8
street_side       5
Name: count, dtype: int64
--- parking:both:restriction in 771 ways ---
tags
no_stopping     640
no_parking      129
loading_only      2
Name: count, dtype: int64
--- parking:left in 695 ways ---
tags
no              405
yes             167
lane             96
on_kerb          17
separate          5
street_side       3
half_on_kerb      2
Name: count, dtype: int64
--- parking:right in 692 ways ---
tags
yes             281
no              248
lane            139
on_kerb          15
separate          4
street_side       4
half_on_kerb      1
Name: count, dtype: int64
--- parking:right:fee in 295 ways ---
tags
no     262
yes     33
Name: count, dtype: int64
--- parking:left:restriction in 314 ways ---
tags
no_stopping     279
no_parking       34
loading_only      1
Name: count, dtype: int64
--- parking:right:orientation in 445 ways ---
tags
parallel         387
diagonal          40
perpendicular     18
Name: count, dtype: int64
--- parking:condition:right in 25 ways ---
tags
free      21
ticket     4
Name: count, dtype: int64
--- parking:lane:left in 7 ways ---
tags
no_stopping      3
parallel         2
perpendicular    1
no_parking       1
Name: count, dtype: int64
--- parking:lane:right in 9 ways ---
tags
parallel         7
perpendicular    1
no_parking       1
Name: count, dtype: int64
--- parking:both:fee in 192 ways ---
tags
no     180
yes     12
Name: count, dtype: int64
--- parking:both:orientation in 223 ways ---
tags
parallel         211
diagonal           6
perpendicular      6
Name: count, dtype: int64
--- parking:lane:both in 69 ways ---
tags
no_stopping      23
perpendicular    16
no               16
no_parking        9
parallel          3
diagonal          2
Name: count, dtype: int64
--- parking:condition:both in 7 ways ---
tags
free          3
no_parking    3
no            1
Name: count, dtype: int64
--- parking:condition:left in 12 ways ---
tags
free         8
residents    2
ticket       2
Name: count, dtype: int64
--- parking:left:orientation in 282 ways ---
tags
parallel         235
diagonal          35
perpendicular     12
Name: count, dtype: int64
--- parking:right:restriction in 181 ways ---
tags
no_stopping    157
no_parking      24
Name: count, dtype: int64
--- parking:left:fee in 167 ways ---
tags
no     152
yes     15
Name: count, dtype: int64
--- parking:right:access in 41 ways ---
tags
no    41
Name: count, dtype: int64
--- parking:right:maxstay in 14 ways ---
tags
90    14
Name: count, dtype: int64
--- parking:right:motorcar in 39 ways ---
tags
designated    39
Name: count, dtype: int64
--- parking:condition:right:maxstay in 3 ways ---
tags
90    3
Name: count, dtype: int64
--- parking:condition:right:vehicles in 7 ways ---
tags
motorcar      3
motorcycle    3
motocar       1
Name: count, dtype: int64
--- parking:condition:right:time_interval in 3 ways ---
tags
Mo-Fri 09:00-14:00;16:00-20:00    3
Name: count, dtype: int64
--- parking:left:authentication:disc in 2 ways ---
tags
yes    2
Name: count, dtype: int64
--- parking:both:access in 24 ways ---
tags
no    24
Name: count, dtype: int64
--- parking:both:maxstay in 12 ways ---
tags
90            10
10 minutes     2
Name: count, dtype: int64
--- parking:both:motorcar in 25 ways ---
tags
designated    25
Name: count, dtype: int64
--- parking:left:access in 27 ways ---
tags
no         26
private     1
Name: count, dtype: int64
--- parking:left:maxstay in 2 ways ---
tags
90            1
30 minutes    1
Name: count, dtype: int64
--- parking:left:motorcar in 19 ways ---
tags
designated    19
Name: count, dtype: int64
--- parking:side:restriction in 1 ways ---
tags
no_parking    1
Name: count, dtype: int64
--- parking:-2023 in 2 ways ---
tags
surface    2
Name: count, dtype: int64
--- parking:lane in 27 ways ---
tags
no_parking     23
no_stopping     3
no              1
Name: count, dtype: int64
--- parking:right:fee:conditional in 1 ways ---
tags
yes @ (Mo-Fr 09:00-20:00)    1
Name: count, dtype: int64
--- parking:lane:right:diagonal in 1 ways ---
tags
on_kerb    1
Name: count, dtype: int64
--- parking:both:restriction:reason in 3 ways ---
tags
turnaround    2
narrow        1
Name: count, dtype: int64
--- parking:right:markings in 1 ways ---
tags
yes    1
Name: count, dtype: int64
--- parking:capacity in 2 ways ---
tags
13    2
Name: count, dtype: int64
--- parking:both:staggered in 2 ways ---
tags
yes    2
Name: count, dtype: int64
--- parking:street_side in 3 ways ---
tags
no    3
Name: count, dtype: int64
--- parking:left:markings in 2 ways ---
tags
yes    2
Name: count, dtype: int64
--- parking:left:zone in 4 ways ---
tags
ticket    4
Name: count, dtype: int64
--- parking:condition:left:residents in 1 ways ---
tags
ticket    1
Name: count, dtype: int64
--- parking:lanes:both in 1 ways ---
tags
no_stopping    1
Name: count, dtype: int64
--- parking:left:motorcycle in 7 ways ---
tags
designated    7
Name: count, dtype: int64
--- parking in 2 ways ---
tags
underground    2
Name: count, dtype: int64
--- parking:lane:left:parallel in 2 ways ---
tags
street_side    2
Name: count, dtype: int64
--- parking:both:fee:conditional in 7 ways ---
tags
yes @ (Mo-Fr 09:00-14:00,16:00-20:00)    7
Name: count, dtype: int64
--- parking:right:authentication:disc in 2 ways ---
tags
yes    2
Name: count, dtype: int64
--- parking:right:motorcycle in 1 ways ---
tags
designated    1
Name: count, dtype: int64
--- parking:left:restriction:reason in 2 ways ---
tags
narrow          1
loading_zone    1
Name: count, dtype: int64
--- parking:right:bus in 1 ways ---
tags
designated    1
Name: count, dtype: int64
--- parking:left:restriction:conditional in 1 ways ---
tags
loading_only @ (Mo-Fr 08:00-13:00,16:00-20:00)    1
Name: count, dtype: int64
```

**Cel·la 25** — `print(tags_df["tags"].apply(lambda d: d.get("parking:both")).value_counts())`

```text
tags
no             1330
yes             144
lane             85
separate         23
on_kerb           8
street_side       5
Name: count, dtype: int64
tags
no              405
yes             167
lane             96
on_kerb          17
separate          5
street_side       3
half_on_kerb      2
Name: count, dtype: int64
tags
yes             281
no              248
lane            139
on_kerb          15
separate          4
street_side       4
half_on_kerb      1
Name: count, dtype: int64
```

### Map

**Cel·la 28** — `q_ = "SELECT osm_id, way FROM planet_osm_line WHERE highway IS NOT NULL"`

```text
Duplicated osm_id: 0
       osm_id                                                          way
0  1357895472  LINESTRING (247873.451 5081576.825, 247875.066 5081588.5...
1   373725474  LINESTRING (247884.45 5081678.41, 247883.125 5081669.095...
2  1545716448  LINESTRING (247873.451 5081576.825, 247870.691 5081569.7...
3  1357895473  LINESTRING (247873.451 5081576.825, 247876.357 5081570.1...
4  1413299775  LINESTRING (247877.058 5081511.073, 247874.008 5081505.6...
EPSG:3857
(122746, 2)
```

**Cel·la 29** — `map_df = gdf[["osm_id", "way"]].merge(tags_df[["osm_id", "has_parking"]], on="osm_id", how="inner")`

```text
       osm_id                                                          way  \
0  1357895472  LINESTRING (247873.451 5081576.825, 247875.066 5081588.5...   
1   373725474  LINESTRING (247884.45 5081678.41, 247883.125 5081669.095...   
2  1545716448  LINESTRING (247873.451 5081576.825, 247870.691 5081569.7...   
3  1357895473  LINESTRING (247873.451 5081576.825, 247876.357 5081570.1...   
4  1413299775  LINESTRING (247877.058 5081511.073, 247874.008 5081505.6...   

   has_parking    length_m  
0        False   70.545367  
1        False  147.082330  
2        False   19.067385  
3        False  103.336552  
4        False   23.049835
```

**Cel·la 30** — `fig, ax = plt.subplots(figsize=(12, 12))`

![Cel·la 30](figures/cell_30_1.png)

# Map points data

### Part 1 - Places

**Cel·la 33** — `df_p = gpd.read_postgis("SELECT * FROM planet_osm_point", engine, geom_col="way").dropna(axis=1, how`

```text
(405065, 51)
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 405065 entries, 0 to 405064
Data columns (total 51 columns):
 #   Column            Non-Null Count   Dtype 
---  ------            --------------   ----- 
 0   access            11442 non-null   object
 1   addr:housename    68 non-null      object
 2   addr:housenumber  126149 non-null  object
 3   aerialway         18 non-null      object
 4   amenity           42365 non-null   object
 5   barrier           9006 non-null    object
 6   bicycle           3697 non-null    object
 7   brand             3888 non-null    object
 8   building          168 non-null     object
 9   capital           141 non-null     object
 10  construction      21 non-null      object
 11  covered           2798 non-null    object
 12  denomination      66 non-null      object
 13  disused           14 non-null      object
 14  ele               500 non-null     object
 15  foot              1292 non-null    object
 16  generator:source  7 non-null       object
 17  highway           77954 non-null   object
 18  historic          881 non-null     object
 19  horse             34 non-null      object
 20  intermittent      6 non-null       object
 21  junction          21 non-null      object
 22  landuse           5 non-null       object
 23  layer             319 non-null     object
 24  leisure           2473 non-null    object
 25  man_made          3154 non-null    object
 26  military          3 non-null       object
 27  motorcar          58 non-null      object
 28  name              40309 non-null   object
 29  natural           121461 non-null  object
 30  office            2607 non-null    object
 31  oneway            3 non-null       object
 32  operator          13655 non-null   object
 33  place             389 non-null     object
 34  population        42 non-null      object
 35  power             2225 non-null    object
 36  public_transport  8486 non-null    object
 37  railway           3752 non-null    object
 38  ref               13123 non-null   object
 39  religion          120 non-null     object
 40  service           7 non-null       object
 41  shop              11377 non-null   object
 42  sport             553 non-null     object
 43  surface           217 non-null     object
 44  tourism           3587 non-null    object
 45  tower:type        149 non-null     object
 46  tunnel            1 non-null       object
 47  water             1 non-null       object
 48  waterway          17 non-null      object
 49  width             8 non-null       object
 50  tags              405065 non-null  object
dtypes: object(51)
memory usage: 157.6+ MB
```

```text
category                               amenity  \
rank                                             
0                                 bench (7728)   
1                             recycling (6179)   
2                            restaurant (4192)   
3                       bicycle_parking (3395)   
4                          waste_basket (3210)   
5                        drinking_water (2306)   
6                                  cafe (1758)   
7                              pharmacy (1274)   
8                      parking_entrance (1252)   
9                                   bar (1188)   
10                        waste_disposal (944)   
11                             fast_food (757)   
12                        bicycle_rental (731)   
13                       vending_machine (709)   
14                                   pub (584)   
15                                  bank (505)   
16                               parking (428)   
17                              post_box (420)   
18                               toilets (346)   
19                                  taxi (298)   
20                      community_centre (273)   
21                               shelter (254)   
22                                   atm (236)   
23                               dentist (212)   
24                      charging_station (195)   
25                    motorcycle_parking (177)   
26                             ice_cream (165)   
27                                clinic (151)   
28                       social_facility (143)   
29                               doctors (136)   
30                                school (129)   
31                              grit_bin (110)   
32                          kindergarten (101)   
33                       place_of_worship (98)   
34                               fountain (92)   
35                        language_school (88)   
36                                   fuel (84)   
37                             veterinary (83)   
38                         driving_school (75)   
39                                  clock (70)   
40                            post_office (67)   
41                                theatre (66)   
42                                library (65)   
43                              nightclub (64)   
44                                 shower (57)   
45                              telephone (55)   
46                            arts_centre (54)   
47                                college (52)   
48                       ticket_validator (39)   
49                               car_wash (37)   
50                                 studio (35)   
51                           music_school (34)   
52                          parking_space (30)   
53                             university (28)   
54                       bureau_de_change (26)   
55                             car_rental (26)   
56                          social_centre (26)   
57                         compressed_air (25)   
58                          internet_cafe (25)   
59                          parcel_locker (22)   
60                                   dojo (20)   
61                         luggage_locker (20)   
62                           events_venue (19)   
63                                 cinema (19)   
64                 bicycle_repair_station (17)   
65                                 police (17)   
66                               gambling (16)   
67                            water_point (16)   
68                         ferry_terminal (16)   
69                        public_bookcase (13)   
70                           loading_dock (12)   
71                     research_institute (12)   
72                            marketplace (11)   
73                         dancing_school (11)   
74                                lounger (11)   
75                                  table (10)   
76                          money_transfer (9)   
77                              post_depot (9)   
78                         coworking_space (9)   
79                             prep_school (8)   
80                          sailing_school (8)   
81                               dormitory (8)   
82                              food_court (7)   
83                          vacuum_cleaner (7)   
84                             toy_library (7)   
85                             dive_centre (6)   
86                               childcare (6)   
87                                hospital (6)   
88                      vehicle_inspection (6)   
89                            parking_exit (5)   
90                                 brothel (5)   
91                             photo_booth (5)   
92                                  locker (4)   
93                                training (4)   
94                              courthouse (4)   
95                            nursing_home (4)   
96                          watering_place (4)   
97                        rehearsal_studio (3)   
98                       exhibition_centre (3)   
99                               stripclub (3)   
100                                  fixme (3)   
101                      conference_centre (3)   
102                                archive (3)   
103                      motorcycle_rental (3)   
104                            boat_rental (3)   
105                          hookah_lounge (2)   
106                                hydrant (2)   
107                            bus_station (2)   
108                           boat_storage (2)   
109                                 casino (2)   
110                            weighbridge (2)   
111                                    bbq (2)   
112                       security_control (1)   
113                   lost_property_office (1)   
114                              monastery (1)   
115                                  signs (1)   
116                             love_hotel (1)   
117                         scooter_rental (1)   
118                  sanitary_dump_station (1)   
119                              relay_box (1)   
120                            planetarium (1)   
121                                  piano (1)   
122                            music_venue (1)   
123                               pastries (1)   
124                                 office (1)   
125                             letter_box (1)   
126                           funeral_home (1)   
127                                kitchen (1)   
128                            car_sharing (1)   
129       community_centre;social_facility (1)   
130                               coliving (1)   
131                                company (1)   
132                             biergarten (1)   
133            bicycle_rental;left_luggage (1)   
134                                   bell (1)   
135                          beauty_school (1)   
136                             apartments (1)   
137                   kick-scooter_parking (1)   
138                            karaoke_box (1)   
139                          hitching_post (1)   
140                                grocery (1)   
141                               freeshop (1)   
142                           dance_school (1)   
143                       flight_attendant (1)   
144                           fire_station (1)   
145                          events_centre (1)   
146                          dressing_room (1)   
147                         stock_exchange (1)   
148                            surf_school (1)   
149                             aparthotel (1)   
150                              warehouse (1)   
151                                   wifi (1)   
152                                  union (1)   
153                               tutoring (1)   
154                               townhall (1)   
155                              therapist (1)   
156                                    tap (1)   
157                          swingers club (1)   
158                         animal_shelter (1)   
159                                              
160                                              
161                                              
162                                              
163                                              
164                                              
165                                              
166                                              
167                                              
168                                              
169                                              
170                                              
171                                              
172                                              
173                                              
174                                              
175                                              
176                                              
177                                              
178                                              
179                                              
180                                              
181                                              
182                                              
183                                              
184                                              
185                                              
186                                              
187                                              
188                                              
189                                              
190                                              
191                                              
192                                              
193                                              
194                                              
195                                              
196                                              
197                                              
198                                              
199                                              
200                                              
201                                              
202                                              

category                                       office  \
rank                                                    
0                                       company (779)   
1                                  estate_agent (283)   
2                                        lawyer (236)   
3                                    government (191)   
4                                   association (167)   
5                                     insurance (107)   
6                                    consulting (100)   
7                                     diplomatic (88)   
8                                            ngo (63)   
9                                             it (57)   
10                                     coworking (51)   
11                                     architect (46)   
12                            advertising_agency (33)   
13                                    accountant (23)   
14                       educational_institution (20)   
15                             telecommunication (19)   
16                                    foundation (19)   
17                                   tax_advisor (18)   
18                                      research (18)   
19                               political_party (18)   
20                                        notary (17)   
21                                    investment (16)   
22                                        vacant (14)   
23                           property_management (13)   
24                                  travel_agent (13)   
25                                graphic_design (12)   
26                                     therapist (12)   
27                             employment_agency (11)   
28                               human_resources (10)   
29                                      financial (8)   
30                                          union (8)   
31                             investment_advisor (6)   
32                                      publisher (6)   
33                           private_investigator (6)   
34                                            yes (6)   
35                              financial_advisor (5)   
36                                     translator (5)   
37                                      newspaper (5)   
38                                       engineer (5)   
39                                interior_design (4)   
40                           financial_consulting (4)   
41                                debt_collection (4)   
42                                 moving_company (4)   
43                             consulting_finance (4)   
44                           construction_company (4)   
45                                       religion (3)   
46                                       software (3)   
47                                    engineering (3)   
48                                energy_supplier (3)   
49                                          audit (3)   
50                                        courier (2)   
51                               consulting_legal (2)   
52                                    cooperative (2)   
53                               concert_promoter (2)   
54                                           club (2)   
55                                          guide (2)   
56                          multimedia_production (2)   
57                                    multi_media (2)   
58                               public_relations (2)   
59                                        stylist (1)   
60                                    stockbroker (1)   
61                        product_design_branding (1)   
62                                      physician (1)   
63                                          music (1)   
64                                   model_agency (1)   
65                                       military (1)   
66                                      marketing (1)   
67                                  lost_property (1)   
68                                      locksmith (1)   
69                                literary_agency (1)   
70                               insurance_broker (1)   
71                                     television (1)   
72                                           visa (1)   
73                                    video_games (1)   
74                                     university (1)   
75                                 transportation (1)   
76                                      transport (1)   
77                                    trade_union (1)   
78                                    toys_rental (1)   
79        therapist, podiatrist, speech_therapist (1)   
80                                       terapist (1)   
81                                    information (1)   
82                                        airline (1)   
83                                       Manpower (1)   
84                                        archive (1)   
85                               apartment_rental (1)   
86                                  art_appraiser (1)   
87                                        culture (1)   
88                                          craft (1)   
89                                   comunication (1)   
90                                       coaching (1)   
91                                        chamber (1)   
92                                          cargo (1)   
93                                    call_centre (1)   
94                                        builder (1)   
95                                                      
96                                                      
97                                                      
98                                                      
99                                                      
100                                                     
101                                                     
102                                                     
103                                                     
104                                                     
105                                                     
106                                                     
107                                                     
108                                                     
109                                                     
110                                                     
111                                                     
112                                                     
113                                                     
114                                                     
115                                                     
116                                                     
117                                                     
118                                                     
119                                                     
120                                                     
121                                                     
122                                                     
123                                                     
124                                                     
125                                                     
126                                                     
127                                                     
128                                                     
129                                                     
130                                                     
131                                                     
132                                                     
133                                                     
134                                                     
135                                                     
136                                                     
137                                                     
138                                                     
139                                                     
140                                                     
141                                                     
142                                                     
143                                                     
144                                                     
145                                                     
146                                                     
147                                                     
148                                                     
149                                                     
150                                                     
151                                                     
152                                                     
153                                                     
154                                                     
155                                                     
156                                                     
157                                                     
158                                                     
159                                                     
160                                                     
161                                                     
162                                                     
163                                                     
164                                                     
165                                                     
166                                                     
167                                                     
168                                                     
169                                                     
170                                                     
171                                                     
172                                                     
173                                                     
174                                                     
175                                                     
176                                                     
177                                                     
178                                                     
179                                                     
180                                                     
181                                                     
182                                                     
183                                                     
184                                                     
185                                                     
186                                                     
187                                                     
188                                                     
189                                                     
190                                                     
191                                                     
192                                                     
193                                                     
194                                                     
195                                                     
196                                                     
197                                                     
198                                                     
199                                                     
200                                                     
201                                                     
202                                                     

category                                shop             tourism  
rank                                                              
0                         supermarket (1285)  information (1661)  
1                             clothes (1142)       artwork (962)  
2                          hairdresser (866)         hotel (360)  
3                               bakery (780)        hostel (138)  
4                          convenience (636)     viewpoint (133)  
5                          greengrocer (346)      apartment (75)  
6                               beauty (296)         museum (62)  
7                                shoes (257)    picnic_site (59)  
8                              jewelry (221)    guest_house (49)  
9                                books (221)     attraction (44)  
10                            optician (184)        gallery (35)  
11                                gift (181)          winery (4)  
12                             butcher (179)    caravan_site (2)  
13                              vacant (172)          anchor (1)  
14                          car_repair (165)          chalet (1)  
15                       variety_store (152)           motel (1)  
16                           furniture (145)                      
17                             florist (143)                      
18                             laundry (135)                      
19                        mobile_phone (128)                      
20                               kiosk (126)                      
21                             tobacco (121)                      
22                            hardware (120)                      
23                             bicycle (113)                      
24                             lottery (112)                      
25                              pastry (108)                      
26                           newsagent (104)                      
27                            cosmetics (96)                      
28                              chemist (89)                      
29                        travel_agency (88)                      
30                             copyshop (87)                      
31                                  car (85)                      
32                           stationery (81)                      
33                          electronics (77)                      
34                        confectionery (75)                      
35                               sports (74)                      
36                           motorcycle (66)                      
37                                  pet (62)                      
38                  interior_decoration (58)                      
39                                 toys (57)                      
40                                  bag (53)                      
41                              seafood (53)                      
42                               tattoo (50)                      
43                                 deli (50)                      
44                            houseware (49)                      
45                                 wine (47)                      
46                               coffee (47)                      
47                          frozen_food (46)                      
48                  fashion_accessories (46)                      
49                            perfumery (45)                      
50                                photo (42)                      
51                             computer (42)                      
52                                  bed (41)                      
53                              alcohol (40)                      
54                            herbalist (38)                      
55                    telecommunication (37)                      
56                               ticket (36)                      
57                                  art (34)                      
58                               tailor (34)                      
59                              massage (34)                      
60                                craft (31)                      
61                       storage_rental (31)                      
62                               erotic (29)                      
63                    motorcycle_repair (29)                      
64                          second_hand (27)                      
65                             cannabis (26)                      
66                       medical_supply (26)                      
67                   musical_instrument (26)                      
68                                music (25)                      
69                         dry_cleaning (25)                      
70                         doityourself (24)                      
71                               fabric (24)                      
72                            chocolate (23)                      
73                            locksmith (23)                      
74                            appliance (22)                      
75                              grocery (21)                      
76                         estate_agent (21)                      
77                                paint (21)                      
78                               sewing (21)                      
79                         haberdashery (19)                      
80                            car_parts (19)                      
81                     department_store (17)                      
82                         pet_grooming (16)                      
83                              curtain (16)                      
84                               rental (16)                      
85                              kitchen (16)                      
86                            collector (15)                      
87                         hearing_aids (15)                      
88                nutrition_supplements (15)                      
89                                  tea (15)                      
90                              general (14)                      
91                            beverages (13)                      
92                                games (12)                      
93                          shoe_repair (12)                      
94                               repair (11)                      
95                              watches (11)                      
96                           baby_goods (11)                      
97                              outdoor (11)                      
98                             lighting (11)                      
99                           electrical (10)                      
100                     household_linen (10)                      
101                                hifi (10)                      
102                         video_games (10)                      
103                                  yes (9)                      
104                             antiques (9)                      
105                          printer_ink (9)                      
106                                trade (8)                      
107                                tyres (8)                      
108                                model (8)                      
109                          health_food (8)                      
110             mobile_phone_accessories (8)                      
111                                 farm (8)                      
112                           pawnbroker (7)                      
113                   hairdresser_supply (7)                      
114                  bathroom_furnishing (7)                      
115                                party (7)                      
116                                 food (7)                      
117                                frame (7)                      
118                            bookmaker (6)                      
119                        garden_centre (6)                      
120                                anime (5)                      
121                          e-cigarette (5)                      
122                             religion (5)                      
123                              charity (5)                      
124                               cheese (5)                      
125                             agrarian (5)                      
126                                skate (4)                      
127                             boutique (4)                      
128                    funeral_directors (4)                      
129                            wholesale (4)                      
130                         money_lender (4)                      
131                             printing (4)                      
132                              leather (4)                      
133                          accessories (3)                      
134                                video (3)                      
135                                dairy (3)                      
136                                pasta (3)                      
137                                 mall (2)                      
138                              fishing (2)                      
139                         pyrotechnics (2)                      
140                                tiles (2)                      
141                           gold_buyer (2)                      
142                              psychic (2)                      
143                               hookah (2)                      
144                              pottery (2)                      
145                            catalogue (2)                      
146                               carpet (2)                      
147                       car;car_repair (2)                      
148                              outpost (2)                      
149                                doors (2)                      
150                       vacuum_cleaner (2)                      
151                                 nuts (2)                      
152                        ship_chandler (1)                      
153                            printshop (1)                      
154                         scuba_diving (1)                      
155                 scientific_equipment (1)                      
156                        radiotechnics (1)                      
157                          bus_tickets (1)                      
158                         window_blind (1)                      
159                                 wool (1)                      
160                                 yoga (1)                      
161                              weapons (1)                      
162                         watch_repair (1)                      
163                          spare_parts (1)                      
164                          orthopedics (1)                      
165                               stairs (1)                      
166                            tableware (1)                      
167                            tool_hire (1)                      
168                      training_centre (1)                      
169                              medical (1)                      
170              optician;medical_supply (1)                      
171                             delivery (1)                      
172                             dog_wash (1)                      
173                     electric_scooter (1)                      
174                    electric_supplies (1)                      
175                             flooring (1)                      
176                       copyshop;books (1)                      
177                       butcher;cheese (1)                      
178                               camera (1)                      
179                              candles (1)                      
180                                 boat (1)                      
181                                bikes (1)                      
182                       bicycle_repair (1)                      
183       charcutier;cheese;wine;butcher (1)                      
184              confectionery;ice_cream (1)                      
185                             galician (1)                      
186                                  gas (1)                      
187                         manualidades (1)                      
188                                 maps (1)                      
189                           boat_parts (1)                      
190                     military_surplus (1)                      
191                     mobility_scooter (1)                      
192           motorbike rent and travels (1)                      
193                             glaziery (1)                      
194                                honey (1)                      
195              greengrocer;health_food (1)                      
196                              hammock (1)                      
197                            head_shop (1)                      
198               household_supply_store (1)                      
199                               knives (1)                      
200                                 hvac (1)                      
201                            ice_cream (1)                      
202                            junk_yard (1)
```

**Cel·la 34** — `tags_point = q("SELECT osm_id, tags FROM planet_osm_point")`

```text
addr:street                  127439
addr:housenumber             126149
natural                      121461
highway                       77954
addr:postcode                 59199
entrance                      44281
amenity                       42365
name                          40309
crossing                      28825
addr:city                     19713
tactile_paving                16378
denotation                    14845
leaf_type                     13981
operator                      13655
ref                           13123
crossing:markings             12711
species                       12358
genus                         11648
access                        11442
shop                          11377
name:ca                        9217
barrier                        9006
leaf_cycle                     8708
public_transport               8486
website                        8414
operator:wikidata              7808
bus                            7645
capacity                       7397
wheelchair                     7035
crossing:signals               7002
opening_hours                  6991
route_ref                      6951
button_operated                6943
object:city                    6846
ownership                      6809
species:ca                     6480
check_date                     6373
recycling_type                 6188
species:wikidata               6064
network                        5420
species:wikipedia              5298
phone                          4897
traffic_signals:direction      4860
object:street                  4737
traffic_signals:vibration      4696
operator:short                 4579
backrest                       4536
traffic_signals:sound          4413
crossing:island                4371
kerb                           4234
brand                          3888
railway                        3752
brand:wikidata                 3721
bicycle                        3697
tourism                        3587
material                       3250
man_made                       3154
cuisine                        3136
fee                            3124
covered                        2798
dtype: int64
```

```text
--- amenity (42365 points, 159 values) ---
amenity
bench                 7728
recycling             6179
restaurant            4192
bicycle_parking       3395
waste_basket          3210
drinking_water        2306
cafe                  1758
pharmacy              1274
parking_entrance      1252
bar                   1188
waste_disposal         944
fast_food              757
bicycle_rental         731
vending_machine        709
pub                    584
bank                   505
parking                428
post_box               420
toilets                346
taxi                   298
community_centre       273
shelter                254
atm                    236
dentist                212
charging_station       195
motorcycle_parking     177
ice_cream              165
clinic                 151
social_facility        143
doctors                136
school                 129
grit_bin               110
kindergarten           101
place_of_worship        98
fountain                92
language_school         88
fuel                    84
veterinary              83
driving_school          75
clock                   70
Name: count, dtype: int64
--- shop (11377 points, 203 values) ---
shop
supermarket            1285
clothes                1142
hairdresser             866
bakery                  780
convenience             636
greengrocer             346
beauty                  296
shoes                   257
jewelry                 221
books                   221
optician                184
gift                    181
butcher                 179
vacant                  172
car_repair              165
variety_store           152
furniture               145
florist                 143
laundry                 135
mobile_phone            128
kiosk                   126
tobacco                 121
hardware                120
bicycle                 113
lottery                 112
pastry                  108
newsagent               104
cosmetics                96
chemist                  89
travel_agency            88
copyshop                 87
car                      85
stationery               81
electronics              77
confectionery            75
sports                   74
motorcycle               66
pet                      62
interior_decoration      58
toys                     57
Name: count, dtype: int64
--- highway (77954 points, 25 values) ---
highway
crossing                    32313
street_lamp                 30070
traffic_signals              8246
bus_stop                     3772
give_way                     1598
stop                          760
elevator                      424
milestone                     242
speed_camera                  155
motorway_junction             147
turning_circle                124
speed_display                  53
turning_loop                   12
traffic_mirror                  9
traffic_signals;crossing        8
traffic_sign                    5
rest_area                       4
passing_place                   3
steps                           3
footway                         1
proposed                        1
trailhead                       1
crossing;traffic_signals        1
ladder                          1
crossing;stop                   1
Name: count, dtype: int64
--- barrier (9006 points, 28 values) ---
barrier
kerb                     4261
gate                     2432
bollard                  1466
lift_gate                 254
chain                     203
block                      83
planter                    73
entrance                   69
height_restrictor          50
jersey_barrier             19
yes                        14
cycle_barrier              12
bar                        12
turnstile                   8
flowerpot                   7
swing_gate                  6
step                        6
fence                       6
rope                        5
toll_booth                  4
cattle_grid                 3
sliding_gate                3
log                         3
full-height_turnstile       2
wall                        2
barrier_board               1
wicket_gate                 1
sally_port                  1
Name: count, dtype: int64
--- public_transport (8486 points, 3 values) ---
public_transport
stop_position    4448
platform         3821
station           217
Name: count, dtype: int64
--- tourism (3587 points, 16 values) ---
tourism
information     1661
artwork          962
hotel            360
hostel           138
viewpoint        133
apartment         75
museum            62
picnic_site       59
guest_house       49
attraction        44
gallery           35
winery             4
caravan_site       2
chalet             1
anchor             1
motel              1
Name: count, dtype: int64
--- office (2607 points, 95 values) ---
office
company                    779
estate_agent               283
lawyer                     236
government                 191
association                167
insurance                  107
consulting                 100
diplomatic                  88
ngo                         63
it                          57
coworking                   51
architect                   46
advertising_agency          33
accountant                  23
educational_institution     20
foundation                  19
telecommunication           19
research                    18
tax_advisor                 18
political_party             18
notary                      17
investment                  16
vacant                      14
property_management         13
travel_agent                13
therapist                   12
graphic_design              12
employment_agency           11
human_resources             10
union                        8
financial                    8
private_investigator         6
yes                          6
investment_advisor           6
publisher                    6
translator                   5
financial_advisor            5
engineer                     5
newspaper                    5
consulting_finance           4
Name: count, dtype: int64
--- leisure (2473 points, 31 values) ---
leisure
swimming_pool                      899
playground                         391
pitch                              287
picnic_table                       274
fitness_centre                     189
outdoor_seating                    137
fitness_station                    103
sports_centre                       86
dance                               30
hackerspace                         18
sauna                                8
escape_game                          8
dog_park                             6
adult_gaming_centre                  6
sports_hall                          4
garden                               4
indoor_play                          4
amusement_arcade                     4
bowling_alley                        2
slipway                              2
common                               1
Espacio_de_ocio                      1
park                                 1
tanning_salon                        1
horse_riding                         1
flight_simulator                     1
esplai                               1
skill_game                           1
Consulting_in_Social_Innovation      1
yard                                 1
sports                               1
Name: count, dtype: int64
--- railway (3752 points, 22 values) ---
railway
switch                    962
subway_entrance           466
stop                      397
buffer_stop               315
tram_level_crossing       307
crossing                  303
tram_crossing             209
signal                    202
station                   198
level_crossing            172
tram_stop                 115
railway_crossing           47
construction               19
proposed                   14
junction                    7
train_station_entrance      4
signal;tram_crossing        3
crossing;tram_crossing      3
gauge_conversion            3
entrance                    2
milestone                   2
halt                        2
Name: count, dtype: int64
--- man_made (3154 points, 38 values) ---
man_made
surveillance            1427
water_tap                769
planter                  196
manhole                  164
tower                    122
chimney                   65
storage_tank              45
flagpole                  37
advertising               37
mast                      33
loudspeaker               31
gantry                    30
crane                     26
monitoring_station        24
fuel_pump                 21
survey_point              18
ventilation_shaft         17
water_well                14
insect_hotel              13
street_cabinet            13
antenna                   10
electric_transformer       6
column                     4
reservoir_covered          4
pole                       4
works                      4
cross                      4
soccer_goal                2
flare                      2
waterfall                  2
lighthouse                 2
utility_pole               2
wall                       1
windpump                   1
kiln                       1
geoglyph                   1
compass_rose               1
drinking_fountain          1
Name: count, dtype: int64
--- natural (121461 points, 13 values) ---
natural
tree                    120101
tree_stump                1127
spring                      82
peak                        67
shrub                       52
saddle                      20
cave_entrance                4
hill                         3
wood                         1
rock                         1
water                        1
Salvador Puig Antich         1
stone                        1
Name: count, dtype: int64
```

**Cel·la 35** — `df_places = gpd.read_postgis(`

```text
<class 'geopandas.geodataframe.GeoDataFrame'>
RangeIndex: 57160 entries, 0 to 57159
Data columns (total 17 columns):
 #   Column            Non-Null Count  Dtype   
---  ------            --------------  -----   
 0   osm_id            57160 non-null  int64   
 1   way               57160 non-null  geometry
 2   name              26014 non-null  object  
 3   amenity           42365 non-null  object  
 4   shop              11377 non-null  object  
 5   tourism           3587 non-null   object  
 6   brand             3752 non-null   object  
 7   operator          8099 non-null   object  
 8   opening_hours     6172 non-null   object  
 9   addr:street       13282 non-null  object  
 10  addr:housenumber  12069 non-null  object  
 11  phone             4104 non-null   object  
 12  website           7070 non-null   object  
 13  wheelchair        4468 non-null   object  
 14  cuisine           3100 non-null   object  
 15  name:ca           3983 non-null   object  
 16  check_date        5693 non-null   object  
dtypes: geometry(1), int64(1), object(15)
memory usage: 7.4+ MB
<class 'geopandas.geodataframe.GeoDataFrame'>
RangeIndex: 38432 entries, 0 to 38431
Data columns (total 4 columns):
 #   Column   Non-Null Count  Dtype   
---  ------   --------------  -----   
 0   osm_id   38432 non-null  int64   
 1   way      38432 non-null  geometry
 2   highway  36099 non-null  object  
 3   amenity  2350 non-null   object  
dtypes: geometry(1), int64(1), object(2)
memory usage: 1.2+ MB
<class 'geopandas.geodataframe.GeoDataFrame'>
RangeIndex: 128525 entries, 0 to 128524
Data columns (total 6 columns):
 #   Column       Non-Null Count   Dtype   
---  ------       --------------   -----   
 0   osm_id       128525 non-null  int64   
 1   way          128525 non-null  geometry
 2   street       127439 non-null  object  
 3   housenumber  126149 non-null  object  
 4   postcode     59199 non-null   object  
 5   city         19713 non-null   object  
dtypes: geometry(1), int64(1), object(4)
memory usage: 5.9+ MB
```

### Part 2 - Name and Brands

**Cel·la 37** — `type_cols = ["amenity", "shop", "tourism"]`

```text
name             45.5
opening_hours    10.8
phone             7.2
website          12.4
addr             21.1
dtype: float64
Name and opening hours: 10.3%
With all the information: 2.1%
```

```text
                  name  opening_hours  phone  website  addr     n
type                                                             
bench              0.0            0.0    0.0      0.0   0.0  7727
recycling          2.6            2.1    0.0      1.8   0.0  6177
restaurant        97.0           27.3   27.3     22.9  55.8  4188
bicycle_parking    3.7            3.2    0.0     75.9   0.2  3395
waste_basket       0.2            0.0    0.0      0.0   0.0  3210
drinking_water     0.8            0.7    0.0      0.0   0.0  2292
cafe              91.9           21.6    8.9     11.1  39.1  1671
information       37.0            0.2    0.1      1.6   1.2  1656
supermarket       95.2           38.6   13.0     20.3  41.9  1284
pharmacy          98.6           24.7    8.7      3.2  96.6  1259
parking_entrance  16.6            1.3    0.2      0.7   3.2  1251
bar               93.8           16.4   11.0      9.9  41.7  1186
clothes           96.7           17.6   11.1      9.7  50.5  1141
waste_disposal     0.4            0.0    0.0      0.0   0.0   944
artwork           40.1            0.0    0.0      1.4   0.2   944
hairdresser       87.3           19.7   14.3      4.2  42.7   866
fast_food         95.5           23.2   14.6     12.5  34.0   755
bicycle_rental    98.6            4.2    1.1     22.1   8.5   719
bakery            93.0           24.7   10.0      7.3  37.3   713
vending_machine    3.7            0.0    0.0      0.1   0.0   709
convenience       80.6           20.9    3.6      2.5  25.4   635
pub               93.1           18.1   11.4      5.5  38.6   581
bank              97.6           19.8    7.9      4.0  30.7   505
parking           59.1           17.3   10.3     20.1  23.4   428
post_box           0.5            0.0    0.0      4.0   0.0   420
hotel             96.1            5.0   31.0     44.1  62.8   358
toilets            0.3            3.5    0.0      0.0   2.0   346
greengrocer       82.4           17.1    7.5      7.2  29.2   346
taxi               1.0            0.3    0.0     88.3   1.0   298
beauty            90.5           22.6   17.2      8.4  42.9   296
community_centre  99.3           12.5   10.3     19.8  32.2   273
shoes             95.7           17.5   12.1      8.2  48.6   257
shelter           97.6            0.0    0.0      0.4   8.3   254
atm               21.6           14.8    2.1      5.9   5.1   236
books             96.4           38.0   30.8     32.1  51.1   221
jewelry           94.1            7.2   10.9      9.5  48.0   221
dentist           90.1           26.4   28.3     16.0  38.2   212
charging_station  23.6            9.2    0.5      1.0   2.1   195
optician          96.2           23.0   18.6     10.9  42.1   183
gift              86.7           13.9    8.3      7.2  39.4   180
```

**Cel·la 38** — `fig, ax = plt.subplots(figsize=(12, 12))`

![Cel·la 38](figures/cell_38_2.png)

## Polygons

**Cel·la 40** — `poly = q("SELECT osm_id, name, amenity, building, landuse, leisure, shop, tourism, access, operator,`

```text
(144747, 13)
--- amenity: 6457 polygons, 99 values ---
amenity
parking_space         2223
parking               1216
school                 651
motorcycle_parking     259
fountain               229
place_of_worship       223
community_centre       171
shelter                160
social_facility        106
kindergarten            99
restaurant              99
clinic                  86
fuel                    82
marketplace             66
university              60
parking_entrance        49
library                 49
recycling               45
police                  45
theatre                 35
hospital                33
fast_food               31
cafe                    30
car_wash                30
toilets                 28
bicycle_parking         27
college                 23
arts_centre             23
waste_disposal          17
trolley_bay             12
bar                     12
fire_station            11
research_institute      10
pub                     10
exhibition_centre       10
studio                  10
garden                  10
social_centre            9
doctors                  8
townhall                 8
Name: count, dtype: int64
--- building: 105089 polygons, 119 values ---
building
apartments            44003
yes                   23877
residential           16367
house                  7557
industrial             3541
retail                 1697
public                 1395
office                 1003
school                  878
ruins                   600
storage_tank            506
roof                    483
warehouse               384
detached                328
outbuilding             231
service                 217
commercial              214
terrace                 196
hotel                   163
church                  149
university              115
shed                     90
hospital                 89
garage                   84
construction             71
kindergarten             71
barn                     61
porch                    56
semidetached_house       49
dormitory                45
parking                  41
grandstand               40
civic                    38
farm                     35
train_station            27
transportation           25
palace                   21
college                  21
carport                  20
government               19
Name: count, dtype: int64
--- landuse: 7408 polygons, 35 values ---
landuse
grass                      3800
residential                 501
flowerbed                   467
meadow                      455
industrial                  319
farmland                    269
brownfield                  228
construction                221
allotments                  181
forest                      165
greenfield                  143
village_green                93
retail                       91
railway                      89
recreation_ground            72
commercial                   59
farmyard                     57
cemetery                     44
traffic_island               34
proposed                     21
orchard                      19
religious                    17
depot                         9
education                     9
plant_nursery                 8
garages                       7
greenery                      6
military                      6
greenhouse_horticulture       4
basin                         4
vineyard                      3
reservoir                     2
harbour                       2
quarry                        2
animal_keeping                1
Name: count, dtype: int64
--- leisure: 10538 polygons, 36 values ---
leisure
garden                 3953
swimming_pool          2138
pitch                  1814
park                    993
playground              976
sports_centre           224
dog_park                156
bleachers                83
fitness_station          45
track                    31
outdoor_seating          25
stadium                  14
sports_hall              13
fitness_centre           12
sunbathing                8
recreation_ground         7
golf_course               6
spots                     6
marina                    6
hackerspace               4
nature_reserve            3
bandstand                 3
proposed                  2
construction              2
common                    2
horse_riding              2
sport                     1
miniature_golf            1
adult_gaming_centre       1
garden;sunbathing         1
bowling_alley             1
recreatrion_ground        1
amusement_arcade          1
bird_hide                 1
schoolyard                1
swimming_area             1
Name: count, dtype: int64
--- shop: 451 polygons, 80 values ---
shop
clothes                70
supermarket            39
car_repair             24
mall                   21
kiosk                  19
car                    18
wholesale              15
funeral_directors      14
jewelry                13
butcher                10
shoes                  10
telecommunication       9
furniture               8
sports                  7
storage_rental          7
cosmetics               6
hairdresser             6
newsagent               6
optician                6
gift                    5
confectionery           5
electronics             5
interior_decoration     5
garden_centre           5
convenience             5
perfumery               5
beauty                  4
greengrocer             4
department_store        4
bag                     4
vacant                  4
ticket                  4
seafood                 4
books                   4
toys                    4
doityourself            3
deli                    3
variety_store           3
lottery                 3
craft                   3
Name: count, dtype: int64
--- tourism: 475 polygons, 18 values ---
tourism
hotel           196
attraction       80
artwork          69
museum           39
picnic_site      26
hostel           18
viewpoint        10
apartment         9
yes               8
information       7
guest_house       4
gallery           3
construction      1
wine_cellar       1
theme_park        1
balcony           1
zoo               1
aquarium          1
Name: count, dtype: int64
```

```text
way_area                       144747
building                       105089
building:levels                 76238
addr:street                     16816
building:levels:underground     15848
addr:postcode                   14285
addr:housenumber                12714
addr:city                       11542
leisure                         10538
building:part                   10060
name                             8164
landuse                          7408
amenity                          6457
name:ca                          4802
access                           3768
surface                          2837
natural                          2789
wikidata                         2346
sport                            2130
area                             2076
house                            2037
highway                          1901
man_made                         1684
lit                              1535
website                          1283
operator                         1256
parking                          1235
ref                              1183
wikipedia                        1180
layer                            1093
addr:neighbourhood               1030
abandoned:building                991
fee                               965
start_date                        961
wikimedia_commons                 918
wheelchair                        896
roof:levels                       874
capacity                          866
education                         839
location                          826
phone                             813
name:etymology:wikidata           811
roof:shape                        785
opening_hours                     700
area:highway                      629
barrier                           592
place                             568
height                            559
level                             532
disused:building                  506
power                             495
tourism                           475
shop                              451
parking_space                     441
historic                          434
operator:type                     427
covered                           424
brand                             414
check_date                        395
operator:wikidata                 393
dtype: int64
```

**Cel·la 41** — `parking_keys = {k: v for k, v in poly_key_counts.items() if "parking" in k or k in ["capacity", "fee`

```text
amenity_parking          1216
amenity_parking_space    2223
building_parking          133
landuse_garages             7
tag_parking              1235
dtype: int64
building_parking   False  True 
amenity_parking                
False             143434     97
True                1180     36
tag_parking       False  True 
amenity_parking               
False            143261    270
True                251    965
is_lot      1590
is_space    2223
dtype: int64
--- amenity ---
amenity
parking               1216
motorcycle_parking     186
None                   107
parking_space           75
funeral_home             3
parking_entrance         2
funeral_hall             1
Name: count, dtype: int64
--- building ---
building
None          1430
garage          84
parking         41
yes             17
garages          8
industrial       5
hotel            2
warehouse        1
retail           1
commercial       1
Name: count, dtype: int64
--- parking ---
parking
surface         732
None            355
street_side     245
lane            156
underground      57
multi-storey     30
yes               5
carports          3
garage            2
rooftop           2
garage_boxes      2
no                1
Name: count, dtype: int64
--- fee ---
fee
None                                         872
no                                           485
yes                                          208
Mo-Fr 08:00-20:00                             15
Mo-Fr 08:00-20:00; Sa 08:00-14:00              4
Mo-Fr 08:00-20:00; Sa 08:00-14:00; PH off      3
Mo-Fr 08:00-20:00; Sa 08:14:00                 2
Mo-Fr 08:00-20:00,Sa 08:00-14:00               1
Name: count, dtype: int64
--- access ---
access
None           680
yes            520
private        270
customers       80
permissive      16
bus              9
destination      7
no               3
permit           2
foot             2
designated       1
Name: count, dtype: int64
--- supervised ---
supervised
None    1447
no       111
yes       32
Name: count, dtype: int64
name             10.9
capacity         31.2
fee              45.2
access           57.2
maxstay           6.9
opening_hours     3.0
operator          5.5
dtype: float64
total parkings: 1590
count     496.000000
mean       21.917339
std        83.807230
min         1.000000
25%         2.000000
50%         4.000000
75%        10.000000
max      1170.000000
Name: capacity_num, dtype: float64
10871.0
```

**Cel·la 42** — `streets = gpd.read_postgis("SELECT osm_id, highway, way FROM planet_osm_line WHERE highway IS NOT NU`

```text
122746 1590 2350 2643
```

**Cel·la 43** — `from matplotlib.patches import Patch`

![Cel·la 43](figures/cell_43_3.png)

### Poligon and point comparation

**Cel·la 45** — `pts = q("SELECT osm_id, name, amenity, shop, tourism, tags FROM planet_osm_point")`

```text
405065 144747
57160 7335
```

**Cel·la 46** — `cmp_counts = pd.DataFrame({`

```text
                    points  polygons  total  pct_polygons
type                                                     
bench                 7728         8   7736           0.1
recycling             6179        45   6224           0.7
restaurant            4192        99   4291           2.3
bicycle_parking       3395        27   3422           0.8
waste_basket          3210         0   3210           0.0
drinking_water        2306         0   2306           0.0
parking_space           30      2223   2253          98.7
cafe                  1758        30   1788           1.7
information           1656         7   1663           0.4
parking                428      1216   1644          74.0
supermarket           1284        39   1323           2.9
parking_entrance      1252        49   1301           3.8
pharmacy              1274         3   1277           0.2
clothes               1141        70   1211           5.8
bar                   1188        12   1200           1.0
artwork                944        63   1007           6.3
waste_disposal         944        17    961           1.8
hairdresser            866         6    872           0.7
fast_food              757        31    788           3.9
school                 129       651    780          83.5
bicycle_rental         731         3    734           0.4
bakery                 713         2    715           0.3
vending_machine        709         0    709           0.0
convenience            635         4    639           0.6
pub                    584        10    594           1.7
hotel                  358       196    554          35.4
bank                   505         7    512           1.4
community_centre       273       171    444          38.5
motorcycle_parking     177       259    436          59.4
post_box               420         0    420           0.0
shelter                254       160    414          38.6
toilets                346        28    374           7.5
greengrocer            346         4    350           1.1
fountain                92       229    321          71.3
place_of_worship        98       223    321          69.5
taxi                   298         2    300           0.7
beauty                 296         4    300           1.3
shoes                  257        10    267           3.7
social_facility        143       106    249          42.6
clinic                 151        86    237          36.3
```

**Cel·la 47** — `stop_types = ["pharmacy", "supermarket", "fuel", "restaurant", "cafe", "bank", "atm", "post_office",`

```text
             points  polygons  total  pct_polygons
type                                              
restaurant     4192        99   4291           2.3
cafe           1758        30   1788           1.7
supermarket    1284        39   1323           2.9
pharmacy       1274         3   1277           0.2
bakery          713         2    715           0.3
convenience     635         4    639           0.6
bank            505         7    512           1.4
atm             236         0    236           0.0
fuel             84        82    166          49.4
post_office      67         2     69           2.9
```

**Cel·la 48** — `pts_stops = pts[pts["type"].isin(stop_types)].copy()`

```text
10748 268
```

```text
                  points  polygons
name                93.2      90.7
opening_hours       26.8      32.8
phone               16.1      17.2
website             15.0      17.5
addr:street         54.8      29.5
addr:housenumber    51.1      20.9
```

**Cel·la 49** — `rows = []`

```text
           type    source     n   name  opening_hours  phone  website
12          atm    points   236   21.6           14.8    2.1      5.9
15       bakery    points   713   93.0           24.7   10.0      7.3
16       bakery  polygons     2  100.0            0.0    0.0     50.0
10         bank    points   505   97.6           19.8    7.9      4.0
11         bank  polygons     7  100.0           28.6    0.0      0.0
8          cafe    points  1758   92.3           22.8    8.8     11.8
9          cafe  polygons    30   76.7           23.3    3.3      6.7
17  convenience    points   635   80.6           20.9    3.6      2.5
18  convenience  polygons     4   50.0           25.0    0.0      0.0
4          fuel    points    84   91.7           69.0    7.1      3.6
5          fuel  polygons    82   91.5           62.2    8.5      2.4
0      pharmacy    points  1274   98.6           24.6    8.7      3.2
1      pharmacy  polygons     3  100.0            0.0    0.0     33.3
13  post_office    points    67   79.1           41.8   16.4     53.7
14  post_office  polygons     2  100.0           50.0   50.0    100.0
6    restaurant    points  4192   97.0           27.3   27.3     22.9
7    restaurant  polygons    99   91.9           13.1   33.3     29.3
2   supermarket    points  1284   95.2           38.6   13.0     20.3
3   supermarket  polygons    39   97.4           33.3   10.3     25.6
```

### Map

**Cel·la 51** — `fig, ax = plt.subplots(figsize=(14, 14))`

```text
/var/folders/dv/6t4sr9zj7z55w4f5yyfh0kbm0000gn/T/ipykernel_29012/1183332709.py:5: UserWarning: Legend does not support handles for PatchCollection instances.
See: https://matplotlib.org/stable/tutorials/intermediate/legend_guide.html#implementing-a-custom-legend-handler
  ax.legend()
```

![Cel·la 51](figures/cell_51_4.png)

### Part Final, refinament taules i seleccio de columnes

**Cel·la 53** — `#Limit de barcelona ciutat, barris i funcions de carrega`

```text
101.3 77
```

**Cel·la 54** — `#Carrers transitables en cotxe`

```text
16648 1595 98.7
```

**Cel·la 55** — `#Aparcament al cerrar total i per barri (per guiar usuari)`

```text
1.86 2.7
                                              streets  with_parking   pct
barri                                                                    
Baró de Viver                                      64             0   0.0
Vallvidrera, el Tibidabo i les Planes             417             0   0.0
Verdun                                             61             0   0.0
el Bon Pastor                                     334             0   0.0
les Roquetes                                      132             0   0.0
el Congrés i els Indians                           99             0   0.0
el Gòtic                                          193             0   0.0
el Parc i la Llacuna del Poblenou                 246             0   0.0
el Poblenou                                       332             0   0.0
Vallbona                                          104             0   0.0
el Raval                                          269             0   0.0
la Barceloneta                                    263             0   0.0
la Clota                                           45             0   0.0
la Font de la Guatlla                              92             0   0.0
la Marina de Port                                 212             0   0.0
la Prosperitat                                    131             0   0.0
la Sagrera                                        156             0   0.0
la Trinitat Nova                                  133             0   0.0
la Vall d'Hebron                                  135             0   0.0
el Turó de la Peira                                59             0   0.0
Torre Baró                                        144             0   0.0
el Coll                                            65             0   0.0
les Tres Torres                                   153             0   0.0
Sant Genís dels Agudells                          186             0   0.0
Can Peguera                                        79             0   0.0
Ciutat Meridiana                                   78             0   0.0
Can Baró                                           86             0   0.0
Sants-Badal                                       104             0   0.0
Porta                                             124             0   0.0
Montbau                                           222             0   0.0
Sant Gervasi - la Bonanova                        394             0   0.0
la Marina del Prat Vermell                       1066             1   0.1
la Nova Esquerra de l'Eixample                    322             1   0.3
Sant Gervasi - Galvany                            305             1   0.3
Vallcarca i els Penitents                         319             1   0.3
Horta                                             377             1   0.3
Provençals del Poblenou                           250             1   0.4
la Trinitat Vella                                 241             1   0.4
Sant Pere, Santa Caterina i la Ribera             222             1   0.5
Sant Andreu de Palomar                            416             2   0.5
Sant Antoni                                       175             1   0.6
Vilapicina i la Torre Llobeta                     170             1   0.6
la Vila Olímpica del Poblenou                     168             1   0.6
el Baix Guinardó                                  141             1   0.7
el Putxet i el Farró                              214             2   0.9
la Vila de Gràcia                                 509             6   1.2
el Fort Pienc                                     211             3   1.4
la Salut                                          142             2   1.4
el Carmel                                         178             3   1.7
Pedralbes                                         420             8   1.9
la Guineueta                                      108             2   1.9
el Besòs i el Maresme                             204             4   2.0
la Font d'en Fargues                               94             2   2.1
Sarrià                                            484            11   2.3
Canyelles                                          84             2   2.4
la Dreta de l'Eixample                            648            16   2.5
l'Antiga Esquerra de l'Eixample                   268             8   3.0
Sants                                             256             8   3.1
la Teixonera                                       83             3   3.6
el Poble-sec                                      704            28   4.0
la Maternitat i Sant Ramon                        429            18   4.2
Hostafrancs                                       125             6   4.8
el Clot                                           151             8   5.3
la Bordeta                                        185            10   5.4
les Corts                                         376            21   5.6
el Camp d'en Grassot i Gràcia Nova                143             9   6.3
Diagonal Mar i el Front Marítim del Poblenou      142             9   6.3
Navas                                             100             7   7.0
la Sagrada Família                                163            12   7.4
Sant Martí de Provençals                          114            11   9.6
el Guinardó                                       227            26  11.5
el Camp de l'Arpa del Clot                        164            20  12.2
la Verneda i la Pau                               222            31  14.0
```

**Cel·la 56** — `#Parquings per a cotxes`

```text
881 {'polygon': 576, 'point': 305} 32743.0
```

**Cel·la 57** — `#Llocs per parar`

```text
14399 1088 53 15434
source        point  polygon
type                        
atm             211        0
bakery          577        0
bank            404        4
bar            1079       10
cafe           1538       16
car_repair      120       11
car_wash         24       17
cinema           18        3
clinic          135       48
clothes        1020        3
convenience     517        3
dentist         154        0
doctors         129        7
fast_food       650        3
fuel             50       35
greengrocer     273        1
hairdresser     666        1
hostel          135       17
hotel           342      145
kindergarten     85       69
library          52       33
marketplace       8       43
museum           56       31
pharmacy       1024        1
post_office      53        1
restaurant     3810       35
school          106      401
supermarket    1073       14
theatre          62       27
university       28       56
```

**Cel·la 58** — `#Adreçes`

```text
107175 7115 109844 37.4
```

**Cel·la 59** — `#Columnes finals y guardar les taules netes`

```text
--- streets (16648 rows) ---
osm_id         100.0
name            86.7
highway        100.0
maxspeed        85.2
surface         82.9
lanes           60.7
oneway          87.3
length_m       100.0
barri           98.7
has_parking    100.0
dtype: float64
--- parking_lots (881 rows) ---
osm_id           100.0
name              33.1
source           100.0
parking           79.2
capacity_num      36.9
fee               60.5
access            48.2
maxstay           12.3
opening_hours     11.1
supervised         7.9
area_m2          100.0
dtype: float64
--- places (15434 rows) ---
osm_id           100.0
name              93.4
type             100.0
source           100.0
opening_hours     22.9
phone             15.0
website           16.6
street            50.6
housenumber       47.0
dtype: float64
--- addresses (109844 rows) ---
osm_id         100.0
street         100.0
housenumber    100.0
postcode        37.4
source         100.0
dtype: float64
streets 16648
parking_lots 881
places 15434
addresses 109844
```
