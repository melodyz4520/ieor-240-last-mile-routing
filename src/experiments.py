"""Reproducible experiment driver. Run from any directory: python src/experiments.py."""
import csv, json, platform, random, sys, time
from pathlib import Path
import numpy as np
from routing import cost, nearest_neighbor, relocate, two_opt, multistart, gurobi_mtz
ROOT=Path(__file__).resolve().parents[1]
OPT={'eil51':426,'berlin52':7542,'st70':675,'eil76':538,'kroA100':21282}

def coords_tsp(path):
    lines=path.read_text().splitlines(); start=lines.index('NODE_COORD_SECTION')+1
    pts=np.array([[float(x) for x in line.split()[1:3]] for line in lines[start:] if len(line.split())==3])
    delta=pts[:,None,:]-pts[None,:,:]
    return np.floor(np.sqrt((delta*delta).sum(axis=2))+.5)

def run(c, instance, group, optimum=None, historical=None, exact_limit=10):
    rows=[]
    def record(method, tour, elapsed, **kw):
        assert tour is None or (tour[0]==0 and sorted(tour)==list(range(len(c))))
        value=cost(c,tour) if tour is not None else None
        rows.append(dict(group=group,instance=instance,n=len(c),method=method,cost=value,seconds=elapsed,
            known_optimum=optimum, gap_known_pct=(100*(value/optimum-1) if optimum and value is not None else None),
            improvement_historical_pct=(100*(1-value/historical) if historical and value is not None else None),
            tour=tour, **kw))
    if historical is not None: record('historical',list(range(len(c))),0)
    symmetric = group == 'tsplib'
    improve = two_opt if symmetric else relocate
    local_name = 'two_opt' if symmetric else 'relocate'
    for name,fn in [('nearest_neighbor',lambda:nearest_neighbor(c)),(local_name,lambda:improve(c,nearest_neighbor(c))),
                    ('multi_start_10',lambda:multistart(c,10,240,symmetric=symmetric))]:
        t=time.perf_counter(); tour=fn(); record(name,tour,time.perf_counter()-t)
    t=time.perf_counter(); result=gurobi_mtz(c,exact_limit)
    record('gurobi_mtz',result['tour'],time.perf_counter()-t,status=result['status'],bound=result['bound'],mip_gap=result['gap'],solver_seconds=result['runtime'])
    print(group,instance,len(c),[(r['method'],r['cost'],round(r['seconds'],2)) for r in rows],flush=True)
    return rows


if __name__ == "__main__":
    rows=[]
    for name,opt in OPT.items():
        rows += run(coords_tsp(ROOT/'data'/f'{name}.tsp'),name,'tsplib',optimum=opt,exact_limit=10)
    instances=json.loads((ROOT/'data/amazon_selected.json').read_text())
    for key,v in instances.items():
        c=np.array(v['matrix'],dtype=float)
        rows += run(c,key,'amazon_complete',historical=cost(c,list(range(len(c)))),exact_limit=10)
    # Scaling subsets are independent of historical route comparison, with fixed sampling seed.
    rng=random.Random(240)
    parents=[k for k,v in instances.items() if len(v['stop_ids'])==100]
    for n in (10,20,30,40):
        for key in parents:
            full=np.array(instances[key]['matrix'],dtype=float)
            idx=[0]+sorted(rng.sample(range(1,len(full)),n-1))
            rows += run(full[np.ix_(idx,idx)],key+f'_subset_{n}','amazon_subsets',exact_limit=10)
    (ROOT/'results/experiments.json').write_text(json.dumps(rows,indent=2))
    keys=['group','instance','n','method','cost','seconds','known_optimum','gap_known_pct','improvement_historical_pct','status','bound','mip_gap','solver_seconds']
    with (ROOT/'results/experiments.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    (ROOT/'results/environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'seed':240,'gurobi_time_limit_seconds':10,'gurobi_threads':1},indent=2))
