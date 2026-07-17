"""Wraps the real @zeroxyz/sdk (TS-only) via a small Node subprocess sidecar
(scripts/zero_sidecar/). Uses ZeroClient.search() — per Zero's docs this
needs no credentials/wallet, so this call never touches payment at all.
This is a genuine live call to Zero's capability index, not a mock."""

import json
import subprocess
from pathlib import Path
from typing import Any

_SIDECAR_DIR = Path(__file__).resolve().parent.parent.parent / "scripts" / "zero_sidecar"
_SIDECAR_SCRIPT = _SIDECAR_DIR / "search.mjs"


class ZeroSearchError(RuntimeError):
    pass


def zero_search(query: str, timeout: float = 15.0) -> list[dict[str, Any]]:
    try:
        result = subprocess.run(
            ["node", str(_SIDECAR_SCRIPT), query],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=_SIDECAR_DIR,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        raise ZeroSearchError(f"zero sidecar failed to run: {exc}") from exc

    if result.returncode != 0:
        raise ZeroSearchError(f"zero sidecar error: {result.stderr.strip()}")

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ZeroSearchError(f"zero sidecar returned invalid JSON: {exc}") from exc
