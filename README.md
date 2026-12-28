# peru-predio-check

**Zero-PII GovTech agent skill pack for referential Peruvian property due diligence (SUNARP + COFOPRI).**

Ships the portable `sunarp-property-lookup` skill, stdlib coordinate sanitizer, and quota-aware helper scripts across **Claude Code, Codex CLI, OpenCode, Antigravity, Gemini CLI**, and any agent supporting `SKILL.md`.

> **Disclaimer:** Referential lookup only — **not** binding *publicidad registral*. Never bypasses CAPTCHAs, Turnstile, or daily quotas. For legal certainty, obtain an official CRI or *copia literal* from SUNARP.

## Why this skill exists

Automated Peruvian registry lookups fail in quiet, frustrating ways. This skill encodes the real edge cases directly as deterministic stdlib helpers and guarded workflows:

| Real-world trap | How this pack handles it |
|---|---|
| SUNARP BGR passes GMS fields to `eval()` in strict mode (`06` throws octal `SyntaxError`) | `scripts/coords.py` strips leading zeros, converts DMS ↔ WGS84, and checks Peru bbox |
| BGR polygons carry **no owner names** | Separates geometry pointers (`PART_REG`, `PART_ANT`, `TIP_PRED`) from Conoce Aquí / COFOPRI |
| Single point overlaps communal matrix (`01`) and urban habilitación (`04`/`05`) | Structured dossier separates matrix vs lot records (`references/tip-pred-codes.md`) |
| COFOPRI keeps stale modal DOM text in hidden `.modal` nodes | Reads strictly `#m_detalle_print` |
| Daily quotas (BGR 3/day, Conoce Aquí 3/day, Consulta de Propiedad 2/day) | Hard quota discipline + advisory-only `scripts/name_variants.py` (never brute-forces) |
| Turnstile / CAPTCHA challenges | **Zero bypass policy:** stops immediately and hands off to the user |

## Quick install (all agents)

```bash
./install.sh --dry-run         # preview target paths
./install.sh --agent all       # Claude Code, Codex, OpenCode, Antigravity, Gemini CLI, ~/.agents
./install.sh --agent claude    # single target (agents | claude | codex | opencode | antigravity | gemini)
```

Or copy `skills/sunarp-property-lookup/` directly into your agent's skills directory. See `adapters/` for per-agent instructions:

| Agent | Guide |
|---|---|
| Claude Code (plugin + skill) | [`adapters/claude-code/README.md`](adapters/claude-code/README.md) |
| OpenAI Codex CLI | [`adapters/codex/README.md`](adapters/codex/README.md) |
| OpenCode | [`adapters/opencode/README.md`](adapters/opencode/README.md) |
| Google Antigravity | [`adapters/antigravity/README.md`](adapters/antigravity/README.md) |
| Gemini CLI | [`adapters/gemini-cli/README.md`](adapters/gemini-cli/README.md) |

## Repository layout

```text
skills/sunarp-property-lookup/
├── SKILL.md                      # Portable agent workflow (no PII, no CAPTCHA clicks)
├── scripts/
│   ├── coords.py                 # Pure-stdlib DMS/decimal converter + BGR octal sanitizer
│   └── name_variants.py          # Pure-stdlib normalizer + quota-aware variant helper
└── references/
    ├── tip-pred-codes.md         # TIP_PRED 01-08 dictionary + matrix inheritance
    ├── zonas-registrales.md      # ArcGIS REST query contract + datum/token hygiene
    └── dossier-template.md       # Markdown + JSON output schema
examples/
└── synthetic-dossier.md          # 100% fictional example dossier
tests/
├── test_coords.py
├── test_name_variants.py
└── test_skill_contract.py        # Guards against PII leaks, CAPTCHA regressions, bad manifests
```

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

## Security & privacy guarantees

- **Zero PII in repo.** All coordinates, names, and partidas in examples/tests are synthetic placeholders.
- **No CAPTCHA interaction.** Instructions explicitly forbid clicking, solving, or bypassing Turnstile/CAPTCHA.
- **In-memory tokens only.** ArcGIS session tokens stay strictly inside the user's active browser tab, read-only, scoped to the requested radius.

## License

MIT — see [`LICENSE`](LICENSE).
