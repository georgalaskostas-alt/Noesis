"""E25: isolate maximum AST cost under fixed resource caps."""
import json
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from run_e22_semantic_pruning import frontier, FAMILIES
from run_e09_productivity_calibration import make_seed
from run_e21_target_audit import features, cluster_interval
from noesis_synth import enumerate_programs

DEPTHS=(9,10,11)

def run(seeds=tuple(range(26000,26012)),n_target=30,depths=DEPTHS,budget=1000000,repeats=21):
    if not seeds or len(set(seeds))!=len(seeds) or min(n_target,repeats,budget)<1 or not depths or tuple(sorted(set(depths)))!=tuple(depths) or min(depths)<1:
        raise ValueError("invalid configuration")
    oracle=enumerate_programs(7)
    fs={}; telemetry={}
    for depth in depths:
        name=str(depth); times=[]
        for _ in range(repeats):
            start=perf_counter()
            f,t=frontier("precheck_discount",budget,budget,max_cost=depth)
            times.append(perf_counter()-start)
        if fs and not next(reversed(fs.values()))<=f:
            raise AssertionError("frontier not nested")
        fs[name]=f
        telemetry[name]={**t,"median_seconds":median(times),"times":times,
            "complete_layers_verified":{str(c):set(k for k,p in oracle.items() if p.cost<=c)<=f
                for c in range(1,min(7,t["completed_cost"])+1)}}
    base=str(depths[0]); rows=[]
    for seed in seeds:
        _,_,_,targets,_=make_seed(seed,80,40,n_target,5,16,2000,5)
        for family in FAMILIES:
            for p in targets[family]:
                hits={k:p.table in f for k,f in fs.items()}
                hits["plain"]=hits[base]
                rows.append(dict(seed=seed,family=family,**features(p,oracle),hits=hits))
    summary={}
    for family in FAMILIES:
        cells=[r for r in rows if r["family"]==family]
        hard=[r for r in cells if r["support"]==4]
        summary[family]={k:dict(recall=mean(r["hits"][k] for r in cells),
            new=sum(r["hits"][k] and not r["hits"][base] for r in cells),
            lost=sum(r["hits"][base] and not r["hits"][k] for r in cells),
            support4_n=len(hard),support4_hits=sum(r["hits"][k] for r in hard),
            support4_recall=mean(r["hits"][k] for r in hard) if hard else None,
            delta_ci=cluster_interval(cells,k)) for k in fs}
    return dict(seeds=list(seeds),depths=list(depths),budget=budget,attempt_cap=budget,baseline=base,
        telemetry=telemetry,summary=summary,rows=rows,
        limitations=["Fixed discounted proxy, not equal actual compute",
        "Target generation parameters fixed across depths",
        "Fresh seed IDs do not guarantee semantic holdout",
        "Boolean membership only; exploratory intervals without multiplicity adjustment",
        "Timing in fixed depth order; potential order effects"])

if __name__=="__main__":
    path=Path("results_e25_depth_expansion.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    for k,t in r["telemetry"].items(): print("cost",k,{a:b for a,b in t.items() if a!="times"})
    for family,s in r["summary"].items():
        for k,t in s.items(): print(family,k,t)
    print("Full results:",path)
