from staged import *
path=runtime/'DQ8'/key(jobs[0])
snaps=path/'checkpoint'
ck=snaps/'keep0.dmtcp'
v=jsonfile(path/'progress.json')
assert v['image']==ck.name and ck.stat().st_size==v['length']
hold=(path/'worker.lock').open('a');fcntl.flock(hold,fcntl.LOCK_EX|fcntl.LOCK_NB)
with open(R/'trace-dq8.log','w')as output:
 command=[dc/'dmtcp_restart','--new-coordinator','--ckptdir',str(snaps),'--port-file',str(path/'diagnosisPort'),ck]
 opts=['set pagination off','set confirm off','set disable-randomization off','handle SIGUSR2 nostop noprint pass','handle SIGUSR1 nostop noprint pass','handle SIG32 nostop noprint pass','handle SIG33 nostop noprint pass','handle SIG34 nostop noprint pass','run','bt 30','info symbol $pc','info proc mappings']
 cmd=['taskset','-c','0','gdb','-nx','-q','-batch']+[x for s in opts for x in ['-ex',s]]+['--args',*command]
 p=subprocess.run(cmd,cwd=path,stdout=output,stderr=output,env=env,timeout=95)
 print(p.returncode)
