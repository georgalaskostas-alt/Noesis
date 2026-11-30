"""E19: bounded stochastic semantic diversification, no target access."""
import json
from pathlib import Path
from random import Random
from statistics import mean
from noesis_synth import const, var, unary, binary
from run_e17_cost_aware import search
from run_e09_productivity_calibration import make_seed

POLICIES = ("plain", "random_parent", "diverse_parent")
FAMILIES = ("shifted", "bitvector_grammar")

def generate_frontier(policy, seed, budget=8000, attempt_cap=2000):
    if policy not in POLICIES[1:] or budget < 1 or attempt_cap < 1:
        raise ValueError("invalid configuration")
    rng = Random(seed)
    seen = {}
    work = attempts = distance_evaluations = 0
    def charge(p):
        nonlocal work, attempts
        if p.cost > budget-work or attempts >= attempt_cap:
            return False
        work += p.cost
        attempts += 1
        seen.setdefault(p.table, p)
        return True
    for p in [const(0), const(1)] + [var(i) for i in range(4)]:
        if not charge(p):
            break
    while seen and work < budget and attempts < attempt_cap:
        # Only affordable parents; all candidates have positive cost.
        remaining = budget-work
        parents = [p for p in seen.values() if p.cost+1 <= remaining]
        if not parents:
            break
        a = rng.choice(parents)
        partners = [p for p in parents if a.cost+p.cost+1 <= remaining]
        if not partners or rng.random() < 0.2:
            p = unary("not", a)
        else:
            if policy == "diverse_parent":
                sample = rng.sample(partners, min(8, len(partners)))
                distance_evaluations += len(sample)
                b = max(sample, key=lambda x: (a.table ^ x.table).bit_count())
            else:
                b = rng.choice(partners)
            p = binary(rng.choice(("and", "or", "xor")), a, b)
        if not charge(p):
            break
    return set(seen), {"work":work, "attempts":attempts,
        "unique":len(seen), "duplicates":attempts-len(seen),
        "distance_evaluations":distance_evaluations}

def run(seeds=tuple(range(20000,20006)), budget=8000, attempt_cap=2000,
        n_train=80,n_validation=40,n_target=30):
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("distinct seeds required")
    rows=[]; telemetry=[]
    for seed in seeds:
        learned, random_macros, _, targets, _ = make_seed(
            seed,n_train,n_validation,n_target,5,16,attempt_cap,5)
        plain,t=search(learned,random_macros,"plain",budget,attempt_cap,7)
        frontiers={"plain":plain}
        reports={"plain":{"work":t["work"],"attempts":t["attempts"],
            "unique":len(plain),"duplicates":t["attempts"]-len(plain),
            "distance_evaluations":0}}
        for policy in POLICIES[1:]:
            frontiers[policy],reports[policy]=generate_frontier(
                policy,seed+900000,budget,attempt_cap)
        for policy in POLICIES:
            f=frontiers[policy]
            telemetry.append({"seed":seed,"policy":policy,**reports[policy],
                "equal_plain":f==plain,"new_signatures":len(f-plain),
                "lost_signatures":len(plain-f)})
        for family in FAMILIES:
            for target in targets[family]:
                rows.append({"seed":seed,"family":family,
                    "hits":{p:target.table in frontiers[p] for p in POLICIES}})
    summary={}
    for family in FAMILIES:
        cells=[r["hits"] for r in rows if r["family"]==family]
        summary[family]={p:{"recall":mean(c[p] for c in cells),
            "new":sum(c[p] and not c["plain"] for c in cells),
            "lost":sum(c["plain"] and not c[p] for c in cells)}
            for p in POLICIES}
    return {"seeds":list(seeds),"summary":summary,"telemetry":telemetry,
        "rows":rows,"limitations":["Exploratory synthetic evaluation",
        "AST work excludes parent filtering and distance scoring CPU",
        "Random parent control differs in RNG consumption",
        "No macros or independent replication; no autonomous acceptance"]}

if __name__=="__main__":
    result=run()
    Path("results_e19_semantic_diversification.json").write_text(json.dumps(result,indent=2))
    for family,policies in result["summary"].items():
        for policy,cell in policies.items():
            print(family,policy,cell)
    for policy in POLICIES:
        cells=[r for r in result["telemetry"] if r["policy"]==policy]
        print("cost",policy,{k:round(mean(r[k] for r in cells),2)
            for k in ("work","attempts","unique","duplicates","distance_evaluations",
                      "new_signatures","lost_signatures","equal_plain")})
    print("Full results: results_e19_semantic_diversification.json")
