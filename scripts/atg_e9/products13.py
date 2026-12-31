"""Exact strength reduction for the frozen nonnegative rational predicates. Keep the original tables and decisions."""
from foundation import *
import re,shlex
base=r/'versions/S13R1/HHI'
lib='source/Lib/CommonLib'
path=lib+'/Atg9Spectrum.h'
simple={39:('64*int(a.ptr)','int(end)+1'),41:('64*int(a.nz)','18-min(16,int(a.step))'),52:('64*R','T'),58:('64*std::abs(ex*py-ey*px)','T'),59:('64*(ex*px+ey*py)','T'),60:('64*X','std::max(1,endX)'),67:('64*X','std::max(1,X+Y)'),68:('64*endX','std::max(1,endX+endY)'),
        76:('64*(512-int(q))','std::max(1,512+int(q)*(int(a.step)-1))'),
        77:('64*int(a.nz)','1+std::max(0,16-int(a.step))'),
        124:('128*radial','B'),125:('128*D','B'),126:('128*D','radial+1'),
        127:('128*(px+py+1)','U+V+1'),128:('128*(1+x0+y0)','1+u0+v0'),
        138:('int(a.ptr)*256','std::max(1,int(end))'),139:('128*(px+1)*(py+1)','(U+1)*(V+1)'),
        150:('128*occ','mass+1'),155:('128*int(q)','int(q)+1+(512-int(q))*(k+1)'),161:('1024','n+1'),
        173:('128*(px+1)','1+U+V'),178:('128*k*int(a.ptr)','std::max(1,int(end))')}
def refactor():
    text=(base/path).read_text()
    hits=[]
    def replace(m):
        j,t=map(int,m.groups())
        if j not in simple:return m[0]
        if j in [52,58,59,60,76,77]:assert t<255
        if j in [124,125,126,127,128,139,173,178]:assert t<511
        a,b=simple[j]
        gate='known && 'if j==76 else 'n && 'if j==161 else ''
        hits.append(dict(idx=j,threshold=t))
        return f'({gate}int64_t({a})>=int64_t({t+1})*({b}))'
    text=re.sub(r'\bf(\d+)>(\d+)',replace,text)
    for key in simple:
        text=re.sub(r'  const int f'+str(key)+r'=.*?;\n','',text)
        assert not re.search(r'\bf'+str(key)+r'\b',text)
    assert text.count('zA=')==4
    outdir=r/'products13'
    outdir.mkdir(exist_ok=True)
    save(outdir/'changes.csv',hits)
    (outdir/'Atg9Spectrum.h').write_text(text)
    print('replaced',len(hits),'tests',len(set(x['idx']for x in hits)),'features')
if __name__=='__main__':refactor()
