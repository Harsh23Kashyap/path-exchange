"""Independent simple-path/subset verification; does not import the scorer."""
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from collections import Counter
import argparse,hashlib,json,time
ROOT=Path(__file__).resolve().parents[1];UNREACHABLE=10**9
@lru_cache(None)
def reference(n,edge_data):
 adj=[[] for _ in range(n)]
 for i,(u,v,w) in enumerate(edge_data):adj[u].append((v,w,1<<i));adj[v].append((u,w,1<<i))
 paths={}
 for source in range(n):
  for target in range(source+1,n):
   found=[]
   def walk(u,visited,mask,total):
    if u==target:found.append((total,mask));return
    for v,w,bit in adj[u]:
     if v not in visited:walk(v,visited|{v},mask|bit,total+w)
   walk(source,{source},0,0);paths[source,target]=found
 matrices=[];weights=[]
 for mask in range(2**len(edge_data)):
  d=[[0 if u==v else UNREACHABLE for v in range(n)] for u in range(n)]
  for (u,v),options in paths.items():d[u][v]=d[v][u]=min([length for length,used in options if used&mask==used]+[UNREACHABLE])
  matrices.append(d);weights.append(sum(w for i,(_,_,w) in enumerate(edge_data) if i in {j for j in range(len(edge_data)) if mask&(2**j)}))
 return matrices,weights

def verify(cases,rows,summary):
 assert len(cases)==len(rows)==1536
 identities=[];fields=0;states=0;moves=0;subsets=0;expected_totals={m:dict(weight=0,optimal_hits=0,max_ratio=Fraction(1),accepted_moves=0) for m in ['greedy','deletion','one-edge','two-edge-path','oracle']};paired={m:Counter() for m in ['greedy','deletion','one-edge']};strata={key:{} for key in ['topology','stretch','order']}
 for c,r in zip(cases,rows):
  assert c['id']==r['id']==len(identities)+1
  assert c['seed'] in range(32) and c['stretch'] in [[5,4],[3,2],[2,1]] and c['order'] in ['ascending','descending']
  identities.append((c['topology'],c['seed'],tuple(c['stretch']),c['order']))
  edges=c['edges'];data=tuple((e['u'],e['v'],e['weight']) for e in edges);d,w=reference(c['n'],data);subsets+=len(d);full=len(d)-1;t=Fraction(*c['stretch'])
  valid={m for m,x in enumerate(d) if all(Fraction(x[u][v],d[full][u][v])<=t for u in range(c['n']) for v in range(u+1,c['n']))};assert r['feasible_masks']==sorted(valid);best=min(valid,key=lambda m:(w[m],m));mask=0
  order=sorted(range(len(edges)),key=lambda j:(edges[j]['weight'],j if c['order']=='ascending' else -j))
  assert len(r['greedy_decisions'])==len(order)
  for j,receipt in zip(order,r['greedy_decisions']):
   e=edges[j];dist=d[mask][e['u']][e['v']];needed=Fraction(dist,d[full][e['u']][e['v']])>t;after=mask|1<<j if needed else mask
   assert receipt==dict(edge=j,before=mask,after=after,added=needed,endpoint_distance=dist);mask=after;fields+=5
  start=mask;assert start in valid
  def permitted(old,new,method):
   additions=[j for j in range(len(edges)) if new&(1<<j) and not old&(1<<j)]
   if method=='deletion':return len(additions)==0
   if len(additions)<2:return True
   if method=='one-edge' or len(additions)>2:return False
   a,b=[edges[j] for j in additions];return len({a['u'],a['v'],b['u'],b['v']})==3
  for method,policy in r['policies'].items():
   assert method in expected_totals
   history=policy['states'];assert history and len(history)==len(policy['moves'])+1
   current=best if method=='oracle' else start
   for k,state in enumerate(history):
    assert state['mask']==current and state['weight']==w[current] and state['distances']==d[current] and current in valid
    stretch=max(Fraction(d[current][u][v],d[full][u][v]) for u in range(c['n']) for v in range(u+1,c['n']));assert state['max_stretch']==[stretch.numerator,stretch.denominator];states+=1;fields+=c['n']**2+4
    if k==len(history)-1:break
    assert method in ['deletion','one-edge','two-edge-path'];nxt=min((m for m in valid if permitted(current,m,method)),key=lambda m:(w[m],m));assert w[nxt]<w[current]
    added=[j for j in range(len(edges)) if nxt&(1<<j) and not current&(1<<j)];removed=[j for j in range(len(edges)) if current&(1<<j) and not nxt&(1<<j)]
    assert policy['moves'][k]==dict(before=current,after=nxt,added=added,removed=removed,added_weight=sum(edges[j]['weight'] for j in added),removed_weight=sum(edges[j]['weight'] for j in removed),saving=w[current]-w[nxt]);current=nxt;moves+=1;fields+=7
   assert policy['final_mask']==current and policy['final_weight']==w[current]
   if method in ['deletion','one-edge','two-edge-path']:
    stop=min((m for m in valid if permitted(current,m,method)),key=lambda m:(w[m],m));assert policy['stopping_best_mask']==stop and policy['stopping_best_weight']==w[stop]>=w[current]
   total=expected_totals[method];total['weight']+=w[current];ratio=Fraction(w[current],w[best]);total['optimal_hits']+=ratio==1;total['max_ratio']=max(total['max_ratio'],ratio);total['accepted_moves']+=len(policy['moves'])
  for method in paired:
   delta=r['policies']['two-edge-path']['final_weight']-r['policies'][method]['final_weight'];paired[method]['lower' if delta<0 else 'higher' if delta>0 else 'tie']+=1
  delta=r['policies']['two-edge-path']['final_weight']-r['policies']['one-edge']['final_weight'];label='lower' if delta<0 else 'higher' if delta>0 else 'tie'
  for key in strata:
   bucket=strata[key].setdefault(json.dumps(c[key]),dict(cases=0,vs_one_edge=dict(lower=0,tie=0,higher=0)));bucket['cases']+=1;bucket['vs_one_edge'][label]+=1
 assert len(set(identities))==1536 and len({x[0] for x in identities})==8
 assert summary['cases']==1536 and summary['strata']==strata
 assert summary['paired']=={m:{k:paired[m][k] for k in ['lower','tie','higher']} for m in paired}
 for m,v in expected_totals.items():
  ratio=v['max_ratio'];v['max_ratio']=[ratio.numerator,ratio.denominator];assert summary['totals'][m]==v
 return dict(passed=True,cases=len(cases),independent_method='Enumerate all simple paths and use path-edge containment for every subset distance; independently enumerate feasible neighborhoods and all stopping decisions',subset_tables_checked=subsets,states_checked=states,moves_checked=moves,scalar_and_distance_fields_checked=fields,all_strata_and_totals_checked=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--results',type=Path,default=ROOT/'results');ap.add_argument('--report',type=Path,default=ROOT/'analysis/independent-validation.json');a=ap.parse_args();seal=json.loads((ROOT/'inputs/seal.json').read_text());b=(ROOT/'inputs/cohort.json').read_bytes();assert hashlib.sha256(b).hexdigest()==seal['cohort_sha256'];assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256'];raw=(a.results/'study.json').read_bytes();summary=json.loads((a.results/'summary.json').read_text());assert hashlib.sha256(raw).hexdigest()==summary['study_sha256'];start=time.perf_counter();report=verify(json.loads(b),json.loads(raw),summary);report['seconds']=time.perf_counter()-start;a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
