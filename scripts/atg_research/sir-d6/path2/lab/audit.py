from common import *
from batch import byhash
import concurrent.futures as cf
refs={q['i']:q for q in take('equivalence')if q['code']=='Flux'}
def check(i):
 r=refs[i];m=co[i];x=byhash[m['source']];v=Path(x['file']);assert x['role']=='bvi'and x['seq']==m['seq']and 'BVI-DVC'in v.parts and v.suffix=='.bin' and sha(v)==m['source']
 app=wk/'ObserveD6';log=wk/'bits'/('%03d.obs'%int(i))
 with log.open('w')as out:
  subprocess.run([app,'-b',v,'--SEIDecodedPictureHash=1'],cwd=root,stdout=out,stderr=subprocess.STDOUT,check=True)
 a=log.read_text();z=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',a);assert len(z)==int(r['frames']) and z==x['md5']and sha(v)==m['source']
 matches=re.findall(r'D6O (\d+) (\d+)',a);assert matches and matches[-1]==(r['n'],r['digest']),(i,matches[-1:],r['n'],r['digest'])
 return dict(i=i,app=sha(app),frames=len(z),digest=r['digest'],log=sha(log),n=r['n'])
if __name__=='__main__':
 ids=sys.argv[1:];a=[]
 with cf.ThreadPoolExecutor(2)as pool:
  for r in pool.map(check,ids):print(r['i'],r['n'],r['frames'],flush=True);a.append(r)
 export('live',a)
