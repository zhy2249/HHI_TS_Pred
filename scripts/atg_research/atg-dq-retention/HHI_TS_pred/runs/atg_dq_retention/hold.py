from charge import *
import struct
hold=[x['case']for x in read(T4/'extra.csv')if x['method']=='Current']
assert len(hold)==2
for v in read(T4/'extra.csv'):
 if v['method']=='Current':cat[v['case']]=dict(case=v['case'],bits=v['bits'],sha256=v['stream'])
def info(k):
 s=T4/'check'/k/'Current';cfg=jsonfile(s/'job.json')
 y=P(cfg['input']);cmd=cfg['cmd'];size=cfg['width']*cfg['height']*3//2
 with y.open('rb')as f:f.seek(cfg['start']*size);raw=f.read(3*size)
 assert cfg['source']==hashlib.sha256(raw).hexdigest()
 assert sha(P(cfg['cfg']))==cfg['confighash']and sha(P(cfg['seq']))==cfg['seqhash']
 assert sha(s/'trial.bin')==cat[k]['sha256']
 return s,cfg
def gather(k):
 path=R/'anchors'/k;path.mkdir(exist_ok=True,parents=True);s,d=info(k)
 env=dict(os.environ,TQ_RAW=d['input'],TQ_W=str(d['width']),TQ_H=str(d['height']),TQ_START=str(d['start']))
 log=subprocess.run([R/'Observe','-b',s/'trial.bin'],cwd=path,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
 (path/'decoder.log').write_bytes(log.stdout)
 assert log.stdout.count(b'(OK)')==3
 seen=set();n=0
 for u,b in records(k):
    poc,x,y,w,h=map(int,u[:5]);n+=1
    for i in range(y,y+h,4):
     for j in range(x,x+w,4):
        key=(poc,i,j);assert key not in seen;seen.add(key)
 (path/'receipt.json').write_text(json.dumps(dict(case=k,sha=sha(path/'region.bin'),blocks=n,grid=len(seen))))
def double():
 s=(R/'ledger.inc').read_text()
 k='   T.arcs.swap(lost);'
 s=s.replace(k,r'''   int made=0;
   for(int b=0;b<int(lost.size())&&b<32&&made<48;b++){
      auto e=lost[b];const int h=mask[e.j*4+e.to];if(!h)continue;
      for(int i=0;i<b&&made<48;i++){
        Edge l=lost[i],r=e;
        if(l.j==r.j)continue;
        if(l.j>r.j)std::swap(l,r);
        int s=owner[l.j*4+l.to];if(s<0)continue;
        bool first=false,second=false;
        Cand c=make(6,s,l.gap+r.gap+tr[s].rdCost-best,l,b+1);
        c.q.assign(T.n,0);int st=s;
        for(int j=0;st>=0&&j<=T.first;j++){
           D v=tr[j*8+st];
           if(j==l.j&&((st==l.to)||(st==l.to+4&&v.rdCost<absent))){
             v={l.cost,l.a,l.from};first=true;
           }
           if(j==r.j&&((st==r.to)||(st==r.to+4&&v.rdCost<absent))){
             v={r.cost,r.a,r.from};second=true;
           }
           if(v.absLevel<0)break;
           const int pos=scan[j].idx;
           c.q[pos]=src[pos]<0?-v.absLevel:v.absLevel;
           st=v.prevId;
        }
        if(first&&second&&st==-1){T.paths.push_back(std::move(c));made++;}
      }
   }
'''+k)
 (R/'pair.inc').write_text(s)
def model():
 t=(R/'Measure.h').read_text().replace('#include "DQTrace.h"','#include "Twin.h"')
 t=t.replace(' int last=-1',' Score extra[5]{};int hits[2]{};\n int last=-1',1)
 t=t.replace('  auto&t=tap();',r'''  FILE*aux=twins::report();require(aux,55);
  auto&t=tap();''')
 t=t.replace('      if(!a.mode)require(w.D==Score(D0),24);',r'''      if(!a.mode)require(w.D==Score(D0),24);
      if(a.mode<=3){
        for(int k=1;k<=5;k++){
           twins::mode=k;
           tr.invTransformNxN(tu,c,rec,qp,false);
           twins::mode=0;
           w.extra[k-1]=eval(rec);
           w.hits[0]=twins::hits[0];w.hits[1]=twins::hits[1];
        }
      }''')
 t=t.replace('    fprintf(t.f,',r'''    if(a.mode<=3)fprintf(aux,"%d,%d,%d,%lld,%lld,%lld,%lld,%lld\n",seq,w.hits[0],w.hits[1],(long long)w.extra[0],(long long)w.extra[1],(long long)w.extra[2],(long long)w.extra[3],(long long)w.extra[4]);
    fprintf(t.f,''')
 # Double-splice candidates are evaluated last to keep single-splice counterpart metrics available.
 t=t.replace('  for(auto&a:g.paths){','  std::stable_sort(g.paths.begin(),g.paths.end(),[](const Cand&x,const Cand&y){return x.mode<y.mode;});\n  for(auto&a:g.paths){')
 (R/'MeasureTwin.h').write_text(t)
def mutate(n,s):
 if n=='TrQuant':
    f='  DTRACE_COEFF_BUF(D_TCOEFF, tempCoeff, tu, tu.cu->predMode, compID);'
    assert s.count(f)==1
    return '#include "Twin.h"\n'+s.replace(f,'  if(twins::mode&&compID==COMP_Y)twins::move(tu,tempCoeff,cQP);\n'+f)
 if n=='DepQuant':return patchdq(s).replace('"ledger.inc"','"pair.inc"')
 return patchsearch(n,s).replace('"Measure.h"','"MeasureTwin.h"')
def jobx(k,tag='transfer'):
 s,d=info(k);path=R/tag/k;path.mkdir(exist_ok=True,parents=True)
 app=R/'ProbePair';cmd=[str(app),*d['cmd'][1:]]
 f=R/'anchors'/k/'region.bin'
 if not(path/'region.bin').exists():(path/'region.bin').symlink_to(f)
 lock=dict(case=k,app=sha(app),cmd=cmd,record=sha(f),current=cat[k]['sha256'],preselection='4 terminals + all final-stage arrivals + first 8 internal alternative edges under old terminal cost plus merge margin, then diagnostics only')
 plan=path/'lock.json'
 if plan.exists():assert jsonfile(plan)==lock
 else:plan.write_text(json.dumps(lock,indent=1))
 if not(path/'trial.bin').exists():
    with open(path/'enc.log','wb')as o:subprocess.run(cmd,cwd=path,stdout=o,stderr=subprocess.STDOUT,check=True)
 assert sha(s/'trial.bin')==sha(path/'trial.bin')and sha(s/'rec.yuv')==sha(path/'rec.yuv')
 lock.update(hash=sha(path/'trial.bin'),recon=sha(path/'rec.yuv'),table=sha(path/'paths.csv'),visits=sha(path/'visits.csv'),twins=sha(path/'twins.csv'))
 (path/'receipt.json').write_text(json.dumps(lock,indent=2));print(k,'verified',flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:
    double();model()
    for k in hold:
        if not (R/'anchors'/k/'receipt.json').exists():gather(k)
    relink(build,S,'ProbePair','Encoder',[('TrQuant','Common'),('DepQuant','Common'),('IntraSearch','Encoder'),('InterSearch','Encoder')],mutate)
 if 'go'in sys.argv:
    with ThreadPoolExecutor(2)as p:list(p.map(lambda k:jobx(k,sys.argv[-1]),hold))
