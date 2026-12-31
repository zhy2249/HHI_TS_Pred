from inspect_run import *
boot=P('/proc/sys/kernel/random/boot_id').read_text().strip()
print(time.strftime('%F %T',time.gmtime()),boot[:5],int(float(P('/proc/uptime').read_text().split()[0])),end=' ')
m={}
for s in ['Current','DQ8']:
 tot=v=d=c=stale=0;l=[]
 for jj in jobs:
    p=work/s/key(jj)
    if not(p/'run.json').exists():continue
    a=readjson(p/'run.json')
    f=(p/'enc.log').read_bytes().count(b'\nPOC ') if (p/'enc.log').exists() else 0
    tot+=f
    c+=readjson(p/'progress.json').get('checkpoints',0)
    if(p/'verify.json').exists():v+=1
    if(p/'done.json').exists():d+=1
    else:
       stale+=a.get('boot')!=boot
       l.append(str(f))
 print(s,tot,'done',d,'ok',v,'ckpt',c,'stale',stale,'active',','.join(l),end=' / ')
print()
lines=(R/'tasks.log').read_text(errors='replace').splitlines()
print(lines[-1].split(' ',2)[-1][:120], 'Fail',sum('FAIL'in x for x in lines),'check:',(R/'verify.log').read_text(errors='replace')[-100:].strip()if(R/'verify.log').exists()else'-')
