# Zonas Registrales & ArcGIS REST Query Contract

BGR consumes ArcGIS REST services hosted under:

```text
https://visorbgr.sunarp.gob.pe/sunarp/rest/services
```

## Layer naming pattern

Registry zones expose separate `MapServer` services for inscribed lots and parent matrices, with WGS84 (`4326`) and legacy PSAD56 (`4248`) variants:

```text
PREDIOS_INSCRITOS/ZR_<ZONA>_INS_4326/MapServer/5
PREDIOS_MATRICES/ZR_<ZONA>_MAT_4326/MapServer/5
PREDIOS_INSCRITOS/ZR_<ZONA>_INS_4248/MapServer/7
PREDIOS_MATRICES/ZR_<ZONA>_MAT_4248/MapServer/7
```

Always read the exact active layer URLs from the Visor tab's network/resource entries after selecting the target office — do not guess zone slugs or layer indices for offices you have not observed in the current session.

### Verified public service pattern

- `ZR_HUANCAYO` (Zona Registral VIII) was observed following the exact `INS_4326/MapServer/5`, `MAT_4326/MapServer/5`, and `_4248/MapServer/7` pattern.

## Read-only query parameters

```text
GET <layer_url>/query
  geometry=<lon>,<lat>
  geometryType=esriGeometryPoint
  inSR=4326
  spatialRel=esriSpatialRelIntersects
  distance=<meters>          # keep bounded to the user's requested radius
  units=esriSRUnit_Meter
  outFields=PART_REG,PART_ANT,NUM_TIT,FEC_TIT,GEO_AREA,TIP_PRED,OBSERV
  returnGeometry=true
  outSR=4326
  f=json
  token=<in-memory-session-token>
```

## Security & quota hygiene

- Read `token` strictly in memory from `performance.getEntriesByType('resource')` inside the user's logged-in Visor tab.
- Never print, log, persist, or forward the token to external hosts.
- Keep `distance` bounded to what the user asked (e.g., `1000` m max for a neighborhood check); never bulk-crawl regional layers.
- Convert coordinates with `scripts/coords.py` first; remember ArcGIS point geometry uses **`lon,lat`** order (X before Y).
