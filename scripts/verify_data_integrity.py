"""Verify DATA_MANIFEST.sha256 and all embedded per-track MANIFEST_*.sha256 files."""
from __future__ import annotations

import hashlib
import os
import pathlib
import sys

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = ROOT / "data"


def sha256_bytes(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_manifest(manifest_path: pathlib.Path, skip_missing: bool = False) -> tuple[int, int, list[str]]:
    lines = [l.strip() for l in manifest_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    ok = 0
    total = 0
    errs: list[str] = []
    for line in lines:
        exp, rel = line.split(None, 1)
        rel = rel.lstrip("*")
        target = manifest_path.parent / rel
        if not target.exists():
            if skip_missing:
                continue
            total += 1
            errs.append(f"MISSING: {target.relative_to(ROOT)}")
            continue
        total += 1
        got = sha256_bytes(target)
        if got == exp:
            ok += 1
        else:
            errs.append(f"MISMATCH: {target.relative_to(ROOT)} (got {got[:12]}, exp {exp[:12]})")
    return ok, total, errs


def main() -> int:
    ok_d, tot_d, errs_d = check_manifest(DATA_DIR / "DATA_MANIFEST.sha256", skip_missing=False)
    print(f"DATA_MANIFEST.sha256: {ok_d}/{tot_d} OK")
    all_errs = list(errs_d)

    # Check frozen pre-registration / verdict files inside per-track manifests
    # (Code .py files stay in the archived LFJ repo; data/ tracks hold PREREG + verdicts + JSONs)
    for mf in sorted((DATA_DIR / "tracks").rglob("MANIFEST*.sha256")):
        ok_m, tot_m, errs_m = check_manifest(mf, skip_missing=True)
        print(f"  {mf.relative_to(DATA_DIR)}: {ok_m}/{tot_m} present frozen files OK")
        all_errs.extend(errs_m)

    if all_errs:
        print("\nERRORS:", file=sys.stderr)
        for e in all_errs:
            print(" ", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
