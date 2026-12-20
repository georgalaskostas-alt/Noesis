"""E32: exact candidate-cost routing without precomputed target answers.

The certificate is relative to the three fixed E28 generators, not the
global Boolean AST optimum. Factor/Shannon costs mirror their recurrences
using only integers; reuse scans the same library in the same order.
"""
import json
from collections import Counter
from functools import lru_cache
from itertools import permutations
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from noesis_synth import binary
from run_e28_compositional import (
    anf, enumerate_programs, factor, reuse, shannon, validate,
)
from run_e30_adaptive import solve

MASK = 0xFFFF
SPLITS = ((1, 0xAAAA), (2, 0xCCCC), (4, 0xF0F0), (8, 0xFF00))
METHODS = ("reuse", "factor", "shannon")
POLICIES = ("full", "full_select_only", "verified")


def require_table(t):
    if type(t) is not int or not 0 <= t <= MASK:
        raise ValueError("expected a four-variable truth table")


def anf_mask(t):
    """Bit-parallel Boolean Möbius transform; bit m denotes monomial m."""
    for shift, high in SPLITS:
        t ^= (t << shift) & high
    return t


@lru_cache(maxsize=65536)
def factor_cost(terms):
    """Exact cost of E28 factor for a bitset of ANF monomials."""
    if terms in (0, 1):
        return 1
    best = None
    for shift, high in SPLITS:
        b = (terms & high) >> shift
        if not b:
            continue
        a = terms & (MASK ^ high)
        # and(x_i, factor(b)): b cannot be zero; b=1 collapses to x_i.
        product = 1 if b == 1 else 2 + factor_cost(b)
        # xor(0, product) is simplified by E28 combine.
        cost = product if a == 0 else factor_cost(a) + product + 1
        best = cost if best is None else min(best, cost)
    return best


@lru_cache(maxsize=65536)
def shannon_cost(t):
    """Exact cost of E28 Shannon, using replicated cofactors."""
    if t in (0, MASK):
        return 1
    best = None
    for shift, high in SPLITS:
        lo = t & (MASK ^ high)
        hi = t & high
        lo |= lo << shift
        hi |= hi >> shift
        if lo == hi:
            continue
        # A nonzero branch is (not x_i) & lo or x_i & hi.
        # Constant one drops the and node; zero drops the whole OR arm.
        left = 0 if lo == 0 else 2 if lo == MASK else 3 + shannon_cost(lo)
        right = 0 if hi == 0 else 1 if hi == MASK else 2 + shannon_cost(hi)
        cost = left + right + int(left != 0 and right != 0)
        best = cost if best is None else min(best, cost)
    return best


def reuse_pair(t, library):
    """Cheapest XOR pair, with E28's first-in-library tie breaking."""
    pair = None
    best = None
    for a in library.values():
        b = library.get(t ^ a.table)
        if b is not None:
            cost = a.cost + b.cost + 1
            if best is None or cost < best:
                best = cost
                pair = (a, b)
    return best, pair


def verified_solve(t, library):
    """Evaluate scalar costs, build exactly one top-level witness, validate it."""
    require_table(t)
    terms = anf_mask(t)
    rc, pair = reuse_pair(t, library)
    costs = (rc, factor_cost(terms), shannon_cost(t))
    # Python min is stable: reuse, factor, Shannon, as in E30 full.
    index = min((i for i in range(3) if costs[i] is not None),
                key=costs.__getitem__)
    winner = METHODS[index]
    if winner == "reuse":
        p = binary("xor", *pair)
    elif winner == "factor":
        p = factor(tuple(i for i in range(16) if terms & (1 << i)))
    else:
        p = shannon(t)
    if p.cost != costs[index] or not validate(p, t):
        raise AssertionError("candidate-cost certificate or witness mismatch")
    return p, winner, dict(zip(METHODS, costs))


def full_select_only(t, library):
    """Control: same full candidate constructors, validate the winner only."""
    candidates = (reuse(t, library), factor(tuple(anf(t))), shannon(t))
    p = min((p for p in candidates if p is not None), key=lambda p: p.cost)
    if not validate(p, t):
        raise AssertionError("invalid full-control witness")
    return p


def clear_caches():
    for fn in (factor, shannon, factor_cost, shannon_cost):
        fn.cache_clear()


def run_policy(policy, t, library):
    if policy == "full":
        return solve(t, library, "full")[0]
    if policy == "full_select_only":
        return full_select_only(t, library)
    if policy == "verified":
        return verified_solve(t, library)[0]
    raise ValueError("unknown policy")


