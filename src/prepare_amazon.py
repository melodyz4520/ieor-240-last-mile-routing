"""Select reproducible complete Amazon evaluation routes from downloaded JSON files."""
import json, mmap, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'raw'
routes=json.loads((source/'eval_route_data.json').read_text())
sequences=json.loads((source/'eval_actual_sequences.json').read_text())
rng=random.Random(240)
selected=[]
for size in (50,75,100):
    eligible=sorted(k for k,v in routes.items() if len(v['stops'])==size and k in sequences)
    selected.extend(rng.sample(eligible,3))
for size in (19,28,33):
    eligible=sorted(k for k,v in routes.items() if len(v['stops'])==size and k in sequences)
    selected.extend(eligible[:1])
# The large source file is a JSON object keyed by route ID. mmap avoids loading it all into memory.
with (source/'eval_travel_times.json').open('rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    out={}
    for key in selected:
        pos=mm.find(('"'+key+'"').encode())
        if pos<0: raise ValueError('Missing matrix: '+key)
        pos=mm.find(b'{',pos)
        depth=0
        for end in range(pos,len(mm)):
            if mm[end]==123: depth+=1
            elif mm[end]==125:
                depth-=1
                if depth==0: break
        matrix=json.loads(mm[pos:end+1])
        stops=routes[key]['stops']
        seq=sequences[key]['actual']
        if set(stops)!=set(seq) or set(stops)!=set(matrix): raise ValueError('Inconsistent stop sets: '+key)
        depot=[s for s,v in stops.items() if v['type']=='Station']
        if len(depot)!=1: raise ValueError('Expected exactly one station: '+key)
        order=sorted(stops,key=seq.get)
        if order[0]!=depot[0]: raise ValueError('Station is not first: '+key)
        if any(set(matrix[s])!=set(stops) for s in stops): raise ValueError('Incomplete matrix: '+key)
        out[key]={'stop_ids':order,'coordinates':[[stops[s]['lat'],stops[s]['lng']] for s in order],
                  'matrix':[[matrix[i][j] for j in order] for i in order],
                  'station_code':routes[key]['station_code'],'date':routes[key]['date_YYYY_MM_DD']}
(ROOT/'data/amazon_selected.json').write_text(json.dumps(out,separators=(',',':')))
print('Selected',len(out),'complete routes:',[(len(v['stop_ids']),k) for k,v in out.items()])
