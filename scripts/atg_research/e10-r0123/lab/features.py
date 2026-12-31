from core import *
cm=proj/'source/Lib/CommonLib'
features=[]
def add(key,attr,expr=None):
 assert not any(f['key']==key for f in features),key
 features.append(dict(id=len(features),key=key,source=attr,expression=expr or key))
def many(prefix,names,attr):
 for a in names.split():add(prefix+a,attr)
add('c','B');add('raw','B');add('f','B')
many('a.','phase inter qp channel lw lh depth qt bt split part legal col sm mode skip merge affine td mask plane','P')
many('a.','lw0 lh0 aw0 ah0 left above','S')
many('e.','left above lm am xclass yclass','S')
many('e.','prediction dep type','P')
many('a.','ypos bpos rpos sub x y step nz kind state ns group ptr edge','K')
many('e.','axis hx hy mx my rev','K')
for j in range(4):add(f's.spectra[{j}]','K')
for j in range(12):add(f's.extra[{j}]','P'if j<4 else'S'if j<8 else'F')
for a in 'pieces half offset cover thin flags support narrow peaks mean strong highest'.split():
 for j in range(2):add(f'e.{a}[{j}]','F' if a in ('peaks','mean','strong','highest')else'S')
for key,expr in [('sumwh','w+h'),('wh','32+w-h'),('legalCount','__builtin_popcount(a.legal)'),('prevSplit','a.part+4*a.split'),('skewDepth','32+w+h-2*a.depth'),('direction','w>h'),('tone','(a.lw<<4)+a.lh')]:add(key,'P',expr)
for i in (0,1):
 k='a.lw0'if not i else'a.aw0';v='a.lh0'if not i else'a.ah0'
 for j,x in enumerate([f'16+w-{k}',f'16+h-{v}',f'32+w+h-{k}-{v}',f'{k}+{v}',f'16+{k}-{v}']):add(f'edge{i}_{j}','S',f'{k}?({x}):0')
for j,x in enumerate(['e.pieces[0]+e.pieces[1]','std::max(e.pieces[0],e.pieces[1])','a.left+16*a.above','e.left+16*e.above','e.lm+16*e.am','e.thin[0]+e.thin[1]','e.support[0]+e.support[1]','e.cover[0]+e.cover[1]','e.narrow[0]+e.narrow[1]','a.lw0+a.lh0+a.aw0+a.ah0']):add('sp'+str(j),'S',x)
for j,x in enumerate(['e.mean[0]+e.mean[1]','e.highest[0]+e.highest[1]','std::max(e.highest[0],e.highest[1])','32+s.extra[8]-s.extra[9]','32+s.extra[10]-s.extra[11]','64+s.extra[8]-s.extra[9]+s.extra[10]-s.extra[11]','e.strong[0]+e.strong[1]','e.peaks[0]+e.peaks[1]']):add('fr'+str(j),'F',x)
for j,x in enumerate(['u+v','64+u-v','e.hx+e.hy','32+e.hx-e.hy','32+e.mx-e.hx','32+e.my-e.hy','e.hx==e.mx','e.hy==e.my','e.hx*e.hy','a.x+a.y','64+a.x-a.y','a.x==1','a.y==1','int(bits(a.ptr))','int(bits(u))+int(bits(v))','mass-occ','64+mass-2*occ','64+mass-3*occ','64*occ/(mass+1)','(64*mass)/(1+occ)','a.nz+occ','a.kind+16*a.plane','a.step*a.nz','a.nz*8/(17-std::min(16,int(a.step)))','a.ptr<=1','128+int(bits(a.ptr))-int(bits(a.ypos))']):add('k'+str(j),'K',x)
for j,x in enumerate(['m.getWinSizes()','m.getAdaptRateOffset(false)','m.getAdaptRateOffset(true)','fa','sl','fr','sr','512+fa-sl','512+fr-sr','512+fa-raw','512+sl-raw','512+fr-raw','512+sr-raw','std::abs(fa-sl)','std::abs(fr-sr)','fa>sl','std::min(raw,511-raw)','512+fa-fr','512+sl-sr','(fa>>4)*32+(sl>>4)']):add('pr'+str(j),'A',x)
for j in range(4):
 dx=f'(uint16_t(p.history>>{16*j}))';ctx=f'({dx}>>1)'
 for k,y in enumerate([dx,ctx,f'{dx}?1+({dx}&1):0',f'{dx}?1+families[{ctx}-1]:0',f'{dx}?1+2*({ctx}==c+1)+({dx}&1):0',f'2048+{ctx}-c',f'{dx}?1+(families[{ctx}-1]==f):0']):add(f'h{j}_{k}','H',y)
for j,x in enumerate(['p.last','int(bits(p.tick))','512+p.last-raw','int(t.stack&4095)','int((t.stack>>6)&4095)','int(t.pulse&255)','int(t.pulse&15)','int(t.pulse&3)','t.chain','t.prior','t.prior==f+1','int(t.stack&63)','int(t.stack>>12&63)','int(t.stack>>18&63)','int(t.pulse&65535)','t.saved[f]','t.code[f]','t.stamp[f]?int(bits(p.tick-t.stamp[f]+1)):0','2048+s.drift[f]','int(p.history&1)+2*int(p.history>>16&1)+4*int(p.history>>32&1)+8*int(p.history>>48&1)']):add('h'+str(j),'H',x)
for i in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]:
 for q,key in enumerate([f't.stamp[{i}]?int(bits(p.tick+1-t.stamp[{i}])):0',f't.saved[{i}]',f't.code[{i}]',f'2048+s.drift[{i}]']):add(f'fam{i}_{q}','H',key)
for j in range(144):
 src='V'if j<44 else'M'if j<74 else'R'if j<106 else'V'if j<122 else'X'
 if j in (12,27,28,29,31):src='G'
 if j in (44,45,46,47):src='V'
 if j in (48,49,50,51,59,60,61):src='X'
 add('T'+str(j),src,f's.texture9[{j}]')
for i,key in enumerate(['32+e.hx+e.hy-e.highest[0]','32+e.hx+e.hy-e.highest[1]','32+e.hx-e.highest[0]','32+e.hy-e.highest[1]','32+e.hx+e.hy-std::max(e.highest[0],e.highest[1])','32+e.hx+e.hy-(e.mean[0]+e.mean[1])/2']):add('kf'+str(i),'KF',key)
for i,key in enumerate(['32+w+h-int(bits(u))-int(bits(v))','32+w+h-e.hx-e.hy','32+w-h+e.hx-e.hy','32+w+h-int(bits(a.ptr))']):add('kp'+str(i),'KP',key)
def write_fields():
 write(tables/'features.csv',features)
 x='''#pragma once
namespace e10{
constexpr int ER_DIM=%d;
inline void gather(const State&s,int c,int raw,const BinProbModel_Std&m,uint16_t*z){
 const auto&a=s.a;const auto&e=s.evidence;const auto&p=s.memory;const auto&t=s.trail;
 int f=families[c],w=a.lw,h=a.lh,u=s.spectra[0],v=s.spectra[1],mass=s.spectra[2],occ=s.spectra[3];
 int fa=m.getStateUsed().first>>6,sl=m.getStateUsed().second>>6,fr=m.getState().first>>6,sr=m.getState().second>>6;
'''%len(features)
 exprs=[f" z[{j}]=uint16_t({q['expression']});" for j,q in enumerate(features)]
 put(cm/'ERFields.h',x+'\n'.join(exprs)+'\n}\n}\n')
 print(len(features),cc.Counter(q['source']for q in features))
if __name__=='__main__':write_fields()
