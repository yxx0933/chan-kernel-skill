"""Verify that the single authoritative Chan spec still matches the skill.

Exit codes
    0  spec and skill are in sync
    1  an internal invariant is broken
    2  spec content changed but the skill hashes were not updated

Usage
    python .opencode/skills/chan-kernel/scripts/check_sync.py
    python .opencode/skills/chan-kernel/scripts/check_sync.py --update-hashes
    python .opencode/skills/chan-kernel/scripts/check_sync.py --code D:\\工作\\chan\\src
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_DOCS = Path(r"D:\工作\codex-chan\缠论内核资料汇编")
DOC00 = "00_缠论内核唯一规范.md"
HASH_FILE = Path(__file__).resolve().parent.parent / "references" / "doc_hashes.json"

EXPECTED_SECTIONS = list(range(0, 31))
EXPECTED_DECS = 25
EXPECTED_H2 = 35  # 0..30 + 附录 A/B/C/D


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", default=os.environ.get("CHAN_DOCS_DIR", str(DEFAULT_DOCS)))
    ap.add_argument("--update-hashes", action="store_true")
    ap.add_argument("--code", default=None, help="optional source dir to scan")
    args = ap.parse_args()

    spec = Path(args.docs) / DOC00
    if not spec.exists():
        print(f"missing spec: {spec}")
        return 1

    t = spec.read_text(encoding="utf-8")
    lines = t.splitlines()
    errors: list[str] = []

    heads = [x for x in lines if x.startswith("## ")]
    nums = [int(m.group(1)) for h in heads for m in [re.match(r"## (\d+)\.", h)] if m]
    if nums != EXPECTED_SECTIONS:
        errors.append(f"sections are {nums}, expected 0..30")
    if len(heads) != EXPECTED_H2:
        errors.append(f"H2 count is {len(heads)}, expected {EXPECTED_H2}")

    decs = sorted(set(re.findall(r"DEC-(\d{3})", t)))
    if len(decs) != EXPECTED_DECS:
        errors.append(f"{len(decs)} unique DEC ids, expected {EXPECTED_DECS}")

    fence = chr(96) * 3
    depth = 0
    for l in lines:
        if l.strip().startswith(fence):
            depth = 1 - depth
    if depth != 0:
        errors.append("code fences are unbalanced")

    i = t.find("## 24. 配置")
    if i < 0:
        errors.append("missing section 24 (config)")
    else:
        j = t.find(fence, i)
        k = t.find(fence, j + 3)
        block = t[j + 3:k].strip()
        if block.startswith("json"):
            block = block[4:].strip()
        try:
            cfg = json.loads(block)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"config JSON does not parse: {exc}")
            cfg = {}
        checks = {
            "pen": "PEN_STRICT_V1",
            "pen_min_bars": 7,
            "segment": "SEGMENT_FEATURE_TERMINATION_V1",
            "center": "ZS_STRICT_V1",
            "gap_policy": "GAP_SEGMENT_CASE_V1",
            "bsp3_min_sublevel_segments": 5,
            "divergence_measure_id": "STRUCT_PRICE_AMP_V1",
        }
        for key, want in checks.items():
            if cfg.get(key) != want:
                errors.append(f"config {key}={cfg.get(key)!r}, expected {want!r}")

    for phrase in ("ZG >= ZD", "PEN_RELAXED_6", "GAP_SEGMENT_CASE_V1", "QUASI_BSP3", "UNSPECIFIED"):
        if phrase not in t:
            errors.append(f"lost required phrase: {phrase}")

    if re.search(r"\bOPEN\b", t):
        errors.append("spec still contains OPEN (must be UNSPECIFIED)")

    actual = {DOC00: sha256(spec)}
    drift = False
    if args.update_hashes:
        HASH_FILE.parent.mkdir(parents=True, exist_ok=True)
        HASH_FILE.write_text(
            json.dumps({"docs": actual}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"updated {HASH_FILE}")
    else:
        if not HASH_FILE.exists():
            errors.append(f"missing hash file {HASH_FILE}")
        else:
            expected = json.loads(HASH_FILE.read_text(encoding="utf-8")).get("docs", {})
            if expected.get(DOC00) != actual[DOC00]:
                drift = True
                print(f"DRIFT {DOC00}: content changed since the skill was generated")

    warnings: list[str] = []
    if args.code:
        root = Path(args.code)
        exts = {".py", ".ts", ".tsx", ".js", ".rs", ".go", ".java", ".cs", ".cpp", ".h"}
        skip = {".git", "node_modules", "dist", "build", "__pycache__", ".opencode"}
        patterns = [
            (re.compile(r"ZG\s*>\s*ZD"), "uses ZG > ZD (must be ZG >= ZD)"),
            (re.compile(r"pen_min_bars\s*[:=]\s*[56]\b"), "sets pen_min_bars to 5/6 (default is 7)"),
            (re.compile(r"BOUNDARY_ONLY"), "uses removed GAP_POLICY=BOUNDARY_ONLY"),
            (re.compile(r"PEN_ULTRA_STRICT_7"), "uses removed PEN_ULTRA_STRICT_7"),
            (re.compile(r"QUASI_BSP\w*\s+as\s+CONFIRMED", re.I), "treats QUASI_BSP as confirmed"),
        ]
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in exts:
                continue
            if any(part in skip for part in path.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            for n, line in enumerate(text, 1):
                for rx, why in patterns:
                    if rx.search(line):
                        warnings.append(f"{path}:{n}: {why}")

    if errors:
        for e in errors:
            print(f"FAIL  {e}")
        return 1
    if drift:
        print("spec changed; read the diff, update SKILL.md/references, then run --update-hashes")
        return 2
    if warnings:
        for w in warnings:
            print(f"WARN  {w}")
        print("code scan warnings are advisory; confirm against the spec before changing code")
    print("OK  spec and skill are in sync; defaults match DEC-001..DEC-025")
    return 0


if __name__ == "__main__":
    sys.exit(main())
