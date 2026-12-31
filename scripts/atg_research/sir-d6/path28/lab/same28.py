from twentyeight import *
from charge21 import source
import concurrent.futures as cf
def exe(name):return work28/'same'/name/('Read'+name)
def test(v):
 n=v['i'];label=v['label'];src=work28/'dev'/n.zfill(3)
 f=src/(label+'.bin');a=co[n];entry=source[a['source']];g=src/('same_'+label+'.log')
 assert a['part']=='select' and sha(f)==v['stream']and sha(src/(label+'.log'))==v['log']
 dec=exe(label)
 with g.open('w')as h:
  subprocess.run([dec,'-b',f,'--SEIDecodedPictureHash=1'],cwd=root,stdout=h,stderr=h,check=True);h.flush();os.fsync(h.fileno())
 txt=g.read_text()
 assert 'SIR-D6-28-R2 mode='+label in txt and 'EP=batch' in txt
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',txt)
 assert md==entry['md5']and len(md)==int(v['frames'])
 return dict(**{k:v[k]for k in ('i','cfg','seq','qp','frames','label','stream','digest','bits')},app=sha(dec),check=len(md),log=sha(g))
def main():
 pre=tab28('pre')
 with cf.ThreadPoolExecutor(2)as threads:x=list(threads.map(test,pre))
 assert len(x)==32 and sum(q['check']for q in x)==784
 save28('pre2',x);print('SSE4.1 native validation',len(x),sum(q['check']for q in x))
if __name__=='__main__':main()
