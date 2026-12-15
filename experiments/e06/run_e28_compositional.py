"""E28: constructive synthesis from fully specified Boolean targets."""
import json
from pathlib import Path
from random import Random
from time import perf_counter
from functools import lru_cache
from noesis_synth import const,var,unary,binary,enumerate_programs
from run_e26_completeness_audit import exact_layers,support
from run_e27_complexity_frontier import anf

def evaluate(p,x):
    if p.op in ("0","1"): return int(p.op)
    if p.op in ("x0","x1","x2","x3"): return (x>>int(p.op[1:]))&1
    a=evaluate(p.args[0],x)
    if p.op=="not": return 1-a
    b=evaluate(p.args[1],x)
    return {"and":a&b,"or":a|b,"xor":a^b}[p.op]

def size(p):
    return 1+sum(size(a) for a in p.args)

def validate(p,t):
    return p.cost==size(p) and p.table==t and sum(evaluate(p,x)<<x for x in range(16))==t

def combine(op,a,b):
    if op=="xor" and a.table==0: return b
    if op=="xor" and b.table==0: return a
    if op=="and" and a.table==65535: return b
    if op=="and" and b.table==65535: return a
    if op=="and" and (a.table==0 or b.table==0): return const(0)
    if op=="or" and a.table==0: return b
    if op=="or" and b.table==0: return a
    return binary(op,a,b)

@lru_cache(None)
def factor(terms):
    if not terms: return const(0)
    if terms==(0,): return const(1)
    choices=[]
    for i in range(4):
        bit=1<<i
        if not any(t&bit for t in terms): continue
        a=factor(tuple(t for t in terms if not t&bit))
        b=factor(tuple(t^bit for t in terms if t&bit))
        choices.append(combine("xor",a,combine("and",var(i),b)))
    return min(choices,key=lambda p:p.cost)

def cofactor(t,i,v):
    return sum(((t>>((x&~(1<<i))|(v<<i)))&1)<<x for x in range(16))

@lru_cache(None)
def shannon(t):
    if t in (0,65535): return const(int(t!=0))
    choices=[]
    for i in range(4):
        lo,hi=cofactor(t,i,0),cofactor(t,i,1)
        if lo==hi: continue
        a,b=shannon(lo),shannon(hi)
        x=var(i)
        choices.append(combine("or",combine("and",unary("not",x),a),combine("and",x,b)))
    return min(choices,key=lambda p:p.cost)

def reuse(t,library):
    best=None
    for a in library.values():
        b=library.get(t^a.table)
        if b is not None:
            p=binary("xor",a,b)
            if best is None or p.cost<best.cost: best=p
    return best

def run(seed=28000,n_per_degree=120):
    if n_per_degree<1: raise ValueError("invalid sample size")
    covered=set().union(*exact_layers(11).values())
    strata={2:[],3:[],4:[]}
    for t in range(65536):
        if t not in covered and support(t)==4:
            strata[max(i.bit_count() for i in anf(t))].append(t)
    rng=Random(seed)
    targets=[(d,t) for d,ts in strata.items() for t in rng.sample(ts,min(n_per_degree,len(ts)))]
    start=perf_counter()
    library=enumerate_programs(7)
    setup=perf_counter()-start
    factor.cache_clear(); shannon.cache_clear()
    rows=[]
    for d,t in targets:
        row=dict(degree=d,table=t)
        for name,fn in (("factor",lambda:factor(tuple(anf(t)))),("shannon",lambda:shannon(t)),("reuse",lambda:reuse(t,library))):
            start=perf_counter(); p=fn(); elapsed=perf_counter()-start
            if p is not None and (not validate(p,t) or p.cost<=11):
                raise AssertionError("invalid witness or E26 contradiction")
            row[name]=dict(cost=p.cost if p else None,seconds=elapsed)
        rows.append(row)
    summary={}
    for name in ("factor","shannon","reuse"):
        costs=[r[name]["cost"] for r in rows if r[name]["cost"] is not None]
        summary[name]=dict(hits=len(costs),total=len(rows),mean_cost=sum(costs)/len(costs) if costs else None,
            within15=sum(c<=15 for c in costs),within21=sum(c<=21 for c in costs),
            seconds=sum(r[name]["seconds"] for r in rows))
    return dict(seed=seed,library_size=len(library),library_setup_seconds=setup,summary=summary,rows=rows,
        limitations=["Full target truth table supplied; not inductive synthesis",
        "Stratified sample, not population-weighted recall",
        "Reuse restricted to XOR of two cost<=7 library expressions",
        "Warm caches and unequal search work; timing descriptive",
        "Witness costs are upper bounds, not proven minima"])

if __name__=="__main__":
    path=Path("results_e28_compositional.json")
    if path.exists(): raise FileExistsError(path)
    r=run()
    with path.open("x") as f: json.dump(r,f,indent=2)
    print("library",r["library_size"],"setup_seconds",r["library_setup_seconds"])
    for k,v in r["summary"].items(): print(k,v)
    print("Full results:",path)
