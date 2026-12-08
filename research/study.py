"""Exact finite-domain spanner exchange audit with integer distances."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import argparse,hashlib,json,platform,sys,time
ROOT=Path(__file__).resolve().parents[1];INF=10**9
METHODS=['greedy','deletion','one-edge','two-edge-path','oracle']
def validate(c):
 assert type(c['n']) is int and 2<=c['n']<=6
 assert c['order'] in ['ascending','descending']
 assert len(c['stretch'])==2 and all(type(x) is int and x>0 for x in c['stretch']) and c['stretch'][0]>=c['stretch'][1]
 assert 1<=len(c['edges'])<=8
 pairs=[]
 for i,e in enumerate(c['edges']):
  assert type(e['id']) is int and e['id']==i
  assert all(type(e[k]) is int for k in ['u','v','weight']) and 0<=e['u']<e['v']<c['n'] and e['weight']>0
  pairs.append((e['u'],e['v']))
 assert len(set(pairs))==len(pairs)
def distances(n,edges,mask):
 d=[[0 if u==v else INF for v in range(n)] for u in range(n)]
 for e in edges:
  if mask>>e['id']&1:d[e['u']][e['v']]=d[e['v']][e['u']]=e['weight']
 for k in range(n):
  for u in range(n):
   for v in range(n):d[u][v]=min(d[u][v],d[u][k]+d[k][v])
 return d
@lru_cache(None)
def tables(n,edge_tuple):
 edges=[dict(id=i,u=u,v=v,weight=w) for i,(u,v,w) in enumerate(edge_tuple)]
 ds=[distances(n,edges,m) for m in range(1<<len(edges))]
 costs=[sum(e['weight'] for e in edges if m>>e['id']&1) for m in range(len(ds))]
 return ds,costs

def allowed(current,new,method,edges):
 a=new&~current
 if method=='deletion':return not a
 if a.bit_count()<=1:return True
 if method!='two-edge-path' or a.bit_count()!=2:return False
 es=[e for e in edges if a>>e['id']&1]
 return bool({es[0]['u'],es[0]['v']}&{es[1]['u'],es[1]['v']})

def run_case(c):
 validate(c);edges=c['edges'];ds,costs=tables(c['n'],tuple((e['u'],e['v'],e['weight']) for e in edges));full=len(ds)-1;ref=ds[full];p,q=c['stretch'];assert max(map(max,ref))<INF
 feasible=[m for m,d in enumerate(ds) if all(d[u][v]*q<=ref[u][v]*p for u in range(c['n']) for v in range(c['n']))];ranked=sorted(feasible,key=lambda m:(costs[m],m))
 mask=0;greedy=[]
 for e in sorted(edges,key=lambda e:(e['weight'],e['id'] if c['order']=='ascending' else -e['id'])):
  before=mask;needed=ds[mask][e['u']][e['v']]*q>ref[e['u']][e['v']]*p
  if needed:mask|=1<<e['id']
  greedy.append(dict(edge=e['id'],before=before,after=mask,added=needed,endpoint_distance=ds[before][e['u']][e['v']]))
 assert mask in feasible;start=mask;policies={}
 def state(m):
  ratios=[Fraction(ds[m][u][v],ref[u][v]) for u in range(c['n']) for v in range(u+1,c['n'])];ratio=max(ratios)
  return dict(mask=m,weight=costs[m],distances=ds[m],max_stretch=[ratio.numerator,ratio.denominator])
 policies['greedy']=dict(states=[state(start)],moves=[],final_mask=start,final_weight=costs[start])
 for method in ['deletion','one-edge','two-edge-path']:
  current=start;states=[state(current)];moves=[]
  while True:
   best=next(m for m in ranked if allowed(current,m,method,edges))
   if costs[best]>=costs[current]:break
   added=best&~current;removed=current&~best
   moves.append(dict(before=current,after=best,added=[e['id'] for e in edges if added>>e['id']&1],removed=[e['id'] for e in edges if removed>>e['id']&1],added_weight=costs[added],removed_weight=costs[removed],saving=costs[current]-costs[best]));current=best;states.append(state(current))
  policies[method]=dict(states=states,moves=moves,final_mask=current,final_weight=costs[current],stopping_best_mask=best,stopping_best_weight=costs[best])
 oracle=ranked[0];policies['oracle']=dict(states=[state(oracle)],moves=[],final_mask=oracle,final_weight=costs[oracle])
 return dict(id=c['id'],greedy_decisions=greedy,feasible_masks=feasible,policies=policies)

def summarize(cases,rows):
 def paired(sub,baseline):
  delta=[r['policies']['two-edge-path']['final_weight']-r['policies'][baseline]['final_weight'] for r in sub]
  return dict(lower=sum(x<0 for x in delta),tie=sum(x==0 for x in delta),higher=sum(x>0 for x in delta))
 totals={}
 for m in METHODS:
  ratios=[Fraction(r['policies'][m]['final_weight'],r['policies']['oracle']['final_weight']) for r in rows];mx=max(ratios)
  totals[m]=dict(weight=sum(r['policies'][m]['final_weight'] for r in rows),optimal_hits=sum(x==1 for x in ratios),max_ratio=[mx.numerator,mx.denominator],accepted_moves=sum(len(r['policies'][m]['moves']) for r in rows))
 strata={}
 for key in ['topology','stretch','order']:
  strata[key]={}
  for value in sorted(set(json.dumps(c[key]) for c in cases)):
   sub=[r for c,r in zip(cases,rows) if json.dumps(c[key])==value];strata[key][value]=dict(cases=len(sub),vs_one_edge=paired(sub,'one-edge'))
 return dict(cases=len(rows),paired={m:paired(rows,m) for m in ['greedy','deletion','one-edge']},totals=totals,strata=strata,scope='Complete authored finite domain; no natural frequency, novelty, asymptotic or CPU-speed claim')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'results');a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);assert not (a.output/'study.json').exists(),'Refusing to overwrite original output'
 seal=json.loads((ROOT/'inputs/seal.json').read_text());raw=(ROOT/'inputs/cohort.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==seal['cohort_sha256'];assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256']
 started=time.perf_counter();cases=json.loads(raw);rows=[run_case(c) for c in cases];b=(json.dumps(rows,separators=(',',':'))+'\n').encode();(a.output/'study.json').write_bytes(b);summary=summarize(cases,rows);summary['study_sha256']=hashlib.sha256(b).hexdigest();(a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(a.output/'execution.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),seconds=time.perf_counter()-started,command='python3 research/study.py',cases=len(rows)),indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
