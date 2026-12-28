# Due-Diligence Dossier Template

Use this structure when reporting results so geometry pointers, registry asientos, COFOPRI records, and unverified limits stay strictly separated.

> **Disclaimer:** Referential lookup only — **not** binding *publicidad registral*. For transactions or legal disputes, obtain an official CRI or *copia literal* from SUNARP.

## Markdown template

```markdown
## Query context
- **Timestamp:** <YYYY-MM-DD HH:MM America/Lima>
- **Input coordinates / datum:** <signed WGS84 lat, lon> (UTM zone hint: `<zone>`)
- **Radius queried:** <meters or point-only>
- **Services checked:** BGR | ArcGIS REST | Conoce Aquí | Consulta de Propiedad | COFOPRI

## 1. Geometry & registry pointers (BGR — no owner data)
| Partida (`PART_REG`) | Parent (`PART_ANT`) | Zone / Office | `TIP_PRED` | Area (m²) | Title / Date | Notes |
|---|---|---|---|---|---|---|

- **Radius summary:** <total features>, <distinct partidas>, <parent matrices>, <type breakdown>.

## 2. Registry asientos (Conoce Aquí — scanned images)
- **Partida:** `<PARTIDA>` (asiento(s) read: `<list>`)
  - **Titular / Propietario:** <only if authorized and needed>
  - **Antecedent / Manzana-Lote:** <value>
  - **Title / Date / Status:** <value>
  - **Liens / Annotations observed:** <only what was actually read>

## 3. COFOPRI consultative cross-check
- **Predio code:** `<CODE>` | **Status:** `<INSCRITO / ...>` | **Titular(es):** <value>
- **Difference vs SUNARP:** <none / pending verification>

## 4. Exact-name check (Consulta de Propiedad)
- **Exact names searched:** <list> (quota used: `<N>/2`)
- **Hits intersecting target radius:** <partidas or none>
- **Homonym risk:** <low/medium/high — explain why>

## 5. Limits & next action
- **Quota / challenge blocks:** <none / Turnstile handoff / daily cap until midnight America/Lima>
- **Unverified lots or asientos:** <list>
- **Recommended next step:** <one concrete action>
```

## Optional JSON summary shape

```json
{
  "timestamp_lima": "2026-01-01T10:00:00-05:00",
  "referential_only": true,
  "coordinates": {"lat": 0.0, "lon": 0.0, "datum": "WGS84"},
  "radius_m": 0,
  "bgr_pointers": [],
  "asientos_read": [],
  "cofopri_checks": [],
  "name_checks": {"quota_used": 0, "quota_max": 2, "queries": []},
  "limits": [],
  "next_action": ""
}
```
