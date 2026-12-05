"""Generate figures from recorded experiments and selected Amazon data."""
import json, sys, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from routing import cost, multistart
ROOT=Path(__file__).resolve().parents[1]
R=json.loads((ROOT/'results/experiments.json').read_text())
A=json.loads((ROOT/'data/amazon_selected.json').read_text())
F=ROOT/'figures'; F.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
colors={'nearest_neighbor':'#8ba2b5','two_opt':'#4a8eaa','relocate':'#4a8eaa','multi_start_10':'#0c5b70','gurobi_mtz':'#d18345'}
# Benchmark gaps
fig,ax=plt.subplots(figsize=(8,4)); names=['eil51','berlin52','st70','eil76','kroA100']; methods=['nearest_neighbor','two_opt','multi_start_10']; x=np.arange(len(names)); width=.25
for i,m in enumerate(methods):
    vals=[next(r['gap_known_pct'] for r in R if r['group']=='tsplib' and r['instance']==n and r['method']==m) for n in names]
    ax.bar(x+(i-1)*width,vals,width,label={'nearest_neighbor':'Nearest neighbor','two_opt':'2-opt','multi_start_10':'Multi-start (10)'}[m],color=colors[m])
ax.set(xticks=x,xticklabels=names,ylabel='Gap to known optimum (%)',title='TSPLIB: heuristic solution quality');ax.legend(frameon=False,ncol=3);fig.tight_layout();fig.savefig(F/'benchmark_gap.png');plt.close(fig)
# Historical comparisons
fig,ax=plt.subplots(figsize=(8,4)); complete=[r for r in R if r['group']=='amazon_complete']; ids=[r['instance'] for r in complete if r['method']=='historical']; x=np.arange(len(ids)); width=.25
for i,m in enumerate(['nearest_neighbor','relocate','multi_start_10']):
    vals=[next(r['improvement_historical_pct'] for r in complete if r['instance']==k and r['method']==m) for k in ids]
    ax.bar(x+(i-1)*width,vals,width,label={'nearest_neighbor':'Nearest neighbor','relocate':'Relocate','multi_start_10':'Multi-start (10)'}[m],color=colors[m])
ax.axhline(0,color='black',linewidth=.7);ax.set(xticks=x,xticklabels=[f"{len(A[k]['stop_ids'])}-{i+1}" for i,k in enumerate(ids)],ylabel='Improvement over historical (%)',xlabel='Route: stop count and sample index',title='Complete Amazon routes: modeled travel-time change');ax.tick_params(axis='x',rotation=45);ax.legend(frameon=False,ncol=3);fig.tight_layout();fig.savefig(F/'historical_comparison.png');plt.close(fig)
# Scalability
fig,ax=plt.subplots(figsize=(8,4)); subset=[r for r in R if r['group'] in ('amazon_subsets','amazon_complete') and r['n'] in (10,20,30,40,50,75,100)]
for m in ['nearest_neighbor','relocate','multi_start_10','gurobi_mtz']:
    ns=sorted(set(r['n'] for r in subset if r['method']==m)); vals=[np.median([r['seconds'] for r in subset if r['method']==m and r['n']==n]) for n in ns]
    ax.plot(ns,vals,marker='o',label={'nearest_neighbor':'Nearest neighbor','relocate':'Relocate','multi_start_10':'Multi-start (10)','gurobi_mtz':'Gurobi MTZ (10 s limit)'}[m],color=colors[m])
ax.set_yscale('log');ax.set(xlabel='Number of stops, including depot',ylabel='Median wall time (seconds, log scale)',title='Runtime across sampled Amazon instances');ax.legend(frameon=False,ncol=2);fig.tight_layout();fig.savefig(F/'runtime_scaling.png');plt.close(fig)
# Route drawing, using straight-line connections as schematic only
key=ids[0]; v=A[key]; xy=np.array(v['coordinates']); fig,axs=plt.subplots(1,2,figsize=(9,4))
for ax,m,title in zip(axs,['historical','multi_start_10'],['Historical sequence','Multi-start sequence']):
    r=next(z for z in complete if z['instance']==key and z['method']==m); t=r['tour']+[0]
    ax.plot(xy[t,1],xy[t,0],'-',linewidth=.8,color=colors.get(m,'#8ba2b5'));ax.scatter(xy[1:,1],xy[1:,0],s=10,color='#203a43')
    lo=xy[1:].min(axis=0); hi=xy[1:].max(axis=0); pad=(hi-lo)*.12
    ax.set_xlim(lo[1]-pad[1],hi[1]+pad[1]); ax.set_ylim(lo[0]-pad[0],hi[0]+pad[0])
    ax.set_title(f"{title}\n{r['cost']/60:.1f} min modeled travel");ax.set_xlabel('Longitude');ax.set_ylabel('Latitude')
    inset=ax.inset_axes([.63,.04,.34,.32]);inset.plot(xy[t,1],xy[t,0],'-',lw=.4,color='#8ba2b5');inset.scatter(xy[1:,1],xy[1:,0],s=2,color='#203a43');inset.scatter(xy[0,1],xy[0,0],s=30,marker='*',color='#d18345');inset.set_xticks([]);inset.set_yticks([]);inset.set_title('Full route; star = depot',fontsize=7)
fig.suptitle('One 50-stop route: straight lines show visit order');fig.tight_layout();fig.savefig(F/'route_comparison.png');plt.close(fig)
# Nested restart budgets on three 50-stop routes, reusing identical seeded starts
fig,ax=plt.subplots(figsize=(7,4)); budgets=[1,2,5,10]; selected=[k for k in ids if len(A[k]['stop_ids'])==50]; out=[]
for k in selected:
    c=np.array(A[k]['matrix']); base=cost(c,list(range(len(c))))
    for b in budgets:
        t=time.perf_counter(); tour=multistart(c,b,240); elapsed=time.perf_counter()-t;out.append({'instance':k,'starts':b,'cost':cost(c,tour),'seconds':elapsed,'improvement_pct':100*(1-cost(c,tour)/base)})
for k in selected:
    vals=[x['improvement_pct'] for x in out if x['instance']==k];ax.plot(budgets,vals,marker='o',label='Route '+str(selected.index(k)+1))
ax.set(xlabel='Number of starting routes',ylabel='Improvement over historical (%)',title='Multi-start: solution quality by search budget',xticks=budgets);ax.legend(frameon=False);fig.tight_layout();fig.savefig(F/'restart_effect.png');plt.close(fig)
(ROOT/'results/restarts.json').write_text(json.dumps(out,indent=2))
