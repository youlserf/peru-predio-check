---
name: sunarp-property-lookup
description: "Look up Peruvian property records in SUNARP (logged-in browser): coordenadas Peru, Base Grafica Registral, partida registral, terreno Peru, Conoce Aqui asientos, Consulta de Propiedad (dueño de terreno). Does NOT bypass captchas/quotas or issue binding publicidad registral."
trigger: "SUNARP, partida registral, partida, terreno Peru, dueño de terreno, base grafica registral, Consulta de Propiedad, coordenadas Peru"
plane: capability
---

# SUNARP Property Lookup

Use the user's existing logged-in browser session through your host's browser automation tool (do not create an isolated unauthenticated context). All findings are **referential, not binding publicidad registral**; for legal certainty, direct the user to request an official CRI or copia literal.

## Guardrails

- **No CAPTCHA/Turnstile interaction.** Never click, solve, wait out, or bypass Cloudflare/Turnstile, CAPTCHAs, or SUNARP daily quotas. Stop immediately and ask the user to complete any challenge in their browser (or report the reset time: midnight `America/Lima`).
- **No PII or session persistence.** Never print, log, or write cookies, session tokens, DNI issue dates, or unrelated personal data to files. Keep any ArcGIS session token strictly in memory inside the active browser tab, read-only, and scoped to the requested radius.
- **Exact names only.** Name searches require the user-provided exact full name. Never guess, brute-force surnames, or infer ownership from homonyms.
- **Evidence discipline.** Cite the source service and timestamp for every finding; explicitly mark unverified lots, homonym risks, and quota blocks as limits.

## Official services

| Service | URL | Auth / daily limit |
|---|---|---|
| SUNARP portal | `https://www.gob.pe/sunarp` | Navigation hub |
| Visor Base Gráfica Registral (BGR) | `https://visor-bgr.sunarp.gob.pe/visor-bgr/inicio` | DNI + issue date validation; shared session with Conoce Aquí; 3 sessions/day, 45 min each; geometry only (no owner names) |
| Conoce Aquí | `https://conoce-aqui.sunarp.gob.pe/conoce-aqui/servicio/busqueda` | Logged-in DNI session; scanned-image pages; 3 previews/day, 30 min each |
| Consulta de Propiedad | `https://consultadepropiedad.sunarp.gob.pe/consulta-propiedad/inicio` | SSO from active session; own-DNI result first; exact full-name search; 2 free searches/day |
| COFOPRI Consulta de Predios Urbanos | `https://lr.cofopri.gob.pe:81/ConsultaPredio/Predios` | Free consultative lookup by predio code, DNI, or ubigeo |
| SPRL (paid index search) | `https://sprl.sunarp.gob.pe/` | Paid subscription required for *Búsqueda por índice* |

## Bundled helpers & references

