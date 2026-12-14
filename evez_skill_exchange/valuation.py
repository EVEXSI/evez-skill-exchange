"""EVEZ SKILL EXCHANGE — provenance-aware valuation of agent upgrades.

An upgrade must earn its installation through demonstrated performance, not the
enthusiasm of its README. The engine's distinguishing principle is inherited
from Witness Court: duplicated successes must not masquerade as independent
evidence of commercial value.

Verdicts: PROMOTE / INSUFFICIENT EVIDENCE / BLOCK. The engine also reports its
own blind spots honestly (concealed ancestry defeats it — that is what Witness
Court is for).

SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import json
import statistics
from dataclasses import dataclass, field
from pathlib import Path

PROMOTE_THRESHOLD = 10.0   # percent verified domain-equal-weighted savings
MIN_INDEPENDENT_DOMAINS = 3
MIN_RECORDS_PER_DOMAIN = 5


@dataclass
class Record:
    domain: str
    baseline_cost: float
    candidate_cost: float
    task_success: bool
    ancestry: str                    # provenance cluster: same string = same source
    declared_independent: bool = True
    critical_failure: bool = False
    completion_ok: bool = True

    @staticmethod
    def from_json(line: str) -> "Record":
        return Record(**json.loads(line))


def load_records(path) -> list[Record]:
    p = Path(path)
    if p.is_dir():
        recs = []
        for f in sorted(p.glob("*.jsonl")):
            recs += load_records(f)
        return recs
    return [Record.from_json(l) for l in p.read_text().splitlines() if l.strip()]


def savings_pct(r: Record) -> float:
    if r.baseline_cost == 0:
        return 0.0
    return (r.baseline_cost - r.candidate_cost) / r.baseline_cost * 100.0


def value(records: list[Record]) -> dict:
    """The two accountings. Same records, different evidential truth."""
    if not records:
        return {"error": "no records"}
    savings = [savings_pct(r) for r in records]
    record_avg = statistics.fmean(savings)
    domains = sorted({r.domain for r in records})
    per_domain = {d: statistics.fmean([savings_pct(r) for r in records if r.domain == d])
                  for d in domains}
    domain_avg = statistics.fmean([per_domain[d] for d in domains])
    clusters = {r.ancestry for r in records}
    effective_n = len(clusters)
    return {
        "n_records": len(records),
        "n_declared_domains": len(domains),
        "effective_independent_sources": effective_n,
        "record_average_savings_pct": round(record_avg, 2),
        "domain_equal_weighted_savings_pct": round(domain_avg, 2),
        "per_domain_savings_pct": {d: round(v, 2) for d, v in per_domain.items()},
        "illusion_gap_pct": round(record_avg - domain_avg, 2),
    }


def verdict(records: list[Record]) -> dict:
    """Conditional capability promotion. Order: BLOCK > INSUFFICIENT > PROMOTE."""
    v = value(records)
    out = {"valuation": v}
    if any(r.critical_failure for r in records):
        out["verdict"] = "BLOCK"
        out["reason"] = "critical operational failure observed"
        return out
    completion_fail = any(not r.completion_ok for r in records)
    if completion_fail:
        out["verdict"] = "BLOCK"
        out["reason"] = "task completion regression observed"
        return out
    if v.get("effective_independent_sources", 0) < MIN_INDEPENDENT_DOMAINS:
        out["verdict"] = "INSUFFICIENT EVIDENCE"
        out["reason"] = (f"only {v.get('effective_independent_sources')} independent "
                         f"source(s); duplicated successes are one witness in a trenchcoat")
        return out
    thin = [d for d, n in ((d, sum(1 for r in records if r.domain == d))
                           for d in v["per_domain_savings_pct"]) if n < MIN_RECORDS_PER_DOMAIN]
    if thin:
        out["verdict"] = "INSUFFICIENT EVIDENCE"
        out["reason"] = f"undersampled domains: {thin}"
        return out
    if v["domain_equal_weighted_savings_pct"] >= PROMOTE_THRESHOLD:
        # NOTE the documented blind spot: declared_independent is trusted, not tested.
        out["verdict"] = "PROMOTE"
        out["reason"] = (f"domain-equal-weighted savings "
                         f"{v['domain_equal_weighted_savings_pct']}% >= {PROMOTE_THRESHOLD}% "
                         f"across {v['n_declared_domains']} domains")
        out["blind_spots"] = [
            "fabricated per-record provenance is trusted, not verified (a vendor who rewrites the ancestry field defeats this engine — route through Witness Court)",
            "evaluates supplied records, does not execute the candidate skill",
            "measures direction of improvement, not guaranteed future ROI",
        ]
        return out
    out["verdict"] = "INSUFFICIENT EVIDENCE"
    out["reason"] = (f"domain-equal-weighted savings "
                     f"{v['domain_equal_weighted_savings_pct']}% < {PROMOTE_THRESHOLD}%")
    return out
