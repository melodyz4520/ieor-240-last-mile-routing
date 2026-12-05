"""Refresh symmetric heuristic rows after adding 2-opt; preserve existing MILP records."""
import csv,json,time
from experiments import ROOT,OPT,coords_tsp
from routing import cost,nearest_neighbor,two_opt,multistart
path=ROOT/'results/experiments.json'; rows=json.loads(path.read_text())
rows=[r for r in rows if r['group']!='tsplib' or r['method']=='gurobi_mtz']
for name,opt in OPT.items():
    c=coords_tsp(ROOT/'data'/f'{name}.tsp')
    for method,fn in [('nearest_neighbor',lambda:nearest_neighbor(c)),('two_opt',lambda:two_opt(c,nearest_neighbor(c))),('multi_start_10',lambda:multistart(c,10,240,symmetric=True))]:
        t=time.perf_counter(); tour=fn(); elapsed=time.perf_counter()-t; value=cost(c,tour)
        rows.append(dict(group='tsplib',instance=name,n=len(c),method=method,cost=value,seconds=elapsed,known_optimum=opt,gap_known_pct=100*(value/opt-1),improvement_historical_pct=None,tour=tour))
path.write_text(json.dumps(rows,indent=2))
keys=['group','instance','n','method','cost','seconds','known_optimum','gap_known_pct','improvement_historical_pct','status','bound','mip_gap','solver_seconds']
with (ROOT/'results/experiments.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(rows)
