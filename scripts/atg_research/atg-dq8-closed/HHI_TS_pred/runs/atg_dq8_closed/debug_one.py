from staged import *
path=runtime/'DQ8'/key(jobs[0])
snaps=path/'checkpoint'
ck=snaps/'keep0.dmtcp'
v=jsonfile(path/'progress.json')
assert v['image']==ck.name and ck.stat().st_size==v['length']
hold=(path/'worker.lock').open('a');fcntl.flock(hold,fcntl.LOCK_EX|fcntl.LOCK_NB)
with open(R/'debug-local.log','a')as output:
 command=[dc/'dmtcp_restart','--new-coordinator','--ckptdir',str(snaps),'--port-file',str(path/'diagnosisPort'),ck]
 p=subprocess.Popen(['taskset','-c','0',*command],cwd=path,stdout=output,stderr=output,env=env)
 time.sleep(2)
 app=clean/'bin/release/EncoderApp'
 exe=P('/proc')/str(p.pid)/'exe'
 print('status',p.poll(),exe.resolve(),flush=True)
 assert p.poll()==None
 opts=['set pagination off','set confirm off','handle SIGUSR2 nostop noprint pass','handle SIGUSR1 nostop noprint pass','continue','bt 25','info symbol $pc','info proc mappings','detach']
 try:
   r=subprocess.run(['gdb','-q','-nx','-batch',str(app),'-p',str(p.pid)]+[x for s in opts for x in ['-ex',s]],cwd=path,stdout=output,stderr=output,timeout=90)
 finally:
   output.flush()
   if p.poll()==None:
       time.sleep(2)
       if p.poll()==None:p.terminate()
   print('exit',p.wait())
