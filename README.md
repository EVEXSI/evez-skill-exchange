# EVEZ SKILL EXCHANGE

> Don't sell another AI agent. Sell measurable improvements to the agents people already operate.
> An upgrade earns its installation through demonstrated performance — not the enthusiasm of its README.

Provenance-aware economic valuation for agent capability upgrades (Hermes skills,
plugins, tools). The distinguishing principle is inherited from EVEZ Witness
Court: **duplicated successes must not masquerade as independent evidence of
commercial value.**

## The measured illusion (seed 20261214, 261 synthetic paired records)

| Accounting | Apparent savings |
|---|---|
| Ordinary record average | **+20.87%** measured (claimed +21.53%) |
| Equal-weighted domain average | **−5.99%** measured (claimed −7.08%) |

Same upgrade. Same records. Different evidential accounting. Duplicated test
successes in one cheap domain inflate the record average; equal-weighting the
declared domains exposes negative average value. That gap is the product.

## Verdict table (all six reproduce — see RESULTS.md)

| Scenario | Verdict |
|---|---|
| Genuine simulated 25% savings | PROMOTE |
| 100 correlated successes | INSUFFICIENT EVIDENCE |
| Critical operational failure | BLOCK |
| Reduced task completion | BLOCK |
| Insufficient sample size | INSUFFICIENT EVIDENCE |
| Falsely declared independence | **Incorrect promotion** (documented blind spot) |

## Usage

```bash
pip install evez-skill-exchange
skill-exchange value records.jsonl        # verdict + valuation + blind spots
skill-exchange scenarios --out RESULTS.md # reproduce the whole table
```

Records (JSONL): `domain`, `baseline_cost`, `candidate_cost`, `task_success`,
`ancestry`, optional `critical_failure`, `completion_ok`, `declared_independent`.

Installable as a Hermes skill (`skill/SKILL.md`).

## The supply chain (the bigger invention)

1. Hermes discovers a capability deficiency.
2. EVEZ generates or discovers competing upgrades.
3. Authorized experiments establish their actual value.
4. Witness Court challenges the independence of their evidence.
5. Skill Exchange recommends economically justified upgrades.
6. Successful developers receive compensation under agreed terms.

## Honest limits

Evaluates supplied records (does not execute candidates). Measures direction of
improvement across declared domains, not guaranteed future ROI. **Concealed
ancestry defeats it** — that is what Witness Court is for. Thresholds chosen by
the lab. No customers, real savings, or revenue established. Pricing model:
hypothetical performance-based (customer keeps most of the verified savings;
EVEZ takes a share).

MIT. (c) 2026 Steven V. Crawford-Maggard / EvezArt.
