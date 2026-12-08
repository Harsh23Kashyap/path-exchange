"""Hand assertions, malformed contexts, planted corruptions and preserved replay."""
from pathlib import Path
import argparse,copy,hashlib,json,subprocess,sys,tempfile,time
import study,check
ROOT=Path(__file__).resolve().parents[1]
def context(n,triples,t=(2,1),order='ascending'):
 return dict(id=1,topology='hand',seed=0,n=n,edges=[dict(id=i,u=u,v=v,weight=w) for i,(u,v,w) in enumerate(triples)],stretch=list(t),order=order)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--skip-replay',action='store_true');a=ap.parse_args();start=time.perf_counter();hand=0
 c=context(3,[(0,1,1),(1,2,1),(0,2,2)]);r=study.run_case(c);assert all(p['final_mask']==3 and p['final_weight']==2 for p in r['policies'].values());hand+=1
 c=context(3,[(0,1,2),(1,2,3)]);r=study.run_case(c);assert all(p['final_mask']==3 and p['final_weight']==5 for p in r['policies'].values());hand+=1
 c=context(3,[(0,1,1),(1,2,1),(0,2,1)],(1,1));r=study.run_case(c);assert all(p['final_mask']==7 and p['final_weight']==3 for p in r['policies'].values());hand+=1
 c=context(6,[(0,1,1),(0,2,1),(3,4,1),(3,5,1),(0,3,4),(1,4,4),(2,5,4)],(3,2),'descending');r=study.run_case(c);assert r['policies']['greedy']['final_mask']==111 and r['policies']['greedy']['final_weight']==12;assert r['policies']['one-edge']['final_mask']==31 and r['policies']['one-edge']['final_weight']==8;hand+=1
 assert study.allowed(0,3,'two-edge-path',[dict(id=0,u=0,v=1),dict(id=1,u=1,v=2)]) and not study.allowed(0,3,'two-edge-path',[dict(id=0,u=0,v=1),dict(id=1,u=2,v=3)]);hand+=1
 assert study.distances(3,[dict(id=0,u=0,v=1,weight=2),dict(id=1,u=1,v=2,weight=3)],3)[0][2]==5;hand+=1
 # A triangle has three equal-weight spanning paths; numeric-mask ordering picks3.
 c=context(3,[(0,1,1),(1,2,1),(0,2,1)]);r=study.run_case(c);assert r['policies']['oracle']['final_mask']==3;hand+=1
 base=context(3,[(0,1,1),(1,2,1),(0,2,1)]);bad=[]
 for field,value in [('n',True),('n',7),('order','random'),('stretch',[True,1]),('stretch',[1,0]),('stretch',[1,2])]:
  b=copy.deepcopy(base);b[field]=value;bad.append(b)
 for field,value in [('id',True),('weight',0),('weight',1.2),('u',1),('v',3)]:
  b=copy.deepcopy(base);b['edges'][0][field]=value;bad.append(b)
 b=copy.deepcopy(base);b['edges'][2].update(u=0,v=1);bad.append(b)
 b=copy.deepcopy(base);b['edges']=[dict(id=0,u=0,v=1,weight=1)];bad.append(b)
 for b in bad:
  try:study.run_case(b)
  except AssertionError:pass
  else:raise AssertionError('Invalid context accepted')
 cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text());summary=json.loads((ROOT/'results/summary.json').read_text());corruptions=[]
 def mutant(label,edit):
  rr=copy.deepcopy(rows);ss=copy.deepcopy(summary);edit(rr,ss)
  try:check.verify(cases,rr,ss)
  except AssertionError:corruptions.append(label)
  else:raise AssertionError('Planted corruption survived: '+label)
 mutant('final weight',lambda r,s:r[0]['policies']['greedy'].__setitem__('final_weight',999))
 mutant('distance matrix',lambda r,s:r[0]['policies']['greedy']['states'][0]['distances'][0].__setitem__(1,99))
 mutant('feasible set',lambda r,s:r[0]['feasible_masks'].append(0))
 mutant('stopping choice',lambda r,s:r[0]['policies']['one-edge'].__setitem__('stopping_best_mask',0))
 mutant('greedy decision',lambda r,s:r[0]['greedy_decisions'][0].__setitem__('added',False))
 mutant('aggregate',lambda r,s:s['paired']['one-edge'].__setitem__('lower',99))
 mutant('exchange added edges',lambda r,s:r[772]['policies']['two-edge-path']['moves'][0].__setitem__('added',[0]))
 mutant('exchange removal weight',lambda r,s:r[772]['policies']['two-edge-path']['moves'][0].__setitem__('removed_weight',99))
 hashes={n:hashlib.sha256((ROOT/'results'/n).read_bytes()).hexdigest() for n in ['study.json','summary.json']};replay=False
 if not a.skip_replay:
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/'fresh';subprocess.run([sys.executable,str(ROOT/'research/study.py'),'--output',str(out)],check=True,stdout=subprocess.DEVNULL)
   for n in hashes:assert (out/n).read_bytes()==(ROOT/'results'/n).read_bytes()
   subprocess.run([sys.executable,str(ROOT/'research/check.py'),'--results',str(out),'--report',str(ROOT/'analysis/control-replay-validation.json')],check=True,stdout=subprocess.DEVNULL)
  replay=True
 assert hashes=={n:hashlib.sha256((ROOT/'results'/n).read_bytes()).hexdigest() for n in hashes}
 report=dict(passed=True,hand_assertion_groups=hand,invalid_contexts_rejected=len(bad),planted_corruptions_rejected=corruptions,byte_identical_clean_replay=replay,originals_preserved=True,seconds=time.perf_counter()-start);(ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
