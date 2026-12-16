"""E30: adaptive routing versus full hybrid on fresh degree 3/4 targets."""
import json
from pathlib import Path
from random import Random
from time import perf_counter
from statistics import mean
from run_e28_compositional import factor,shannon,reuse,validate,anf,exact_layers,support,enumerate_programs
from run_e29_hybrid import sample,balanced_quotas

POLICIES=("full","reuse_first","reuse_factor","adaptive")
def solve(t,library,policy):
    if policy not in POLICIES: raise ValueError("unknown policy")
    calls=[]
    def invoke(name):
        calls.append(name)
        p={"reuse":lambda:reuse(t,library),"factor":lambda:factor(tuple(anf(t))),
           "shannon":lambda:shannon(t)}[name]()
        if p is not None and not validate(p,t): raise AssertionError("invalid witness")
        return p
    r=invoke("reuse")
    if policy!="full" and r is not None:
        return r,calls
    f=invoke("factor")
    if policy=="reuse_factor" or (policy=="adaptive" and f.cost<=21):
        return f,calls
    s=invoke("shannon")
    return min((p for p in (r,f,s) if p is not None),key=lambda p:p.cost),calls

def run(seeds=(30000,30001,30002),n=120):
    if not seeds or len(set(seeds))!=len(seeds) or n<1: raise ValueError("invalid sample")
    covered=set().union(*exact_layers(11).values())
    strata={2:[],3:[],4:[]}
    for t in range(65536):
        if t not in covered and support(t)==4:
            strata[max(i.bit_count() for i in anf(t))].append(t)
    rng=Random(28000)
    excluded={t for ts in strata.values() for t in rng.sample(ts,min(120,len(ts)))}
    quotas,_=balanced_quotas(strata,excluded,3,120)
    for seed in (29000,29001,29002):
        excluded.update(t for _,t in sample(strata,seed,quotas,excluded))
    fresh={d:ts for d,ts in strata.items() if d!=2}
    targets=[]
    for seed in seeds:
        batch=sample(fresh,seed,n,excluded)
        excluded.update(t for _,t in batch)
        Random(seed+1).shuffle(batch)
        targets.extend(dict(seed=seed,degree=d,table=t) for d,t in batch)
    start=perf_counter(); library=enumerate_programs(7); setup=perf_counter()-start
    for mode in ("warm","cold"):
        for policy in POLICIES:
            factor.cache_clear(); shannon.cache_clear()
            last=None
            for row in targets:
                if mode=="cold" or row["seed"]!=last:
                    factor.cache_clear(); shannon.cache_clear()
                last=row["seed"]
                start=perf_counter(); p,calls=solve(row["table"],library,policy); elapsed=perf_counter()-start
                if p.cost<=11: raise AssertionError("oracle contradiction")
                cell=row.setdefault(policy,{"cost":p.cost,"calls":calls})
                if cell["cost"]!=p.cost or cell["calls"]!=calls: raise AssertionError("cache-dependent result")
                cell[mode+"_seconds"]=elapsed
    def summary(rows):
        out={}
        for policy in POLICIES:
            cells=[r[policy] for r in rows]
            regrets=[r[policy]["cost"]-r["full"]["cost"] for r in rows]
            if min(regrets)<0: raise AssertionError("full baseline violated")
            out[policy]=dict(n=len(rows),mean_cost=mean(c["cost"] for c in cells),
                mean_regret=mean(regrets),max_regret=max(regrets),equal_full=sum(x==0 for x in regrets),
                within15=sum(c["cost"]<=15 for c in cells),within21=sum(c["cost"]<=21 for c in cells),
                mean_calls=mean(len(c["calls"]) for c in cells),
                warm_seconds=sum(c["warm_seconds"] for c in cells),cold_seconds=sum(c["cold_seconds"] for c in cells))
        return out
    return dict(seeds=list(seeds),library_setup_seconds=setup,summary=summary(targets),
        by_degree={str(d):summary([r for r in targets if r["degree"]==d]) for d in fresh},
        rows=targets,limitations=["Degree 2 exhausted by E28/E29; excluded",
        "Reconstructed default E28/E29 samples excluded, not all prior tasks",
        "Adaptive threshold 21 fixed before evaluation; not learned",
        "Full truth tables supplied; no inductive learning",
        "Single timing pass per policy/mode, fixed order, resident library"])
if __name__=="__main__":
    path=Path("results_e30_adaptive.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    for k,v in r["summary"].items(): print(k,v)
    print("by_degree",r["by_degree"])
    print("library_setup",r["library_setup_seconds"])
    print("Full results:",path)
