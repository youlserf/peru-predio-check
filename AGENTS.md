# AGENTS.md

Repository conventions for `peru-predio-check` (skill ID: `sunarp-property-lookup`):

- **Zero PII:** never commit real names, DNIs, issue dates, cookies, session tokens, or real private partidas. Use placeholders (`P00000000`, `PERSONA EJEMPLO`, synthetic coordinates).
- **Anti-CAPTCHA:** never add instructions to click, solve, wait out, or bypass Cloudflare/Turnstile or daily quotas. Always stop and hand off to the user.
- **Stdlib only:** keep `scripts/*.py` dependency-free (Python 3.11+ standard library).
- **Verify changes:** run `python3 -m unittest discover -s tests -v` after any edit.
