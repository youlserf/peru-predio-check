# Synthetic Due-Diligence Example (100% Fictional)

> All coordinates, names, titles, and partida codes below are synthetic placeholders demonstrating the output structure.

## Query context
- **Timestamp:** `2026-12-28 09:00 America/Lima`
- **Input coordinates / datum:** `-12.050000, -77.030000` (WGS84, UTM zone hint: `18S`)
- **Radius queried:** `250 m`
- **Services checked:** BGR | ArcGIS REST | Conoce Aquí | COFOPRI

## 1. Geometry & registry pointers (BGR — no owner data)
| Partida (`PART_REG`) | Parent (`PART_ANT`) | Zone / Office | `TIP_PRED` | Area (m²) | Title / Date | Notes |
|---|---|---|---|---|---|---|
| `P00000001` | — | `ZR-EXAMPLE` | `01` Comunidad Campesina | `450000` | `2001-0001` / `2001-03-14` | Parent communal matrix |
| `P00000010` | `P00000001` | `ZR-EXAMPLE` | `04` Habilitación Urbana | `12000` | `2012-0042` / `2012-08-20` | Urban matrix carved from parent |
| `P00000123` | `P00000010` | `ZR-EXAMPLE` | `07` Predio Urbano | `120.5` | `2018-0199` / `2018-11-05` | Target urban lot |

- **Radius summary:** 3 synthetic features, 3 distinct partidas, 2 parent matrices, 1 urban lot.

## 2. Registry asientos (Conoce Aquí — scanned images)
- **Partida:** `P00000123` (asiento(s) read: `1`, `2`)
  - **Titular / Propietario:** `PERSONA EJEMPLO UNO`
  - **Antecedent / Manzana-Lote:** `P00000010`, Mz. `A`, Lt. `04`
  - **Status:** `INSCRITO` (referential)

## 3. COFOPRI consultative cross-check
- **Predio code:** `P00000123` | **Status:** `INSCRITO` | **Titular(es):** `PERSONA EJEMPLO UNO`
- **Difference vs SUNARP:** none observed in synthetic fixture.

## 4. Limits & next action
- **Quota / challenge blocks:** none (synthetic demo).
- **Recommended next step:** request an official CRI from SUNARP before any legal transaction.
