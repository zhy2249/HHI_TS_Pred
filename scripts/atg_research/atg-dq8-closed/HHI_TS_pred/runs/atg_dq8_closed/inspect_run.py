from jobs import *
def readjson(path):
 try:return jsonfile(path)
 except Exception:return {}
def print_status():
 boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()
 print('UTC',time.strftime('%F %T',time.gmtime()),'boot',boot,'s',int(float(P('/proc/uptime').read_text().split()[0])))
 stats=[]
 for job in jobs:
    parts=[]
    for s in ['Current','DQ8']:
       p=work/s/key(job)
       if not(p/'run.json').exists():parts.append('-');continue
       r=readjson(p/'run.json')
       if not r:parts.append('?');continue
       ready=readjson(p/'done.json')
       check=readjson(p/'progress.json')
       log=(p/'enc.log').read_text(errors='replace')if(p/'enc.log').exists()else ''
       f=log.count('\nPOC');goal=32 if job[0]=='LB'else 33
       ck=int(check.get('user',0)+check.get('sys',0))
       nr=check.get('checkpoints',0)
       dur=int(time.time()-r['started'])
       if ready:info=('verified'if(p/'verify.json').exists()else'finished')+' %.2fs'%ready['cpu']
       elif r['boot']!=boot:info='stale'
       else:info='run %ds'%dur
       parts.append(f"{f}/{goal} {info} #{nr}@{ck}s")
       stats.append((f,1 if ready else 0,1 if(p/'verify.json').exists()else 0))
    if parts!=['-','-']:print(job[0],job[1][:4],job[2],' | '.join(parts))
 print('current & test: frame,finished,verified',list(map(sum,zip(*stats))))
if __name__=='__main__':print_status()
