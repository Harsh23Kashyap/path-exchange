"""Seal the authored graph domain before scoring."""
from pathlib import Path
import hashlib,json,datetime
ROOT=Path(__file__).resolve().parents[1]
TOPOLOGIES=[('triangle',3,[(0,1),(1,2),(0,2)]),('square',4,[(0,1),(1,2),(2,3),(0,3)]),('diamond',4,[(0,1),(1,2),(2,3),(0,3),(0,2)]),('tetrahedron',4,[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]),('fan',5,[(0,1),(1,2),(2,3),(3,4),(0,4),(0,2),(0,3)]),('wheel',5,[(1,2),(2,3),(3,4),(1,4),(0,1),(0,2),(0,3),(0,4)]),('ladder',6,[(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5)]),('diagonal-ladder',6,[(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4)])]
def main():
 target=ROOT/'inputs/cohort.json';assert not target.exists(),'Refusing to replace sealed cohort';cases=[]
 for name,n,edges in TOPOLOGIES:
  for seed in range(32):
   weights=[1 if seed==0 else (1 if i%2==0 else 9) if seed==1 else (9 if i%2==0 else 1) if seed==2 else i+1 if seed==3 else 1+hashlib.sha256(f'{name}:{seed}:{i}'.encode()).digest()[0]%9 for i in range(len(edges))]
   for stretch in [(5,4),(3,2),(2,1)]:
    for order in ['ascending','descending']:cases.append(dict(id=len(cases)+1,topology=name,n=n,seed=seed,edges=[dict(id=i,u=u,v=v,weight=w) for i,((u,v),w) in enumerate(zip(edges,weights))],stretch=list(stretch),order=order))
 b=(json.dumps(cases,separators=(',',':'))+'\n').encode();target.write_bytes(b)
 seal=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=len(cases),cohort_sha256=hashlib.sha256(b).hexdigest(),protocol_sha256=hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(),paper_sha256='fe1af9281354dc476352552a9e1c167dc90e70797797775df981da63e1ed45fd',outcomes_examined=False)
 (ROOT/'inputs/seal.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
if __name__=='__main__':main()
