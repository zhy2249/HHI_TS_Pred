"""Out-of-band CPU sampling for Linux x86-64. Do not mix with timings."""
from pathlib import Path
import os,sys,subprocess,csv,bisect,collections,array,json,re,hashlib

def run(root,dest,prof,tag,m,exe,rep):
    dest.mkdir(exist_ok=True,parents=True)
    sym=[]
    for line in subprocess.check_output(['nm','-n','-S','-C',str(exe)],text=True).splitlines():
        cols=line.split(None,3)
        if len(cols)==4 and cols[2] in 'tTwW':
            sym.append((int(cols[0],16),int(cols[1],16),cols[3]))
    sym.sort()
    start=[v[0] for v in sym]
    pc=dest/(tag+'.pc')
    pc.write_bytes(b'')
    cases=json.loads((root/'cases.json').read_text())
    for k in range(rep):
        for row in cases:
            if row['scope']!='history':continue
            src=root/row['case']/('v'+str(m)+'.bin')
            assert hashlib.sha256(src.read_bytes()).hexdigest()==row[str(m)]
            z=subprocess.run([str(exe),'-b',str(src)],env=dict(os.environ,LD_PRELOAD=str(prof.resolve()),E82_PC=str(pc.resolve())),
                capture_output=True,check=True)
            s=(z.stdout+z.stderr).decode(errors='replace')
            assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)==row['ref']
    data=array.array('L')
    data.frombytes(pc.read_bytes())
    nums=collections.Counter()
    for v in data:
        x,l,name=sym[bisect.bisect_right(start,v)-1]
        nums[name if x<=v<x+l else 'outside']+=1
    print(tag,len(data),'samples')
    with (dest/(tag+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['symbol','n','pct'])
        for i,(name,n) in enumerate(nums.most_common()):
            pct=round(n*100/len(data),4)
            w.writerow([name,n,pct])
            if i<24 or name.startswith(('Atg','TBinDecoder')):print(n,pct,name[:78])
if __name__=='__main__':
    a,b,c,k,*tests=sys.argv[1:]
    for test in tests:
        tag,m,f=test.split(':',2)
        run(Path(a),Path(b),Path(c),tag,int(m),Path(f),int(k))
