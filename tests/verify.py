"""Run with: python tests/verify.py. Uses exhaustive search on small instances."""
import itertools, json, random, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from routing import cost,nearest_neighbor,relocate,two_opt,multistart,gurobi_mtz
from experiments import coords_tsp
for seed in range(5):
    rng=np.random.default_rng(seed);c=rng.integers(1,100,size=(7,7));np.fill_diagonal(c,0)
    initial=nearest_neighbor(c);local=relocate(c,initial);multi=multistart(c,5)
    assert all(t[0]==0 and sorted(t)==list(range(7)) for t in (initial,local,multi))
    assert cost(c,multi)<=cost(c,local)<=cost(c,initial)
    # Check every single-node move at the returned local optimum.
    for i in range(1,7):
        node=local[i]; rest=local[:i]+local[i+1:]
        for j in range(len(rest)):
            cand=rest[:j+1]+[node]+rest[j+1:]
            assert cost(c,cand)>=cost(c,local)-1e-8
    result=gurobi_mtz(c,30); optimum=min(cost(c,[0,*p]) for p in itertools.permutations(range(1,7)))
    assert result['status']==2 and abs(cost(c,result['tour'])-optimum)<1e-7
    sym=c+c.T; nn=nearest_neighbor(sym); assert cost(sym,two_opt(sym,nn))<=cost(sym,nn)
    try: two_opt(c,initial); raise AssertionError('Asymmetric input must be rejected')
    except ValueError: pass
r=json.loads((ROOT/'results/experiments.json').read_text());a=json.loads((ROOT/'data/amazon_selected.json').read_text())
rng=random.Random(240); parents=[k for k,v in a.items() if len(v['stop_ids'])==100]; subsets={}
for n in (10,20,30,40):
    for key in parents:
        full=np.array(a[key]['matrix']); idx=[0]+sorted(rng.sample(range(1,len(full)),n-1))
        subsets[key+f'_subset_{n}']=full[np.ix_(idx,idx)]
for x in r:
    if x['tour'] is None: continue
    if x['group']=='tsplib': c=coords_tsp(ROOT/'data'/f"{x['instance']}.tsp")
    elif x['group']=='amazon_complete': c=np.array(a[x['instance']]['matrix'])
    else: c=subsets[x['instance']]
    assert sorted(x['tour'])==list(range(x['n'])) and x['tour'][0]==0
    assert abs(cost(c,x['tour'])-x['cost'])<1e-6
    if x.get('bound') is not None: assert x['bound']<=x['cost']+1e-6
print('PASS: exhaustive directed optima, local-search neighborhoods, symmetric checks, and saved tours')
