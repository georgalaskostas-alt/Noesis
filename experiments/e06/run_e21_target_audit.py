"""E21: post-hoc target distribution audit; Boolean membership only."""
import json
from pathlib import Path
from random import Random
from statistics import mean
from noesis_synth import enumerate_programs
from run_e20_budget_efficient import frontier,POLICIES,FAMILIES
from run_e09_productivity_calibration import make_seed

def features(p,oracle):
    t=p.table
    support=sum(any(((t>>x)^(t>>(x^(1<<i))))&1
                    for x in range(16)) for i in range(4))
    return {"source_cost":p.cost,"support":support,
            "ones":t.bit_count(),"min_cost_le7":oracle[t].cost if t in oracle else None}

def cluster_interval(rows,policy,repeats=2000):
    groups={}
    for r in rows:
        groups.setdefault(r["seed"],[]).append(int(r["hits"][policy])-int(r["hits"]["plain"]))
    if not groups or repeats<1:
        raise ValueError("empty bootstrap")
    clusters=list(groups.values())
    rng=Random(22101)
    draws=[]
    for _ in range(repeats):
        sample=[rng.choice(clusters) for _ in clusters]
        draws.append(mean(x for group in sample for x in group))
    draws.sort()
    return [draws[int(.025*(repeats-1))],draws[int(.975*(repeats-1))]]

def summarize(rows):
    return {p:{"n":len(rows),"recall":mean(r["hits"][p] for r in rows),
               "new":sum(r["hits"][p] and not r["hits"]["plain"] for r in rows),
               "lost":sum(r["hits"]["plain"] and not r["hits"][p] for r in rows)}
            for p in POLICIES}

def run(seeds=tuple(range(22000,22012)),n_target=30,budget=8000,attempt_cap=2000):
    if not seeds or len(set(seeds))!=len(seeds) or min(n_target,budget,attempt_cap)<1:
        raise ValueError("invalid configuration")
    oracle=enumerate_programs(7)
    rows=[]
    for seed in seeds:
        fs={p:frontier(p,seed+910000,budget,attempt_cap,9)[0] for p in POLICIES}
        _,_,_,targets,_=make_seed(seed,80,40,n_target,5,16,attempt_cap,5)
        for family in FAMILIES:
            for target in targets[family]:
                rows.append({"seed":seed,"family":family,"table":target.table,
                             **features(target,oracle),
                             "hits":{p:target.table in fs[p] for p in POLICIES}})
    result={}
    for family in FAMILIES:
        cells=[r for r in rows if r["family"]==family]
        strata={}
        for field in ("source_cost","support","ones","min_cost_le7"):
            groups={}
            for r in cells:
                key=str(r[field]) if r[field] is not None else ">7"
                groups.setdefault(key,[]).append(r)
            strata[field]={k:summarize(v) for k,v in groups.items()}
        result[family]={"overall":summarize(cells),"strata":strata,
                        "paired_seed_bootstrap_95pct":{p:cluster_interval(cells,p) for p in POLICIES[1:]},
                        "distinct_boolean_targets":len({r["table"] for r in cells})}
    return {"parameters":{"seeds":list(seeds),"n_target":n_target,"budget":budget,
                          "attempt_cap":attempt_cap,"oracle_max_cost":7},
            "summary":result,"rows":rows,
            "limitations":["Fresh seed IDs, not guaranteed disjoint Boolean functions",
            "Source AST cost is not minimum semantic cost",
            "Oracle exhaustive only through cost 7; >7 is censored",
            "Bitvector grammar scored as Boolean truth tables, not 8-bit execution",
            "Seed bootstrap exploratory; no multiplicity correction for strata",
            "Oracle diagnostic computation excluded from search budgets"]}

if __name__=="__main__":
    result=run()
    Path("results_e21_target_audit.json").write_text(json.dumps(result,indent=2))
    for family,s in result["summary"].items():
        print(family,"overall",s["overall"],"distinct",s["distinct_boolean_targets"])
        print("paired seed bootstrap",s["paired_seed_bootstrap_95pct"])
        for field,groups in s["strata"].items():
            for key,cell in groups.items():
                print(family,field,key,cell)
    print("Full results: results_e21_target_audit.json")
