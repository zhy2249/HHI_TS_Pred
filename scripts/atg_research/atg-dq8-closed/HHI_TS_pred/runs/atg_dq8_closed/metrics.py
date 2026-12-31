from jobs import *
import math
sys.path.insert(0,str(W/'scripts'))
import ts_results_ledger as ledger
from ts_fixed_analyze import bd_rate
import itertools
def typ(u):
 h=u[0];return ((h>>7)<<4)+(h&8)+(h>>1&3)+((u[1]&2)<<1 if h&1 else 0)
def nal(data):
 a=re.split(b'(\x00\x00\x00?\x01)',data);assert not a[0]
 return [(a[j-1],a[j])for j in range(2,len(a),2)]
def count(data):return sum(8*(len(a)+len(b))for a,b in nal(data)if typ(b) not in (5,6))
def conv(x):return struct.unpack('>d',bytes.fromhex(x.zfill(16)))[0]
def encframes(log):
 p=re.compile(r'^POC\s+(\d+)\s+LId:\s*\d+ TId:\s*(\d+)\s+\(\s*(\w+),\s*([IBP])-SLICE, QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[ET\s+(-?\d+)\s*\].*?\[MD5:([\w,]+)\]',re.M)
 return [dict(order=i,poc=int(pc),temporal=int(t),nal=nt,frame=ft,qp=int(q),bits=int(b),y=conv(y),u=conv(u),v=conv(v),reported_ET=int(et),md5=m)for i,(pc,t,nt,ft,q,b,y,u,v,et,m)in enumerate(p.findall(log))]
def check(m,desc):
 a=encframes(m);n=desc['n'];fps=desc['fps'];assert len(a)==n and sorted(x['poc']for x in a)==list(range(n))
 values=re.findall(r'^\s*(\d+)\s+a\s+([.\d]+)\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+[.\d]+\s+([a-f0-9]{16})\s+([a-f0-9]{16})\s+([a-f0-9]{16})',m,re.M)
 assert len(values)==1,values
 s,r,y,u,v=values[0]
 b=sum(x['bits']for x in a)
 assert n==int(s)and abs(b*fps/(1000*n)-float(r))<.00006
 for c,he in zip('yuv',(y,u,v)):
    assert abs(stat.mean(x[c]for x in a)-conv(he))<1.e-9,(c,he)
 if desc.get('preset'):
    assert 'SignPred:4'in m and ' DQ:1 'in m
    if desc['preset']=='RA_HIGH':
       assert sorted(x['poc']for x in a if x['frame']=='I')==[0,32] and a[1]['poc']==32
    else:assert [x['poc']for x in a if x['frame']=='I']==[0]
 return a
def verify(job,side,redo=False):
 k=key(job);p=work/side/k
 if not (p/'done.json').exists():return False
 d=jsonfile(p/'plan.json');tr=jsonfile(p/'done.json')
 assert all(d[name]==v for name,v in sequence(job[0],job[1]).items())
 assert tr['hash']==sha(p/'stream.bin')and tr['rec']==sha(p/'rec.yuv')and tr['log']==sha(p/'enc.log')
 m=(p/'enc.log').read_text(errors='replace')
 f=check(m,d)
 raw=(p/'stream.bin').read_bytes()
 b=count(raw)
 assert b==sum(x['bits']for x in f)
 asserts=[x['md5']for x in f];assert tr['md5']==asserts
 assert ('DQ8-R1'in m)==(side=='DQ8')
 stats=re.findall(r'^DQ8_SEARCH blocks=(\d+) dense=(\d+) ends=(\d+) edits=(\d+) end_wins=(\d+) edit_wins=(\d+)',m,re.M)
 dqt={x:sum(int(a[j])for a in stats)for j,x in enumerate(['blocks','dense','ends','edits','end_wins','edit_wins'])}
 if side=='DQ8':
    assert d['app']==jsonfile(R/'frozen.json')['test']
    assert len(stats)==2 and min(dqt.values())>0
    assert dqt['ends']<=3*dqt['blocks'] and dqt['edits']<=8*dqt['dense']
 else:assert d['app']==sha(orig/'EncoderApp') and not stats
 if redo or not(p/'verify.json').exists():
    with open(p/'dec.log','wb')as log:
        subprocess.run(['taskset','-c',str(d['core']),str(orig/'DecoderApp'),'-b','stream.bin','-o','dec.yuv','--OutputBitDepth=10'],cwd=p,env=cleanenv(),check=True,stdout=log,stderr=subprocess.STDOUT)
 o=(p/'dec.log').read_text(errors='replace')
 hits=re.findall(r'^POC\s*(\d+) .*?\[MD5:([\w,]+),\(OK\)\]',o,re.M)
 assert len(hits)==d['n'] and {int(x):z for x,z in hits}=={x['poc']:x['md5']for x in f}
 assert sha(p/'dec.yuv')==tr['rec']
 assert (p/'dec.yuv').stat().st_size==d['n']*d['w']*d['h']*3
 result=dict(case=k,side=side,frames=d['n'],fps=d['fps'],bits=b,bytes=len(raw),kbps=b*d['fps']/(d['n']*1000),y=stat.mean(x['y']for x in f),u=stat.mean(x['u']for x in f),v=stat.mean(x['v']for x in f),
    cpu=tr['cpu'],process=tr['user']+tr['sys'],wall=tr['end']-tr['start'],rss_kb=tr['peak'],core=d['core'],md5ok=len(hits),hash=tr['hash'],rec=tr['rec'],dec=sha(orig/'DecoderApp'),encoder=d['app'],cfg=d['configHash'],cfgseq=d['seqHash'],raw=d['raw'],**dqt)
 overhead=tr.get('ckUser',0)+tr.get('ckSys',0)
 result.update(checkpoints=tr.get('checkpoints',0),segments=tr.get('segments',1),overhead=overhead,appTime=tr.get('app_time',tr['cpu']))
 assert abs(tr['cpu']+overhead-result['process'])<max(.5,.002*tr['cpu'])
 assert tr['cpu']>0 and overhead>=0
 save(p/'frames.csv',f)
 (p/'verify.json').write_text(json.dumps(result,indent=1))
 return result
def summary(watch=False):
 done=set()
 while True:
    for s,j in itertools.product(('Current','DQ8'),jobs):
        k=key(j)
        if (s,k)in done:continue
        if not(work/s/k/'done.json').exists():continue
        try:
            result=verify(j,s)
            if result:
                print('verified',s,k,round(result['cpu'],1),round(result['kbps'],3),flush=True)
                done.add((s,k))
        except Exception as ex:
            print('failure',s,k,ex,flush=True);raise
    if not watch or len(done)==2*len(jobs):break
    time.sleep(25)
if __name__=='__main__':
 ledger.self_test()
 if 'unit'in sys.argv:
    for x in ['BaseLB','Fast1LB']:
       p=R/'pilot'/x;m=(p/'enc.log').read_text()
       a=check(m,dict(n=3,fps=50));assert count((p/'stream.bin').read_bytes())==sum(x['bits']for x in a)
       print(x,'OK')
 else:summary('watch'in sys.argv)
