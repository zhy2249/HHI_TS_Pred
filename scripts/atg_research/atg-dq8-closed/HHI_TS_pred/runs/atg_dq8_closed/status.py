from jobs import *
def state():
 print(time.asctime(time.gmtime()),'boot',PathBoot.read_text().strip()==(R/'boot').read_text().strip())
 print('vers.   preset    seq   QP   cpu   n       t        wait    status')
 for s in ['Current','DQ8']:
    for j in jobs:
        k=key(j);p=work/s/k
        if not (p/'run.json').exists():continue
        meta=jsonfile(p/'plan.json');n=meta['n']
        t=(p/'enc.log').read_text(errors='replace')
        ps=re.findall(r'^POC\s+(\d+).*?\[ET\s+(\d+)\s*\]',t,re.M)
        fin=(p/'done.json').exists()
        if fin:
            m=jsonfile(p/'done.json');timep=m['cpu'];left='';sta='ok'if (p/'verify.json').exists()else'end'
        else:
            timep=time.time()-jsonfile(p/'run.json')['started'];sta='active' if not re.search('ERROR|Exception|Error:',t)else'FAILED'
            if len(ps)>3:
                rem=n-len(ps)
                left=int(min(rem*stat.mean(int(z[1])for z in ps[-min(12,len(ps)-(2 if j[0]=='RA'else 1)):]),1.e9))
            else:left='?'
        print('%-7s %-8s %-5s %2d  %3d %2d/%d   %6ds   %5s %s'%(s,j[0],j[1][:4],j[2],meta['core'],len(ps),n,timep,left,sta))
 for f in ['clean-build.log','queue.log','baseline.log','verify.log']:
    if (R/f).exists():print(f,(R/f).read_text(errors='replace').strip().splitlines()[-1][:144]if (R/f).stat().st_size else 'pending')
PathBoot=P('/proc/sys/kernel/random/boot_id')
if __name__=='__main__':state()
