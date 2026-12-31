from common103 import *
p=R/'maths'
s=(W/'source/Lib/CommonLib/Contexts.cpp').read_text().split('m_binFracBits[512] = {',1)[1].split('};',1)[0]
w=re.findall(r'\{\s*\{\s*(\d+),\s*(\d+)\s*\}\s*\}',s)
assert len(w)==512
write(p/'tariff.txt',''.join(a+' '+b+'\n'for a,b in w))
assert list(map(int,(R/'Selective/a302k15/rules').read_text().split()))[20:]==[0]*20
compile_cpp('shadow103')
subprocess.run([R/'shadow103',R,','.join(PRIMARY)],check=True)
a=rows(p/'shadow.csv');assert len(a)==1792
for name in ['C1','D1']:
    b=[x for x in a if x['method']==name];assert len(b)==896
    print(name,[(k,round(sum(float(x[k])for x in b),3))for k in b[0]if k not in ('case','method','poc')])
sync()