- `scripts/coords.py` — pure-stdlib DMS/decimal converter, Peru bounding-box validator, and GMS zero-padding sanitizer (prevents BGR's `eval()` octal-literal crash).
- `scripts/name_variants.py` — pure-stdlib exact-name normalizer + optional spelling-variant suggestions with quota warnings.
- `references/tip-pred-codes.md` — `TIP_PRED` dictionary (`01`–`08`) and matrix inheritance (`PART_ANT`) guidance.
- `references/zonas-registrales.md` — ArcGIS REST query parameters, WGS84/PSAD56 notes, and layer naming pattern.
- `references/dossier-template.md` — structured Markdown/JSON output schema separating geometry, asiento, COFOPRI, and limits.

## Workflow: coordinate or partida lookup (BGR)

1. Normalize input coordinates first:
   `python3 scripts/coords.py --decimal <lat> <lon>` or `python3 scripts/coords.py --dms <lat_d> <lat_m> <lat_s> <lon_d> <lon_m> <lon_s>`.
2. Open the Visor in the user's logged-in browser tab and wait until the username is visible. Set a desktop viewport (`1400x900`).
3. Open the **Coordenadas** panel (`document.querySelector('a[title="Buscar por Coordenadas"]').click()` if the map overlay intercepts clicks).
4. Enter coordinates using the selected format:
   - **GEOGRAFICAS - DECIMALES**: signed longitude, signed latitude (W/S negative).
   - **GEOGRAFICAS - GRADOS, MINUTOS, SEGUNDOS**: W/S degrees negative (`-75`, `-12`); minutes and seconds positive with **no leading zeros** (`6`, not `06`), because the page evaluates values with `eval()` in strict mode and throws `SyntaxError: Octal literals are not allowed in strict mode`.
   - **UTM**: datum + zone + Este (X) / Norte (Y).
5. Click **Ir**, wait for `Resultados: N Registros`, and inspect each row's magnifier. A point can intersect multiple polygons (e.g., communal matrix + urban habilitación matrix).
6. Treat BGR fields as geometry/registry pointers only; BGR has no owner-name field.

## Workflow: radius query (ArcGIS REST)

Load `references/zonas-registrales.md` and `references/tip-pred-codes.md` before issuing the query.

1. In the logged-in Visor tab, read the active short-lived token in memory only from `performance.getEntriesByType('resource')` (match `/query?...token=...`). Never print, persist, or send it outside the SUNARP origin.
2. Select the matching registry zone layers (`PREDIOS_INSCRITOS` and `PREDIOS_MATRICES`) for the office returned in the BGR lookup.
3. Run a read-only `MapServer/<layer>/query` with `geometryType=esriGeometryPoint`, `inSR=4326`, `spatialRel=esriSpatialRelIntersects`, `distance=<meters>`, `units=esriSRUnit_Meter`, `outFields=*`, `returnGeometry=true`, `outSR=4326`, `f=json`.
4. Aggregate `PART_REG` (partida), `PART_ANT` (parent matrix), `NUM_TIT`, `FEC_TIT`, `GEO_AREA`, `TIP_PRED`, and `OBSERV`. Expect individual urban lots to inherit `PART_ANT` from a COFOPRI or habilitación matrix.

## Workflow: read owner/titular from a partida (Conoce Aquí)

1. Open Conoce Aquí in the logged-in session. Select **Oficina Registral**, **Área Registral = PROPIEDAD INMUEBLE PREDIAL**, **Partida** (e.g., `P00000000` or legacy numeric partida), and click **Buscar**.
2. Click the preview/eye button. If a Cloudflare/Turnstile or CAPTCHA challenge appears, **stop immediately and hand off to the user** — never click or attempt to clear it.
3. In the asiento sidebar, click `.boton-pagina` for the target asiento. Wait for `Usted está visualizando...` and for the canvas image to render.
4. Inspect the rendered page visually (pages are scanned images, not DOM text). Start with asientos 1–2 before scanning later annotations:
   - **Individual lot**: inspect `INSCRIPCION-DERECHO DE PROPIEDAD` → `PROPIETARIO - TITULAR`, civil status, manzana/lote, antecedent partida, title, date, `Situación`/`Estado`.
   - **Matrix**: note whether titular is a formalizing entity (e.g., COFOPRI), a Comunidad Campesina, or private owner, plus subsequent independizaciones/liens.
5. Stop and report remaining limits when the 3-preview daily quota is exhausted.

## Workflow: exact-name ownership check (Consulta de Propiedad)

1. Open Consulta de Propiedad; SSO usually auto-authenticates and shows the logged-in DNI result first.
2. For an authorized name check, open **Búsqueda Avanzada por Nombre** and supply all three required fields: **Apellido Paterno**, **Apellido Materno**, **Nombres**.
3. Run `python3 scripts/name_variants.py` only to normalize casing/accents or inspect possible spelling variants before spending quota. Remember the **2 free searches/day** cap (resets midnight `America/Lima`). Never brute-force variants.
4. Cross-check returned partidas against the BGR radius results. Always flag homonym risk and report exactly which names were searched.

## Workflow: COFOPRI urban-lot lookup

Use for COFOPRI-formalized urban lots when BGR provides a partida code (`P...`) without an owner name.

1. Open COFOPRI Consulta de Predios Urbanos and search by **Documento de Identidad**, **Número de Predio**, or **Ubigeo**.
2. Open the result's code button to display **Detalle del Predio** (`#myModal` / `#m_detalle_print`).
3. Read **only** `document.querySelector('#m_detalle_print').innerText` — stale content can remain inside other hidden `.modal` nodes.
4. Record area, use, titling date, title status (`INSCRITO`), linderos, and titulares. Cross-check against SUNARP when official confirmation is needed; COFOPRI's web lookup is consultative, not a registry certificate.
5. Spelling mismatches are common in legacy records (e.g., `I` vs `Y`, accents); confirm with DNI before concluding identity, and never burn extra searches without user confirmation.

## Output

Use `references/dossier-template.md` so geometry, registry asiento, COFOPRI records, and unverified limits remain cleanly separated. Include exact coordinates/datum, timestamps, quota status, and the next concrete action.
