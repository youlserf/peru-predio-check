#!/usr/bin/env python3
"""Normalize exact Peruvian names and suggest bounded spelling variants.

Strictly advisory: SUNARP Consulta de Propiedad allows only 2 free searches/day.
Never brute-force variants or guess names not authorized by the user.
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata

DAILY_FREE_QUOTA = 2


def normalize_name(text: str) -> str:
    """Uppercase ASCII normalization matching Consulta de Propiedad inputs."""
    decomposed = unicodedata.normalize("NFKD", text.strip())
    no_marks = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    collapsed = re.sub(r"\s+", " ", no_marks).upper()
    return collapsed


def _token_variants(token: str) -> list[str]:
    """Generate common conservative Spanish/Peruvian registry spelling variants."""
    candidates: list[str] = []
    if token.endswith("Y") and len(token) > 2:
        candidates.append(token[:-1] + "I")
    elif token.endswith("I") and len(token) > 2:
        candidates.append(token[:-1] + "Y")
    if "PH" in token:
        candidates.append(token.replace("PH", "F"))
    if "LL" in token:
        candidates.append(token.replace("LL", "Y"))
    if "Z" in token:
        candidates.append(token.replace("Z", "S"))
    # Preserve order, drop duplicates and the original token.
    seen = {token}
    out: list[str] = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def suggest_variants(paterno: str, materno: str, nombres: str, *, max_variants: int = 3) -> dict:
    norm_p = normalize_name(paterno)
    norm_m = normalize_name(materno)
    norm_n = normalize_name(nombres)

    variants: list[dict[str, str]] = []
    name_tokens = norm_n.split(" ") if norm_n else []
    for idx, tok in enumerate(name_tokens):
        for alt in _token_variants(tok):
            updated = name_tokens.copy()
            updated[idx] = alt
            variants.append(
                {
                    "apellido_paterno": norm_p,
                    "apellido_materno": norm_m,
                    "nombres": " ".join(updated),
                    "reason": f"given name spelling variant ({tok} -> {alt})",
                }
            )
            if len(variants) >= max_variants:
                break
        if len(variants) >= max_variants:
            break

    return {
        "canonical": {
            "apellido_paterno": norm_p,
            "apellido_materno": norm_m,
            "nombres": norm_n,
        },
        "optional_variants": variants,
        "daily_free_quota": DAILY_FREE_QUOTA,
        "warning": (
            f"Consulta de Propiedad caps free searches at {DAILY_FREE_QUOTA}/day "
            "(resets midnight America/Lima). Only run a variant with explicit user confirmation."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Normalize an exact Peruvian full name for SUNARP Consulta de Propiedad."
    )
    parser.add_argument("--paterno", required=True, help="Apellido paterno")
    parser.add_argument("--materno", required=True, help="Apellido materno")
    parser.add_argument("--nombres", required=True, help="Nombres")
    parser.add_argument(
        "--max-variants",
        type=int,
        default=3,
        help="Maximum advisory spelling variants to emit (default: 3).",
    )
    args = parser.parse_args(argv)
    result = suggest_variants(
        args.paterno,
        args.materno,
        args.nombres,
        max_variants=max(0, args.max_variants),
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
