#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from analyzer import analyze, load_events


def main() -> int:
    ap = argparse.ArgumentParser(description="session-watch login anomaly engine")
    ap.add_argument("-i", "--input", help="login events json")
    args = ap.parse_args()

    raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
    rows = json.loads(raw)
    events = load_events(rows)
    findings = analyze(events)

    print(
        json.dumps(
            {
                "events": len(events),
                "findings": [asdict(f) for f in findings],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
