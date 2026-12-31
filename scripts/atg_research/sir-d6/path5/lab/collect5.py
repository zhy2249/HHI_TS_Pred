from observe5 import *
def item(m):
 path=wk/'capture'/m['i'].zfill(3);ready=path/'done5.json';final=wk/("s"+m['i']+".bin")
 if ready.exists():
  z=json.loads(ready.read_text())
  assert z['app']==sha(reader) and z['src']==m['source'] and sha(final)==z['data'] and z['align']==sha(wk/'attach')
  return z
 z=one(m['i'])
 keys=['i','frames','transforms','volume','sites','observed','missing','mode_mismatch','raw']
 v=subprocess.check_output([wk/'attach',m['i']],text=True).split();assert len(v)==len(keys)
 c=dict(zip(keys,v));assert c['i']==m['i']and c['frames']==m['frames']
 z.update(**c,data=sha(final),align=sha(wk/'attach'));put(ready,json.dumps(z))
 # The aligned 8-byte records and all original hashes are retained. Drop only this observer's regenerable scratch.
 for l in ['map5.raw','predict5.raw','site5.raw','phase.bin']:(path/l).unlink()
 return z
if __name__=='__main__':
 for part in sys.argv[1:]:
  assert part in ('train','select')
  x=[r for r in co.values()if r['part']==part]
  out=[]
  with cf.ThreadPoolExecutor(2)as pool:
   for v in pool.map(item,x):out.append(v);print(part,len(out),v['i'],v['missing'],v['mode_mismatch'],flush=True)
  export('observe_'+part,out)
