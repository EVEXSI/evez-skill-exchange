"""skill-exchange CLI — value records, run scenarios, print verdicts.

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import json

from . import __version__, scenarios, valuation


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="skill-exchange")
    ap.add_argument("--version", action="version", version="skill-exchange " + __version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("value", help="value a records.jsonl (columns: domain, baseline_cost, candidate_cost, task_success, ancestry)")
    v.add_argument("records")
    v.add_argument("--out", default=None)
    s = sub.add_parser("scenarios", help="run the six adversarial scenarios")
    s.add_argument("--out", default="RESULTS.md")
    a = ap.parse_args(argv)
    if a.cmd == "value":
        recs = valuation.load_records(a.records)
        res = valuation.verdict(recs)
        print(json.dumps(res, indent=2))
        if a.out:
            from pathlib import Path
            Path(a.out).write_text(json.dumps(res, indent=2))
        return 0
    res = scenarios.run_all(a.out)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
