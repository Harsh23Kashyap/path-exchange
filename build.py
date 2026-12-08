"""Package saved graph states and independently computed input distances."""
from pathlib import Path
import hashlib,json,shutil
from research.check import reference
ROOT=Path(__file__).resolve().parent;out=ROOT/'website';(out/'data').mkdir(parents=True,exist_ok=True);cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text());chunks={};index=[]
for start in range(0,len(cases),64):
 name=f'episodes-{start//64+1:02}.json';payload=[]
 for c,r in zip(cases[start:start+64],rows[start:start+64]):
  ds,_=reference(c['n'],tuple((e['u'],e['v'],e['weight']) for e in c['edges']));payload.append(dict(context=c,result=r,reference_distances=ds[-1]));index.append(dict(id=c['id'],topology=c['topology'],seed=c['seed'],stretch=c['stretch'],order=c['order'],weight={m:p['final_weight'] for m,p in r['policies'].items()},chunk=name))
 b=(json.dumps(payload,separators=(',',':'))+'\n').encode();(out/'data'/name).write_bytes(b);chunks[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
(out/'data/index.json').write_text(json.dumps(dict(cases=index,chunks=chunks,summary=json.loads((ROOT/'results/summary.json').read_text()),seal=json.loads((ROOT/'inputs/seal.json').read_text())),separators=(',',':'))+'\n')
for f in (ROOT/'src').glob('*'):shutil.copy2(f,out/f.name)
shutil.copy2(ROOT/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Graph not found — Path Exchange</title><body><h1>This route is outside the saved graph.</h1><a href="/path-exchange/">Return to Path Exchange</a></body></html>\n');print('Built',len(chunks),'shards;',len(index),'contexts')
