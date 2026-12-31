"""Audit the actual renormalization table, including residual widths below 256."""
from pathlib import Path
import re,json,sys
def check(table):
    assert len(table)==32
    lo=511;hi=0;tested=0;out=set()
    for a in range(64,511):
        for q in range(512):
            ls=1+(a*min(q,511-q)>>9);ms=a-ls
            assert 0<ls<a and ms>0
            s=table[ls>>3];assert s==min(6,9-ls.bit_length())
            u=ms<<int(ms<256);v=ls<<s
            assert 64<=u<=510 and 64<=v<=510
            lo=min(lo,u,v);hi=max(hi,u,v);tested+=1;out.add(v)
    return dict(pairs=tested,lowest=lo,highest=hi,small_lps=sorted(t for t in out if t<256),table=table)
if __name__=='__main__':
    p=Path(sys.argv[1])
    if p.suffix=='.json':
        assert check(json.loads(p.read_text())['table'])==json.loads(p.read_text())
    else:
        h=re.search(r'ProbModelTables::m_RenormTable_32\[32\]\s*=\s*\{([^}]+)\}',p.read_text())[1]
        print(json.dumps(check([int(v)for v in h.split(',')]),indent=2))
