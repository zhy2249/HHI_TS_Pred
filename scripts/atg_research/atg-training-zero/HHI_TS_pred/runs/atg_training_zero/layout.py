from trees import *
import re,itertools,math
c=H/'source/Lib/CommonLib'
s=(c/'E10Models.inl').read_text()
def extract():
 ret={}
 for v,expr in [('limited','part'),('request','part'),('additive','weight')]:
    x=s.split('State::'+v+'(')[1].split('} // namespace e10')[0].split('unsigned State::')[0].split('default:')[0]
    for a,b in re.findall(r'case (\d+):(.+?)(?=case |\Z)',x,re.S):
        j=int(a);bias=0;blocks=[]
        for line in b.splitlines():
            z=re.search(r'(?:int d0?\s*=\s*|d0 \+= )(-?\d+)',line)
            if z:bias+=int(z[1])
            z=re.search(r'(?:part|weight)<(\d+)>\((\d+),',line)
            if z:blocks.append((int(z[2]),int(z[1])if expr=='weight'else 1<<int(z[1])))
            if ('return finish(' in line or 'return project<'in line)and blocks:
                ret[(v+('Short' if 'shortPath'in line else ''),j)]=(bias,blocks.copy())
 return ret
if __name__=='__main__':
 a=extract()
 for (v,j),(bias,blocks) in a.items():
    if (v=='request' and ('limited',j)in a) or v=='additive'and ('additiveShort',j)in a:
        bn,pre=a[('limited'if v=='request'else'additiveShort',j)];assert pre==blocks[:len(pre)],(j,v)
        blocks=blocks[len(pre):];bias-=bn
    if not blocks:continue
    print(v,j,bias,len(blocks),min(t for t,x in blocks),max(t for t,x in blocks),sum(x for t,x in blocks),min(x for t,x in blocks),int(bias%min(x for t,x in blocks)!=0))
