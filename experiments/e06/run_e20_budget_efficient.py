"""E20: bounded-cost exploration from a shared deterministic frontier."""
import json
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter
from noesis_synth import unary,binary
from noesis_constructive_search import ConstructiveStream,collect
from run_e09_productivity_calibration import make_seed

POLICIES=("plain","portfolio_random","portfolio_diverse")
FAMILIES=("shifted","bitvector_grammar")

def frontier(policy,seed,budget=8000,attempt_cap=2000,max_cost=9):
    if policy not in POLICIES or min(budget,attempt_cap,max_cost)<1:
        raise ValueError("invalid configuration")
    start=perf_counter()
    rng=Random(seed)
    programs={}
    stream=ConstructiveStream((),(),"boolean",7)
    base_budget=budget if policy=="plain" else max(1,budget*80//100)
    work,attempts=collect(stream,base_budget,attempt_cap,programs)
    base_work=work
    exploratory=distance_checks=0
    while policy!="plain" and work<budget and attempts<attempt_cap:
        remaining=min(max_cost,budget-work)
        parents=[p for p in programs.values() if p.cost+1<=remaining]
        if not parents:
            break
        a=rng.choice(parents)
        partners=[p for p in parents if a.cost+p.cost+1<=remaining]
        if not partners or rng.random()<0.2:
            p=unary("not",a)
        else:
            sample=rng.sample(partners,min(8,len(partners)))
            if policy=="portfolio_diverse":
                distance_checks+=len(sample)
                b=max(sample,key=lambda x:(a.table^x.table).bit_count())
            else:
                b=sample[0]
            p=binary(rng.choice(("and","or","xor")),a,b)
        work+=p.cost
        attempts+=1
        exploratory+=1
        old=programs.get(p.table)
        if old is None or p.cost<old.cost:
            programs[p.table]=p
    return set(programs),{"work":work,"attempts":attempts,
        "unique":len(programs),"duplicates":attempts-len(programs),
        "base_work":base_work,"exploratory_attempts":exploratory,
        "distance_checks":distance_checks,"seconds":perf_counter()-start}

def run(seeds=tuple(range(21000,21006)),budget=8000,attempt_cap=2000,
        n_train=80,n_validation=40,n_target=30,max_cost=9):
    if not seeds or len(set(seeds))!=len(seeds):
        raise ValueError("distinct seeds required")
    rows=[]; telemetry=[]
    for seed in seeds:
        _,_,_,targets,_=make_seed(seed,n_train,n_validation,n_target,
                                  5,16,attempt_cap,5)
        fs={}; reports={}
        for policy in POLICIES:
            fs[policy],reports[policy]=frontier(policy,seed+910000,
                                               budget,attempt_cap,max_cost)
        for policy in POLICIES:
            telemetry.append({"seed":seed,"policy":policy,**reports[policy],
                "new_signatures":len(fs[policy]-fs["plain"]),
                "lost_signatures":len(fs["plain"]-fs[policy])})
        for family in FAMILIES:
            for target in targets[family]:
                rows.append({"seed":seed,"family":family,
                    "hits":{p:target.table in fs[p] for p in POLICIES}})
    summary={}
    for family in FAMILIES:
        cells=[r["hits"] for r in rows if r["family"]==family]
        summary[family]={p:{"recall":mean(c[p] for c in cells),
            "new":sum(c[p] and not c["plain"] for c in cells),
            "lost":sum(c["plain"] and not c[p] for c in cells)}
            for p in POLICIES}
    return {"parameters":{"seeds":list(seeds),"budget":budget,
            "attempt_cap":attempt_cap,"max_cost":max_cost,"base_fraction":0.8},
            "summary":summary,"telemetry":telemetry,"rows":rows,
            "limitations":["Exploratory synthetic tasks; no independent replication",
            "AST work is a proxy; wall time includes search but excludes training",
            "Fixed 80/20 split and cost cap are unvalidated design choices"]}

if __name__=="__main__":
    result=run()
    Path("results_e20_budget_efficient.json").write_text(json.dumps(result,indent=2))
    for family,policies in result["summary"].items():
        for policy,cell in policies.items():
            print(family,policy,cell)
    for policy in POLICIES:
        cells=[r for r in result["telemetry"] if r["policy"]==policy]
        print("cost",policy,{k:round(mean(r[k] for r in cells),6)
            for k in ("work","attempts","unique","duplicates","base_work",
                      "exploratory_attempts","distance_checks","seconds",
                      "new_signatures","lost_signatures")})
    print("Full results: results_e20_budget_efficient.json")
