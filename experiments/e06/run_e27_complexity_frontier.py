"""E27: exhaustive structural census of the audited four-variable space."""
import json
from pathlib import Path
from collections import Counter
from run_e26_completeness_audit import exact_layers, support

def anf(t):
    a=[(t>>i)&1 for i in range(16)]
    for bit in (1,2,4,8):
        for i in range(16):
            if i&bit: a[i]^=a[i^bit]
    return [i for i,v in enumerate(a) if v]

def affine_tables():
    return [sum(((c^((m&x).bit_count()&1))<<x) for x in range(16))
            for m in range(16) for c in range(2)]

AFFINE=affine_tables()

def metrics(t):
    terms=anf(t)
    return dict(degree=max((i.bit_count() for i in terms),default=0),
        nonlinearity=min((t^a).bit_count() for a in AFFINE),
        weight=t.bit_count(),anf_terms=len(terms))

def run():
    best={}
    for cost,layer in exact_layers(11).items():
        for t in layer: best.setdefault(t,cost)
    if len(best)!=17481: raise AssertionError("E26 baseline mismatch")
    groups={}; rows=[]
    for t in range(65536):
        s=support(t)
        if s!=4: continue
        m=metrics(t); cost=best.get(t)
        rows.append(dict(table=t,min_cost=cost,**m))
        for name,value in m.items():
            cell=groups.setdefault(name,{}).setdefault(value,Counter())
            cell["total"]+=1
            cell["covered"]+=cost is not None
            if cost is not None: cell["cost_sum"]+=cost
    summary={}
    for name,bins in groups.items():
        summary[name]={v:dict(total=c["total"],covered=c["covered"],
            uncovered=c["total"]-c["covered"],coverage=c["covered"]/c["total"],
            mean_observed_cost=c["cost_sum"]/c["covered"] if c["covered"] else None)
            for v,c in sorted(bins.items())}
    return dict(total=len(rows),covered=sum(r["min_cost"] is not None for r in rows),
        summary=summary,rows=rows,
        limitations=["Uncovered minimum costs are right-censored above 11",
        "Observed mean cost is conditional on coverage",
        "Marginal associations are descriptive, not causal",
        "Full four-variable Boolean census, not general program synthesis"])

if __name__=="__main__":
    path=Path("results_e27_complexity_frontier.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,separators=(",",":"))
    print("support4 total",r["total"],"covered",r["covered"])
    for name,bins in r["summary"].items():
        for v,cell in bins.items(): print(name,v,cell)
    print("Full results:",path)
