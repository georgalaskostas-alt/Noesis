"""E31: exhaustive routing audit and repeated timing."""

import json
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from run_e30_adaptive import solve
from run_e28_compositional import (
    factor, shannon, enumerate_programs
)


def audit(library, targets=range(65536)):
    n = 0
    worse = []
    max_regret = 0
    reuse_hits = 0

    for t in targets:
        full, _ = solve(t, library, "full")
        routed, calls = solve(
            t, library, "reuse_first"
        )

        regret = routed.cost - full.cost

        if regret < 0:
            raise AssertionError("Baseline violated")

        n += 1
        reuse_hits += len(calls) == 1

        if regret:
            worse.append({
                "table": t,
                "full": full.cost,
                "routed": routed.cost,
                "regret": regret
            })
            max_regret = max(max_regret, regret)

        if n % 8192 == 0:
            print("Audit progress:", n, flush=True)

    return dict(
        n=n,
        reuse_hits=reuse_hits,
        equal=n-len(worse),
        max_regret=max_regret,
        counterexamples=worse
    )


def timing(library, targets, repeats=8):
    if repeats < 2 or repeats % 2:
        raise ValueError("Positive even repeats required")

    rows = []

    for mode in ("warm", "cold"):
        for i in range(repeats):
            order = (
                ("full", "reuse_first")
                if i % 2 == 0
                else ("reuse_first", "full")
            )

            row = dict(
                mode=mode,
                repeat=i,
                order=order
            )

            for policy in order:
                factor.cache_clear()
                shannon.cache_clear()
                elapsed = 0

                for t in targets:
                    if mode == "cold":
                        factor.cache_clear()
                        shannon.cache_clear()

                    start = perf_counter()
                    solve(t, library, policy)
                    elapsed += perf_counter() - start

                row[policy] = elapsed

            rows.append(row)

    summary = {}

    for mode in ("warm", "cold"):
        group = [
            r for r in rows if r["mode"] == mode
        ]

        ratios = [
            r["full"] / r["reuse_first"]
            for r in group
        ]

        summary[mode] = dict(
            full_median=median(
                r["full"] for r in group
            ),
            reuse_first_median=median(
                r["reuse_first"] for r in group
            ),
            paired_speedup_median=median(ratios),
            paired_speedup_min=min(ratios),
            paired_speedup_max=max(ratios)
        )

    return dict(rows=rows, summary=summary)


def run():
    start = perf_counter()
    library = enumerate_programs(7)
    setup = perf_counter() - start

    result = audit(library)

    targets = Random(31000).sample(
        range(65536), 720
    )

    return dict(
        audit=result,
        timing=timing(library, targets),
        timing_targets=targets,
        library_setup_seconds=setup,
        limitations=[
            "Finite four-variable Boolean domain",
            "Not an independent prospective holdout",
            "Fixed candidate generators, not global optimum",
            "Timing sample may overlap earlier experiments",
            "Eight paired repeats per cache mode",
            "Resident library",
            "Cache clearing and setup excluded from timing",
            "Fully specified targets, not inductive learning"
        ]
    )


if __name__ == "__main__":
    path = Path("results_e31_routing_audit.json")

    if path.exists():
        raise FileExistsError(path)

    r = run()

    with path.open("x") as f:
        json.dump(r, f, indent=2)

    print("audit", {
        k: v for k, v in r["audit"].items()
        if k != "counterexamples"
    })

    print(
        "first counterexamples",
        r["audit"]["counterexamples"][:10]
    )

    print("timing", r["timing"]["summary"])
    print("library_setup", r["library_setup_seconds"])
    print("Full results:", path)
