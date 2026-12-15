"""E29: paired hybrid selection on disjoint stratified Boolean targets."""
import json
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter
from run_e28_compositional import factor,shannon,reuse,validate,anf,exact_layers,support,enumerate_programs

METHODS=("factor","shannon","reuse")
def select(t,library,cold=False):
    if cold:
        factor.cache_clear()
        shannon.cache_clear()
    candidates={}
    times={}
    for name,fn in (("factor",lambda:factor(tuple(anf(t)))),("shannon",lambda:shannon(t)),("reuse",lambda:reuse(t,library))):
        start=perf_counter()
        p=fn()
        if p is not None and not validate(p,t):
            raise AssertionError("invalid witness")
        times[name]=perf_counter()-start
        candidates[name]=p
    start=perf_counter()
    winner=min((k for k in METHODS if candidates[k] is not None),key=lambda k:candidates[k].cost)
    overhead=perf_counter()-start
    return candidates,winner,times,overhead

def balanced_quotas(strata,excluded,seed_count,requested):
    """Fixed per-degree quotas, feasible across all seeds without replacement."""
    if seed_count<1 or requested<1:
        raise ValueError("invalid sampling configuration")
    available={d:sum(t not in excluded for t in ts) for d,ts in strata.items()}
    quotas={d:min(requested,count//seed_count) for d,count in available.items()}
    if not quotas or any(q<1 for q in quotas.values()):
        raise ValueError("insufficient disjoint targets for at least one degree")
    return quotas,available

def sample(strata,seed,n,excluded):
    rng=Random(seed)
    sampled=[]
    for d,ts in strata.items():
        required=n[d] if isinstance(n,dict) else n
        candidates=[t for t in ts if t not in excluded]
        if required<1 or required>len(candidates):
            raise ValueError("insufficient targets for degree %s: requested %s, available %s"
                             %(d,required,len(candidates)))
        sampled.extend((d,t) for t in rng.sample(candidates,required))
    return sampled

def run(seeds=(29000,29001,29002),n_per_degree=120):
    if not seeds or len(set(seeds))!=len(seeds) or n_per_degree<1:
        raise ValueError("invalid configuration")
    covered=set().union(*exact_layers(11).values())
    strata={2:[],3:[],4:[]}
    for t in range(65536):
        if t not in covered and support(t)==4:
            strata[max(i.bit_count() for i in anf(t))].append(t)
    rng=Random(28000)
    excluded={t for ts in strata.values() for t in rng.sample(ts,min(120,len(ts)))}
    quotas,available=balanced_quotas(strata,excluded,len(seeds),n_per_degree)
    start=perf_counter()
    library=enumerate_programs(7)
    setup=perf_counter()-start
    rows=[]
    for seed in seeds:
        targets=sample(strata,seed,quotas,excluded)
        excluded.update(t for _,t in targets)
        Random(seed+1).shuffle(targets)
        factor.cache_clear(); shannon.cache_clear()
        for d,t in targets:
            ps,w,times,overhead=select(t,library)
            costs={k:p.cost if p is not None else None for k,p in ps.items()}
            if any(c is not None and c<=11 for c in costs.values()):
                raise AssertionError("E26 contradiction")
            rows.append(dict(seed=seed,degree=d,table=t,costs=costs,winner=w,
                hybrid=costs[w],warm_seconds=times,selection_seconds=overhead))
    # Cold timing on the identical targets; cache clearing excluded from timings.
    for r in rows:
        ps,w,times,overhead=select(r["table"],library,cold=True)
        if w!=r["winner"] or any((p.cost if p is not None else None)!=r["costs"][k] for k,p in ps.items()):
            raise AssertionError("cache-dependent result")
        r["cold_seconds"]=times
        r["cold_selection_seconds"]=overhead
    def summarize(cells):
        out={}
        for k in METHODS+("hybrid",):
            costs=[r["hybrid"] if k=="hybrid" else r["costs"][k] for r in cells]
            valid=[c for c in costs if c is not None]
            out[k]=dict(hits=len(valid),total=len(cells),mean_cost=mean(valid) if valid else None,
                within15=sum(c<=15 for c in valid),within21=sum(c<=21 for c in valid),
                paired_hybrid_saving=mean(c-r["hybrid"] for c,r in zip(costs,cells) if c is not None) if valid else None,
                strict_hybrid_wins=sum(c is not None and r["hybrid"]<c for c,r in zip(costs,cells)))
        out["winner_counts"]={k:sum(r["winner"]==k for r in cells) for k in METHODS}
        return out
    timing={}
    for mode in ("warm","cold"):
        timing[mode]={k:sum(r[mode+"_seconds"][k] for r in rows) for k in METHODS}
        timing[mode]["hybrid"]=sum(timing[mode].values())+sum(r["selection_seconds" if mode=="warm" else "cold_selection_seconds"] for r in rows)
    return dict(seeds=list(seeds),n_per_degree=n_per_degree,
        sampling=dict(requested_per_degree_per_seed=n_per_degree,
                      available_after_e28=available,quota_per_degree_per_seed=quotas,
                      total_targets=len(rows),disjoint_target_count=len({r["table"] for r in rows})),
        library_size=len(library),
        library_setup_seconds=setup,summary=summarize(rows),
        by_degree={str(d):summarize([r for r in rows if r["degree"]==d]) for d in strata},
        timing=timing,rows=rows,limitations=[
        "Fully specified Boolean targets, not inductive learning",
        "Disjoint from reconstructed default E28 sample, not all prior experiments",
        "Balanced available quotas by degree across seeds, not equal degree strata or population weighted",
        "Hybrid minimum is guaranteed among candidates, not global optimum",
        "Timing includes witness validation; hybrid sums component times and selection overhead",
        "Cold clears factor and Shannon caches per target, library remains resident",
        "No external domain or independent replication"])
if __name__=="__main__":
    path=Path("results_e29_hybrid.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    print("sampling",r["sampling"])
    for k,v in r["summary"].items(): print(k,v)
    print("by_degree",r["by_degree"])
    print("timing",r["timing"],"library_setup",r["library_setup_seconds"])
    print("Full results:",path)
