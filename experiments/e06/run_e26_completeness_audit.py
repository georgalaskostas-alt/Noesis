"""E26: exact-size truth-table DP, independent of production constructors."""
import json
from pathlib import Path
from collections import Counter
from time import perf_counter
from run_e22_semantic_pruning import frontier

def exact_layers(max_cost=11):
    if not 1<=max_cost<=11:
        raise ValueError("audit bound is 1..11")
    atoms={0,65535}
    atoms.update(sum(1<<x for x in range(16) if x & (1<<i)) for i in range(4))
    layers={1:atoms}
    for c in range(2,max_cost+1):
        out={65535-t for t in layers[c-1]}
        # All exact-size child semantics, including nonminimal representatives.
        for a in range(1,c-1):
            b=c-1-a
            for x in layers[a]:
                for y in layers[b]:
                    out.update((x&y,x|y,x^y))
        layers[c]=out
    return layers

def support(t):
    return sum(any(((t>>x)^(t>>(x^(1<<i))))&1 for x in range(16)) for i in range(4))

def run(max_cost=11):
    start=perf_counter()
    layers=exact_layers(max_cost)
    oracle_seconds=perf_counter()-start
    best={}; production_best={}; audit=[]
    for c,layer in layers.items():
        for t in layer:
            best.setdefault(t,c)
        actual,telemetry=frontier("precheck_discount",1000000,1000000,max_cost=c)
        for t in actual:
            production_best.setdefault(t,c)
        missing=set(best)-actual
        extra=actual-set(best)
        audit.append(dict(cost=c,exact_size=len(layer),oracle_unique=len(best),
            production_unique=len(actual),completed=telemetry["completed_cost"],
            missing=sorted(missing),extra=sorted(extra)))
    mismatch=[t for t in set(best)|set(production_best) if best.get(t)!=production_best.get(t)]
    uncovered=set(range(65536))-set(best)
    return dict(audit=audit,oracle_seconds=oracle_seconds,
        minimality_mismatches=sorted(mismatch),
        covered_by_support=dict(Counter(support(t) for t in best)),
        uncovered_by_support=dict(Counter(support(t) for t in uncovered)),
        minimum_cost_histogram=dict(Counter(best.values())),
        pass_audit=not mismatch and all(not r["missing"] and not r["extra"] and r["completed"]==r["cost"] for r in audit),
        limitations=["Exact-size semantic DP, not raw syntax enumeration",
        "Minimality is relative to the fixed Boolean grammar and audited cost ceiling",
        "No target-distribution or autonomous synthesis validation"])

if __name__=="__main__":
    path=Path("results_e26_completeness_audit.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    for row in r["audit"]:
        print({**row,"missing":len(row["missing"]),"extra":len(row["extra"])})
    for k,v in r.items():
        if k!="audit": print(k,v if k!="minimality_mismatches" else len(v))
    print("Full results:",path)
    if not r["pass_audit"]: raise SystemExit(1)
