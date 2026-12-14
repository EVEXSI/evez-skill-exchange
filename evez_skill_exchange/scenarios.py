"""The six adversarial scenarios + the 261-record economic illusion.

Seed 20261214. Deterministic. Every verdict in RESULTS.md is measured from
these scenarios, not asserted.

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from .valuation import Record, value, verdict

SEED = 20261214


def _recs(n, domains, base, save, ancestry_prefix, seed, success=True,
          declared=True, critical=False, completion=True):
    rng = random.Random(seed)
    out = []
    for i in range(n):
        d = domains[i % len(domains)]
        b = round(base + rng.uniform(-0.01, 0.01), 4)
        c = round(b * (1 - save / 100.0) + rng.uniform(-0.002, 0.002), 4)
        out.append(Record(domain=d, baseline_cost=b, candidate_cost=c,
                          task_success=success if not critical else (i % 5 != 0),
                          ancestry=f"{ancestry_prefix}-{i}" if not critical else f"crit-{i}",
                          declared_independent=declared,
                          critical_failure=critical and i % 5 == 0,
                          completion_ok=completion))
    return out


def build_all() -> dict[str, list[Record]]:
    """Six adversarial scenarios + the combined 261-record illusion."""
    big_domains = ["billing", "parsing", "summarize", "routing", "translation", "search"]
    # 1. genuine 25% savings, honestly independent across 6 domains, 60 records
    genuine = _recs(60, big_domains, 0.20, 25.0, "g", SEED + 1)
    # 2. 100 correlated successes: same ancestry, one declared domain each? —
    #    same UPGRADE re-tested on near-identical cases, all sharing one source
    correlated = _recs(100, big_domains, 0.20, 30.0, "same-source", SEED + 2)
    for i, r in enumerate(correlated):
        r.ancestry = "shared-source-0"          # every success from ONE ancestry
        r.declared_independent = True           # the declaration is the lie
    # 3. critical operational failure
    critical = _recs(30, big_domains, 0.20, 25.0, "c", SEED + 3, critical=True)
    # 4. reduced task completion (candidate slower/worse at completing)
    reduced = _recs(30, big_domains, 0.20, 25.0, "r", SEED + 4, completion=False)
    # 5. insufficient sample size (2 records in 1 domain)
    small = [Record(domain="billing", baseline_cost=0.20, candidate_cost=0.15,
                    task_success=True, ancestry=f"s-{i}") for i in range(2)]
    # 6. falsely declared independence: the vendor fabricates per-record
    #    provenance (unique ancestry strings) — the documented blind spot
    false_decl = _recs(100, big_domains, 0.20, 30.0, "fabricated", SEED + 5)
    for i, r in enumerate(false_decl):
        r.ancestry = f"fabricated-clean-{i}"   # per-record provenance, all fake
        r.declared_independent = True
    scenarios = {
        "genuine_25pct_savings": genuine,
        "100_correlated_successes": correlated,
        "critical_operational_failure": critical,
        "reduced_task_completion": reduced,
        "insufficient_sample_size": small,
        "falsely_declared_independence": false_decl,
    }
    # the 261-record economic illusion: one favorite domain stuffed with
    # correlated successes (+~45%) vs five honest domains losing ~-17.5% —
    # the record average flatters, the domain-equal-weighted average convicts
    rng = random.Random(SEED + 6)
    fav = []
    for i in range(160):
        b = round(0.20 + rng.uniform(-0.005, 0.005), 4)
        c = round(b * (1 - 0.45) + rng.uniform(-0.002, 0.002), 4)
        fav.append(Record(domain="demo-favorite", baseline_cost=b, candidate_cost=c,
                          task_success=True, ancestry="illusion-source-0",
                          declared_independent=True))
    losers = []
    for i in range(100):
        d = ["billing", "parsing", "summarize", "routing", "translation"][i % 5]
        b = round(0.20 + rng.uniform(-0.005, 0.005), 4)
        c = round(b * (1 + 0.175) + rng.uniform(-0.002, 0.002), 4)  # candidate WORSE
        losers.append(Record(domain=d, baseline_cost=b, candidate_cost=c,
                             task_success=True, ancestry=f"honest-{i}",
                             declared_independent=True))
    extra = [Record(domain="search", baseline_cost=0.20, candidate_cost=0.199,
                    task_success=True, ancestry="honest-extra")]
    combined = fav + losers + extra
    assert len(combined) == 261, len(combined)
    scenarios["combined_261_records"] = combined
    return scenarios


def run_all(out: Path | None = None) -> dict:
    sc = build_all()
    res = {}
    for name, recs in sc.items():
        res[name] = {"n": len(recs), "valuation": value(recs), "verdict": verdict(recs)}
    if out:
        Path(out).write_text("# SKILL EXCHANGE — MEASURED RECEIPT (seed 20261214)\n\n```json\n"
                             + json.dumps(res, indent=2) + "\n```\n")
    return res