def audit(library, targets=range(65536)):
    """Independently check every candidate cost and selected witness."""
    clear_caches()
    rows = []
    differences = []
    legacy_worse = []
    wins = Counter()
    reuse_hits = 0
    for t in targets:
        p, winner, predicted = verified_solve(t, library)
        candidates = (reuse(t, library), factor(tuple(anf(t))), shannon(t))
        for candidate in candidates:
            if candidate is not None and not validate(candidate, t):
                raise AssertionError("invalid independent baseline witness")
        actual = dict(zip(METHODS, (c.cost if c is not None else None
                                    for c in candidates)))
        full_index = min((i for i, c in enumerate(candidates) if c is not None),
                         key=lambda i: candidates[i].cost)
        full = candidates[full_index]
        regret = p.cost - full.cost
        if predicted != actual or p != full or winner != METHODS[full_index]:
            differences.append(dict(table=t, predicted=predicted, actual=actual,
                                    full=full.cost, verified=p.cost,
                                    winner=winner, regret=regret))
        if candidates[0] is not None:
            reuse_hits += 1
            # E30 reuse_first selects reuse on hits, full otherwise.
            legacy_regret = candidates[0].cost - full.cost
            if legacy_regret > 0:
                legacy_worse.append(dict(table=t, full=full.cost,
                                         reuse_first=candidates[0].cost,
                                         regret=legacy_regret))
        wins[winner] += 1
        rows.append([t, full.cost, p.cost, predicted["reuse"],
                     predicted["factor"], predicted["shannon"], winner])
        if len(rows) % 8192 == 0:
            print("Audit progress:", len(rows), flush=True)
    regrets = [row[2] - row[1] for row in rows]
    return dict(n=len(rows), equal_full=sum(r == 0 for r in regrets),
                max_regret=max(regrets, default=0), min_regret=min(regrets, default=0),
                certificate_mismatches=len(differences), differences=differences,
                reuse_hits=reuse_hits, winner_counts=dict(wins),
                legacy_worse=len(legacy_worse),
                legacy_max_regret=max((r["regret"] for r in legacy_worse), default=0),
                legacy_counterexamples=legacy_worse,
                columns=["table", "full", "verified", "reuse_cost",
                         "factor_cost", "shannon_cost", "winner"], rows=rows)


def timing(library, targets, repeats=12):
    """Each of six policy permutations occurs equally often per cache mode."""
    orders = list(permutations(POLICIES))
    if type(repeats) is not int or repeats < len(orders) or repeats % len(orders):
        raise ValueError("repeats must be a positive multiple of six")
    targets = list(targets)
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("nonempty distinct timing targets required")
    records, expected = [], {}
    for mode in ("warm", "cold"):
        for rep in range(repeats):
            order = orders[rep % len(orders)]
            batch = list(targets)
            Random(32100 + rep).shuffle(batch)
            times = {}
            for policy in order:
                clear_caches()
                elapsed = 0.0
                for t in batch:
                    if mode == "cold":
                        clear_caches()
                    start = perf_counter()
                    p = run_policy(policy, t, library)
                    elapsed += perf_counter() - start
                    key = t
                    if expected.setdefault(key, p.cost) != p.cost:
                        raise AssertionError("timing cost disagreement")
                times[policy] = elapsed
            records.append(dict(mode=mode, repeat=rep, order=list(order),
                                seconds=times))
    summary = {}
    for mode in ("warm", "cold"):
        group = [r["seconds"] for r in records if r["mode"] == mode]
        cell = dict(median_seconds={p: median(r[p] for r in group) for p in POLICIES})
        for control in ("full", "full_select_only"):
            ratios = [r[control] / r["verified"] for r in group]
            cell[control + "_speedup"] = dict(median=median(ratios),
                                              minimum=min(ratios), maximum=max(ratios))
        summary[mode] = cell
    return dict(records=records, summary=summary, repeats=repeats,
                targets=targets, n=len(targets))


def run():
    start = perf_counter()
    library = enumerate_programs(7)
    setup = perf_counter() - start
    # Freeze timing sample before the exhaustive check. This is not a
    # prospective holdout: E31 already inspected the complete finite domain.
    targets = Random(32000).sample(range(65536), 720)
    bench = timing(library, targets)
    result = audit(library)
    passed = (result["n"] == 65536 and result["equal_full"] == 65536
              and result["certificate_mismatches"] == 0
              and result["min_regret"] == result["max_regret"] == 0
              and result["reuse_hits"] == 43680
              and result["legacy_worse"] == 641
              and result["legacy_max_regret"] == 3)
    return dict(pass_audit=passed, audit=result, timing=bench,
                library_size=len(library), library_setup_seconds=setup,
                limitations=[
                    "Exact costs for fixed E28 candidates, not global AST optimality",
                    "On-demand scalar DP, no precomputed target-answer table",
                    "One selected top-level witness; recursive constructor may explore choices",
                    "Full validates all candidates; full_select_only validates winner only",
                    "Fixed four-variable fully specified targets, not inductive learning",
                    "Timing before census; balanced order, same shuffled batch across policies",
                    "Cold clears both cost and witness caches; resident library; clearing excluded",
                    "Repeated timings share machine and targets; no independent prospective holdout",
                    "Performance is measured, not guaranteed; E12 autonomy NO-GO unchanged",
                ])


if __name__ == "__main__":
    path = Path("results_e32_verified_routing.json")
    if path.exists():
        raise FileExistsError(path)
    result = run()
    with path.open("x") as f:
        json.dump(result, f, separators=(",", ":"), allow_nan=False)
    print("audit", {k: v for k, v in result["audit"].items()
                    if k not in ("rows", "differences", "legacy_counterexamples")})
    print("first certificate mismatches", result["audit"]["differences"][:10])
    print("timing", result["timing"]["summary"])
    print("library_setup_seconds", result["library_setup_seconds"])
    print("PASS_AUDIT:", result["pass_audit"])
    print("Full results:", path)
    if not result["pass_audit"]:
        raise SystemExit(1)
