from results import *
import time
import subprocess
def check(l,k):
 old,p=paths(l,k)
 base=old/('stream.bin'if k in keys else 'trial.bin')
 new=p/('new.bin'if k in keys else 'trial.bin')
 recon=p/('encoded.yuv'if k in keys else 'rec.yuv')
 sr=R/('clean'+l)/'HHI/bin/release'
 ok=[]
 tst=R/'final_check'/l/k;tst.mkdir(exist_ok=True,parents=True)
 assert not (tst/'tq4-u1.plan').exists()
 oldy=old/('enc.yuv'if k in keys else'rec.yuv')
 for app,infile,outfile,good in [(sr/'DecoderApp',new,recon,True),(sr/'DecoderAnalyserApp',new,recon,True),(sr/'DecoderApp',base,oldy,True),(R/('Off'+l+'Decoder'),base,oldy,True),(R/('Off'+l+'Decoder'),new,None,False)]:
    ac=app.name+('-Current'if infile==base else '-experiment')
    cmd=['taskset','-c','0',str(app),'-b',str(infile)]
    if good:cmd+=['-o','current.yuv','--OutputBitDepth=10']
    ret=subprocess.run(cmd,cwd=tst,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    text=ret.stdout.decode(errors='replace')
    (tst/(ac+'.log')).write_text(text)
    if good:
        assert ret.returncode==0 and text.count('(OK)')==3 and sha(tst/'current.yuv')==sha(outfile),(k,l,ac,text[-240:])
    else:assert ret.returncode!=0 and 'unavailable experimental profile'in text
    ok.append(dict(method=l,case=k,role=ac,success=good,md5=text.count('(OK)'),stream=sha(infile),decoder=sha(app),recon=sha(outfile)if good else 'refused'))
 return ok
def timer():
 a=[];b=[]
 for it in range(-1,4):
    for j,(l,k) in enumerate(cases):
       old,p=paths(l,k)
       base=old/('stream.bin'if k in keys else'trial.bin')
       new=p/('new.bin'if k in keys else'trial.bin')
       for side in ([1,0] if (j+it)%2 else[0,1]):
          app=R/('clean'+l)/'HHI/bin/release/DecoderApp' if side else R/('Off'+l+'Decoder')
          cmd=['taskset','-c','0',app,'-b',new if side else base]
          ret=subprocess.run(cmd,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
          t=ret.stdout.decode(errors='replace')
          assert t.count('(OK)')==3
          a.append(dict(method=l,case=k,round=it,version=side,cpu=float(re.search(r'Total Time:\s*([\d.]+) sec',t)[1]),core=0))
 for l,k in cases:
    ix=lambda z:[y['cpu']for y in a if y['method']==l and y['case']==k and y['round']>=0 and y['version']==z]
    q,v=ix(0),ix(1);percent=[100*pair[1]/pair[0]for pair in zip(q,v)]
    b.append(dict(method=l,case=k,base=stat.median(q),test=stat.median(v),pct=100*stat.median(v)/stat.median(q),pairLo=min(percent),pairHi=max(percent)))
 for l in labels:print(l,sum(z['test']for z in b if z['method']==l)/sum(z['base']for z in b if z['method']==l))
 save(R/'time.csv',a);save(R/'timing.csv',b)
if __name__=='__main__':
 save(R/'decoder.csv',sum([check(l,k)for l,k in cases],[]))
 assert all(jsonfile(R/('verify'+l)/'result.json')['same']for l in labels)
 save(R/'verifyBuild.csv',[jsonfile(R/('verify'+l)/'result.json')for l in labels])
 print('verify PASS',flush=True)
 timer()
