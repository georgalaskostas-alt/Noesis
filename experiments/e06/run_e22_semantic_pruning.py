"""E22: lazy semantic precheck; explicit proxy accounting."""
import json
from pathlib import Path
from statistics import mean,median
from time import perf_counter
from noesis_synth import const,var,unary,binary,enumerate_programs
from run_e09_productivity_calibration import make_seed
from run_e21_target_audit import features,cluster_interval

POLICIES=("plain","precheck_same_charge","precheck_discount")
FAMILIES=("shifted","bitvector_grammar")

def frontier(policy,budget=8000,attempt_cap=2000,max_cost=9):
    if policy not in POLICIES or min(budget,attempt_cap,max_cost)<1:
        raise ValueError("invalid configuration")
    seen={}; layers={}; work=attempts=duplicates=constructed=ast_work=0
    completed=0
    def offer(key,cost,build):
        nonlocal work,attempts,duplicates,constructed,ast_work
        duplicate=key in seen
        charge=1 if duplicate and policy=="precheck_discount" else cost
        if attempts>=attempt_cap or work+charge>budget:
            return False
        work+=charge; attempts+=1
        if policy=="plain" or not duplicate:
            p=build()
            constructed+=1; ast_work+=p.cost
            if p.table!=key:
                raise AssertionError("semantic mismatch")
        if duplicate:
            duplicates+=1
        else:
            seen[key]=p
            layers.setdefault(cost,[]).append(p)
        return True
    def report():
        return set(seen),dict(work=work,attempts=attempts,duplicates=duplicates,
            constructed=constructed,ast_work=ast_work,unique=len(seen),
            completed_cost=completed,semantic_checks=attempts)
    for p in [const(0),const(1)]+[var(i) for i in range(4)]:
        if not offer(p.table,1,lambda:p):
            return report()
    completed=1
    for cost in range(2,max_cost+1):
        for a in layers.get(cost-1,()):
            if not offer(a.table^65535,cost,lambda:unary("not",a)):
                return report()
        for ca in range(1,cost-1):
            cb=cost-1-ca
            for a in layers.get(ca,()):
                for b in layers.get(cb,()):
                    if a.table>b.table:
                        continue
                    for op,key in (("and",a.table&b.table),("or",a.table|b.table),
                                   ("xor",a.table^b.table)):
                        if not offer(key,cost,lambda:binary(op,a,b)):
                            return report()
        completed=cost
    return report()

def run(seeds=tuple(range(23000,23012)),n_target=30,budget=8000,attempt_cap=2000):
    if not seeds or len(set(seeds))!=len(seeds) or n_target<1:
        raise ValueError("invalid configuration")
    fs={}; telemetry={}
    oracle=enumerate_programs(7)
    for policy in POLICIES:
        times=[]
        for _ in range(21):
            start=perf_counter()
            f,t=frontier(policy,budget,attempt_cap)
            times.append(perf_counter()-start)
        fs[policy]=f
        telemetry[policy]={**t,"median_seconds":median(times),
            "complete_layers_verified":{str(c):set(k for k,p in oracle.items() if p.cost<=c)<=f
                for c in range(1,min(7,t["completed_cost"])+1)}}
    if fs["plain"]!=fs["precheck_same_charge"]:
        raise AssertionError("same-charge semantic mismatch")
    rows=[]
    for seed in seeds:
        _,_,_,targets,_=make_seed(seed,80,40,n_target,5,16,attempt_cap,5)
        for family in FAMILIES:
            for p in targets[family]:
                rows.append(dict(seed=seed,family=family,**features(p,oracle),
                    hits={name:p.table in fs[name] for name in POLICIES}))
    summary={}
    for family in FAMILIES:
        cells=[r for r in rows if r["family"]==family]
        hard=[r for r in cells if r["support"]==4]
        summary[family]={p:dict(recall=mean(r["hits"][p] for r in cells),
            new=sum(r["hits"][p] and not r["hits"]["plain"] for r in cells),
            lost=sum(r["hits"]["plain"] and not r["hits"][p] for r in cells),
            support4_n=len(hard),support4_recall=mean(r["hits"][p] for r in hard) if hard else None,
            delta_ci=cluster_interval(cells,p)) for p in POLICIES}
    return dict(seeds=list(seeds),summary=summary,telemetry=telemetry,rows=rows,
        limitations=["Discounted work is a new proxy, not equal original AST work",
        "All considered offers charged; loop overhead measured only by wall time",
        "Plain control also computes semantic prechecks; not legacy timing",
        "Boolean membership only; synthetic tasks; exploratory intervals"])

if __name__=="__main__":
    r=run()
    Path("results_e22_semantic_pruning.json").write_text(json.dumps(r,indent=2))
    for p,t in r["telemetry"].items(): print("cost",p,t)
    for f,s in r["summary"].items():
        for p,t in s.items(): print(f,p,t)
    print("Full results: results_e22_semantic_pruning.json")
