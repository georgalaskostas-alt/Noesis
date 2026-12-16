"""E31: exhaustive reuse-hit counterexample audit and repeated paired timing."""
import json
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
from run_e28_compositional import factor,shannon,reuse,validate,anf,exact_layers,support,enumerate_programs
from run_e29_hybrid import sample,balanced_quotas
from run_e30_adaptive import solve

def audit(library,covered):
    # Enumerate every reachable XOR table, retaining its cheapest library pair.
    costs={}
    for a in library.values():
        for b in library.values():
            t=a.table^b.table
            if t in covered: continue
            c=a.cost+b.cost+1
            if c<costs.get(t,1000000): costs[t]=c
    failures=[]
    counts={}
    for t,c in sorted(costs.items()):
        r=reuse(t,library)
        if r is None or r.cost!=c or not validate(r,t):
            raise AssertionError("reuse census mismatch")
        f=factor(tuple(anf(t))); s=shannon(t)
        if not validate(f,t) or not validate(s,t): raise AssertionError("invalid witness")
        d=max(i.bit_count() for i in anf(t))
        counts[d]=counts.get(d,0)+1
        if min(f.cost,s.cost)<c:
            failures.append(dict(table=t,degree=d,reuse=c,factor=f.cost,shannon=s.cost))
    return dict(hits=len(costs),by_degree=counts,counterexamples=failures)

def holdout(covered,n=120):
    strata={2:[],3:[],4:[]}
    for t in range(65536):
        if t not in covered and support(t)==4:
            strata[max(i.bit_count() for i in anf(t))].append(t)
    rng=Random(28000)
    excluded={t for ts in strata.values() for t in rng.sample(ts,min(120,len(ts)))}
    q,_=balanced_quotas(strata,excluded,3,120)
    for seed in (29000,29001,29002):
        excluded.update(t for _,t in sample(strata,seed,q,excluded))
    fresh={d:ts for d,ts in strata.items() if d!=2}
    for seed in (30000,30001,30002):
        excluded.update(t for _,t in sample(fresh,seed,120,excluded))
    return sample(fresh,31000,n,excluded)

def timing(targets,library,repeats=8):
    if repeats<2 or repeats%2: raise ValueError("positive even repeats required")
    records=[]
    baseline={}
    for mode in ("warm","cold"):
        for rep in range(repeats):
            order=["full","reuse_first"] if rep%2==0 else ["reuse_first","full"]
            batch=list(targets); Random(31100+rep).shuffle(batch)
            times={}
            for policy in order:
                factor.cache_clear(); shannon.cache_clear()
                elapsed=0
                for _,t in batch:
                    if mode=="cold": factor.cache_clear(); shannon.cache_clear()
                    start=perf_counter(); p,_=solve(t,library,policy); elapsed+=perf_counter()-start
                    key=(policy,t)
                    if key in baseline and baseline[key]!=p.cost: raise AssertionError("unstable cost")
                    baseline[key]=p.cost
                times[policy]=elapsed
            records.append(dict(mode=mode,repeat=rep,order=order,seconds=times,
                reduction=1-times["reuse_first"]/times["full"]))
    regrets=[baseline["reuse_first",t]-baseline["full",t] for _,t in targets]
    if min(regrets)<0: raise AssertionError("baseline violated")
    return dict(n=len(targets),equal_full=sum(x==0 for x in regrets),max_regret=max(regrets),
        median_reduction={m:median(r["reduction"] for r in records if r["mode"]==m) for m in ("warm","cold")},
        records=records,rows=[dict(degree=d,table=t,full=baseline["full",t],reuse_first=baseline["reuse_first",t]) for d,t in targets])

def run(n=120,repeats=8):
    covered=set().union(*exact_layers(11).values())
    targets=holdout(covered,n)
    start=perf_counter(); library=enumerate_programs(7); setup=perf_counter()-start
    # Freeze holdout and policy before census; timing first to avoid census cache effects.
    bench=timing(targets,library,repeats)
    census=audit(library,covered)
    return dict(library_setup_seconds=setup,holdout=bench,census=census,
        limitations=["Fixed four-variable grammar and library; no global optimality",
        "Holdout excludes reconstructed E28-E30 defaults, not every prior task",
        "Census covers reuse hits outside cost<=11, not other grammars",
        "Timing repetitions share hardware and targets; not independent samples",
        "Fully specified truth tables; no inductive learning"])
if __name__=="__main__":
    path=Path("results_e31_robustness.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    print("holdout",{k:v for k,v in r["holdout"].items() if k not in ("rows","records")})
    print("timing records",r["holdout"]["records"])
    print("census",{k:v for k,v in r["census"].items() if k!="counterexamples"})
    print("counterexamples",len(r["census"]["counterexamples"]))
    print("Full results:",path)
