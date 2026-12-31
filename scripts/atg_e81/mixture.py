"""Create an E8.1-M conformance stream from the independently evaluated integer path."""
from pathlib import Path
from validate import decode,signal,codes
from streams import sha,count,rewrite
import json,sys,csv
def check(root,cohort,exe):
    dest=root/('mix-'+cohort)
    rows=[]
    diag=list(csv.DictReader((dest/'mix.csv').open()))
    for line in (root/(cohort+'.txt')).read_text().splitlines():
        key,name,n=line.split()
        n=int(n)
        folder=root/'data'/name
        ref=json.loads((folder/'ready.json').read_text())['md5']
        src=(folder/'input.bin').read_bytes()
        alt=dest/name
        bare,gain=rewrite(src,folder,alt,n)
        result=signal(bare,codes[4])
        path=alt/'trial.bin'
        path.write_bytes(result)
        md5=decode(exe,path,4,n,alt/'decode.log')
        assert md5==ref
        a=[r for r in diag if r['case']==name]
        assert len(a)==n
        rbsp=sum(int(r['anchor'])-int(r['share']) for r in a)
        assert rbsp==8*sum((folder/f'{j}.rbsp').stat().st_size-(alt/f'{j}.rbsp').stat().st_size for j in range(n))
        e=dict(role=key,case=name,mode=4,frames=n,rbsp=rbsp,epb=sum(gain)-rbsp,
           signal=count(result)-count(bare),net=count(src)-count(result),bits=count(result),orig=count(src),hash=sha(result),
           poc_gains=gain,md5=md5,rounding=sum(float(r['quantity']) for r in a),gap=sum(float(r['margin']) for r in a))
        rows.append(e)
        print(name,e['net'],flush=True)
    (dest/'verified.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
