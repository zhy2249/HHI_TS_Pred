from pathlib import Path as P
import re
s=P('lab/deploy.py').read_text()
s=s.replace(" use=set();acc=[];bias=0"," use=set();acc=[];bias=0;partial=0\n shortfile=cdir/variant/'short'\n qp,cap=(int(shortfile.read_text().split()[0]),int(shortfile.read_text().split()[1+g])) if shortfile.exists() else (0,len(blocks))\n initial=len(rows)\n prefix=[]")
s=s.replace("    addr=' | '.join(terms)","    if len(rows)-initial<cap:prefix.extend(f for f,t in cuts if f not in (159,166,172))\n    addr=' | '.join(terms)")
s=s.replace("      bias+=levels[0];","      if len(rows)-initial<cap:partial+=levels[0]\n      bias+=levels[0];")
left=s.index(' base=[');right=s.index('def generate()',left)
s=s[:left]+''' begin=set(prefix)
 while True:
    n=len(begin)
    for i in list(begin):begin.update(map(int,re.findall(r'z\\[(\\d+)\\]',z[i])))
    if n==len(begin):break
 def emit(ids):return ['    const uint16_t q%d=uint16_t(%s);'%(i,expression(i))for i in sorted(ids)]
 src=emit(begin)+['    int d0 = %d, d1 = 0, d2 = 0, d3 = 0;'%partial]+acc[:cap]
 if cap!=len(blocks):
    src+=['    if (shortPath) return finish(raw, (d0 + d1) + (d2 + d3));']
    if bias!=partial:src+=['    d0 += %d;'%(bias-partial)]
    src+=emit(use-begin)+acc[cap:]
 src+=['    return finish(raw, (d0 + d1) + (d2 + d3));']
 return '\\\\n'.join(src)
''' + s[right:]
# A short path depends only on the original QP descriptor. It cannot observe a sum.
s=s.replace('  const auto a = point(*this, c, m, raw);','  // G3_LIVE_FEATURES')
s=s.replace(' print(variant,',r''' rawobs=P("lab/E10/Observation.h").read_text()
 rmap=dict(re.findall(r'z\.(\w+)=([^;]+);',rawobs))
 rmap.update(c='c',r='raw',fast='m.getStateUsed().first',slow='m.getStateUsed().second',first='m.getState().first',second='m.getState().second')
 def rx(m):
    t=rmap[m.group(1)]
    return '('+t.replace('p.spectra','spectra').replace('e.','evidence.')+')'
 body=re.sub(r'(?<!->)\ba\.(\w+)',rx,body)
 short=(cdir/variant/'short')
 cond='  const bool shortPath = (a.qp != 0 && a.qp <= '+short.read_text().split()[0]+');' if short.is_file() else ''
 body=body.replace('  // G3_LIVE_FEATURES',cond)
 print(variant,''')
s=s.replace("if not pulses:\n h=h[:h.index('struct Pulse{')]",'''h=h[:h.index('struct Point{')]+h[h.index('inline unsigned bits('):]
if not pulses:
 h=h[:h.index('struct Pulse{')]''')
P('lab/direct_model.py').write_text(s)
