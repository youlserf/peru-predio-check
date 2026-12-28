# `TIP_PRED` Codes & Matrix Inheritance

Observed `TIP_PRED` values returned by SUNARP BGR ArcGIS `MapServer` layers:

| Code | Meaning | Typical titular / matrix behavior |
|---|---|---|
| `01` | Comunidad Campesina | Often a large parent matrix (`PART_ANT` root); later asientos may list independizaciones or preventive annotations. |
| `02` | Comunidad Nativa | Large collective territory matrix; check later asientos for exclusions or overlaps. |
| `03` | Fundo / Hacienda | Legacy rural estate; frequently subdivided into smaller parcels over time. |
| `04` | Habilitación Urbana | Parent urban matrix from which individual urban lots are subdivided. |
| `05` | Posesión Informal | Formalization process polygon; commonly overlaps COFOPRI-titled lots. |
| `06` | Proyecto Especial | State or special development project polygon. |
| `07` | Predio Urbano | Individual urban lot; typically inherits `PART_ANT` from a COFOPRI or habilitación matrix. |
| `08` | Predio Rural | Individual rural parcel; verify antecedent matrix and coordinate datum (`WGS84` vs `PSAD56`). |

## Practical checks

- **Overlapping polygons are normal.** A single coordinate inside a populated center frequently intersects both a communal matrix (`01`) and an urban habilitación/formalization matrix (`04`/`05`). Inspect every hit before concluding status.
- **BGR never stores owner names.** Use `PART_REG` to query Conoce Aquí (for registry asientos) or COFOPRI (for formalized urban lots matching the `P...` code pattern).
- **Read parent matrices selectively.** Community matrices can have dozens of asientos; inspect asientos 1–2 first to preserve the daily preview quota (3 previews/day).
