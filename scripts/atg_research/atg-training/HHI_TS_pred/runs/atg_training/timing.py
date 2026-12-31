from finaldata import *
def bench():
   d=R/'bench';d.mkdir(exist_ok=True)
   entries=[]
   samples=['LB_BQMall_s64_f32_q27','LB_Johnny_s64_f32_q27','RA_BQMall_s256_n33_q37','RA_Johnny_s64_n33_q37']
   for it in [-1,0,1,2,3]:
      for j in (range(4) if it%2==0 else reversed(range(4))):
        key=samples[j]
        if it<0 and j!=0:continue
        for m in (range(4)if it%2==0 else reversed(range(4))):
           approved=json.loads((X/'verify'/f'prod{m}'/key/'complete.json').read_text())
           prefix=X/'verify'/f'prod{m}'/key
           stream=(X/'tapes'/f'prod{m}_Original'/key/'test.bin')if m else (next(P(x.split()[-1]) for x in (A/'files.txt').read_text().splitlines()if x.split()[1]==key)/'input.bin' if key.startswith('LB') else
              (X/'anchors'/key/'stream.bin'if 'Johnny'in key else next((P.home()/'.codex/worktrees/ts-r85/HHI_TS_pred/runs/ts_r85/points'/key/'reference').glob('attempt_*/stream.bin'))))
           ref=X/f'prod{m}/bin/release/DecoderApp';test=program(m)/'DecoderApp'
           assert sha(ref)==approved['codec']and sha(stream)==approved['stream']
           md=lambda s:re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
           gt=md((prefix/'decode.log').read_text())
           assert len(gt)==approved['md5']
           for side,exe in ([('M1',ref),('integration',test)]if (j+m+it)%2==0 else [('integration',test),('M1',ref)]):
              f=d/f'{key}_{m}_{it}_{side}.json'
              if not f.exists():
                 t0=time.monotonic()
                 log=f.with_suffix('.log')
                 with log.open('wb')as out:
                    p=subprocess.Popen(['taskset','-c','4',exe,'-b',stream,'--SEIDecodedPictureHash=1'],cwd=d,env={'HOME':str(P.home()),'PATH':'/usr/bin:/bin','LANG':'C','OMP_NUM_THREADS':'1'},stdout=out,stderr=out)
                    _,status,u=os.wait4(p.pid,0)
                    p.returncode=os.waitstatus_to_exitcode(status)
                 elapsed=time.monotonic()-t0
                 assert p.returncode==0 and md(log.read_text())==gt
                 a=dict(group=m,case=key,round=it,side=side,core=4,frames=len(gt),cpu=u.ru_utime+u.ru_stime,elapsed=elapsed,decoder=sha(exe),stream=approved['stream'])
                 save(f,a)
              a=json.loads(f.read_text());assert a['decoder']==sha(exe)
              if it>=0:entries.append(a)
        print(time.ctime(),it,key,len(entries),flush=True)
   writecsv(R/'timing.csv',entries)
if __name__=='__main__':bench()
