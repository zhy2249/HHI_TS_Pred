from basis import *
from copy import deepcopy
refs={1:'R0_G3_N1',2:'H_G3_N1',3:'R1_G3_N1'}
tags={1:0xdc01,2:0xd301,3:0xd311}
labels={0:'Current',1:'M1',2:'History',3:'R1',4:'FixY',5:'FixT',6:'Legacy',7:'Raw',8:'RichY',9:'Rich',10:'Rich100',11:'Sym',12:'Int8',13:'Four',14:'Wide',15:'Tied',16:'NoR',17:'NoF',18:'NoH',19:'NoA',20:'Fresh',21:'FreshY',22:'Fresh8',23:'FreshS',24:'Split4',25:'Shape',26:'Local',27:'Deep',28:'Trim',29:'Plus',30:'Select'}
rateNames=['Revalue','Mix','Rate','Coverage','Shared','Reg','Fine','Smooth','Weighted']
for j,nm in enumerate(rateNames):
 labels[31+2*j]=nm
 labels[32+2*j]=nm+'Y'
labels.update({49:'NewSF',50:'NewType',-1:'OFF',-2:'Original',-3:'ER1'})
deliveries={-4:(38,'P'),-5:(45,'P'),-6:(38,'C'),-7:(45,'C')}
def actual(i):return deliveries[i][0] if i in deliveries else i
for i,(q,k) in deliveries.items():labels[i]=str(q)+k
def originbanks(i):
 q=deepcopy(rd(meta/'original.json'))
 if i!=1:
  f=er/'models'/('legacy3.inl'if i==2 else'bvi3.inl')
  s=f.read_text().split('uint8_t joint4[292][32] = {')[1].split('};')[0]
  val=[list(map(int,z.split(',')))for z in re.findall(r'\{([^}]+)\}',s)][:56]
  for t,v in zip(q[0]['tables']+q[1]['tables'],val):
   assert len(v)==32;t['weights']=[w&15 for w in v]+[w>>4 for w in v]
 return q
def name(i):
 return labels[i]
def mpath(i):return models/f'v{i:02}.json'
def entry(i):
 return rd(mpath(i))
def app(i,exe='DecoderApp'):
 if i in deliveries:return bin0/labels[i]/exe
 return ab/'bin/Current'/exe if i==0 else root/'off5/bin/release'/exe if i==-1 else ab/'bin/3'/exe if i==-2 else er/'bin/R0_3'/exe if i==-3 else bin0/str(i)/exe
def stream(i,k):
 i=actual(i)
 return Path(cases[k]['file'])if i<=0 and i!=-2 and i!=-3 else er/'streams'/refs[1]/(k+'.bin')if i<0 else root/'replay'/k/(str(i)+'.bin')
def stats0(i,banks,sel):
 columns={int(x['field']):x for x in read('fields')};all0=set();total=0;rec=[];weight=0
 for t in banks:
  j=t['g'];b=t['tables'];n=len(b)
  val=[tuple(x)for v in b for x in v['tests']]
  use={c for c,h in val};all0|=use;total+=n;weight+=n*(64 if i in (12,22)else 32)
  sources=cc.Counter(columns[c]['group']for c,h in val)
  assert len(val)==6*n
  rec.append(dict(mode=i,version=name(i),axis=j,source=sel[len(rec)],tables=n,conditions=len(val),distinct=len(set(val)),fields=len(use),bias=t['bias'],**{'use_'+k:sources[k]for k in 'BPSFHAVGMRX'}))
 assert total==56
 r=dict(mode=i,version=name(i),banks=len(banks),width=4 if weight==1792 else 8,tables=total,weight_B=weight,odds_B=388,model_B=weight+388,fields=len(all0),distinct=sum(q['distinct']for q in rec),tests=total*6,grid=int(any(250<=j<282 for j in all0)),ref_access=int(any(176<=j<=319 for j in all0)),id=hex(code(i)),digest=sha(mpath(i)))
 return r,rec
def compile_source(i,banks):
 prec=8 if i in (12,22)else 4
 lines=[];blocks=[];defs=[];address=[];data=read('fields')
 for h,q in enumerate(banks):
  use={x[0]for t in q['tables']for x in t['tests']}
  b=body(data,use)
  b+=f"  int d0 = {q['bias']}, d1 = 0, d2 = 0, d3 = 0;\n"
  for j,t in enumerate(q['tables']):
   w=t['weights'];assert min(w)>=0 and max(w)<1<<prec
   addr=' | '.join(f'(unsigned(q{v}<={u})<<{bit})'for bit,(v,u)in enumerate(t['tests']))
   if prec==4:
    w=[lo+16*hi for lo,hi in zip(w[:32],w[32:])]
   idx=len(lines)
   lines.append('  {'+','.join(map(str,w))+'},')
   exp=f"v5score<{t['unit']}>({idx}, {addr})" if prec==4 else f'v5table[{idx}][{addr}]'
   b+=f"  d{j%4} += {exp};\n"
  b+='  const int sum = (d0+d1)+(d2+d3);\n  return oddsRow(raw, std::clamp(sum + 194, 0, 384) >> 2);\n'
  header=('if (g == 0)'if h==0 else 'if (c < 16)' if len(banks)>2 and h==1 else 'if (c < 21)' if len(banks)>2 and h==2 else '')
  blocks.append(' '+header+' {\n'+b+' }\n')
 inc=(lab/'prefix.inc').read_text()
 inc+='''// N1-V5. Tables are constant. Comparisons are independent of score order.
namespace e10 {
'''+f'const unsigned n1Identity={hex(code(i))}u;\nconst char *const revision="V5-{i:02}-{name(i)}";\n'
 inc+='namespace {\nalignas(64) constexpr uint8_t v5table[]['+str(32 if prec==4 else 64)+'] = {\n'+'\n'.join(lines)+'\n};\n'
 if prec==4:inc+='''template<int step> inline int v5score(unsigned t, unsigned a){
  return step * int((v5table[t][a&31]>>((a>>5)*4))&15u);
}
'''
 inc+='''}
unsigned State::additive(unsigned g,unsigned c,unsigned raw,const BinProbModel_Std&m) const
{
'''+''.join(blocks)+'}\n} // namespace e10\n'
 return inc
def catalog():
 r0=[];info=[];d=read('development')+read('development2')
 def pair(n,v='a'):return [n+'0'+v,n+'1'+v]
 spec={4:pair('Fixed','h'),5:pair('Fixed'),6:pair('Legacy'),7:pair('Raw','h'),8:pair('Rich','h'),9:pair('Rich'),10:pair('Rich','d'),11:pair('Rich','b'),12:pair('Rich','i'),13:['Rich0a','Split2a','Split3a','Split4a'],14:pair('Wide'),15:pair('Tied'),16:pair('NoR'),17:pair('NoF'),18:pair('NoH'),19:pair('NoA'),20:pair('Fresh'),21:pair('Fresh','h'),22:pair('Fresh','i'),23:pair('Fresh','b'),24:['Fresh0a','Decomp2a','Decomp3a','Decomp4a'],25:pair('Shape'),26:pair('Near'),27:pair('Deep'),28:pair('Trim'),29:pair('Plus')}
 # BVI only. 30 + 26 tables, common evidence, four bits. Select separately by development gain.
 spec[30]=[max([x for x in d if int(x['axis'])==g and x['name'] in ('Rich','Wide','Tied','Fresh','Deep','Trim','Plus')and x['scheme']in ('3','4')],key=lambda t:float(t['dev_gain']))['key']for g in [0,1]]
 for i in range(1,31):
  pick=spec.get(i,[name(i)]*2)
  banks=originbanks(i)if i<4 else [rd(models/(v+'.json'))for v in pick]
  put(mpath(i),banks)
  item,rec=stats0(i,banks,pick);info+=rec;r0.append(item)
  put(bin0/str(i)/'E10Models.inl',compile_source(i,banks))
 write(tables/'models.csv',r0);write(tables/'banks.csv',info)
 put(meta/'freeze.json',dict(models={str(i):sha(mpath(i))for i in range(1,31)},pick=spec[30],learner={v:sha(lab/v)for v in ['teacher.py','fit.py','train5.cpp','basis.py','stage2.py']},train=sha(tables/'shards.csv')))
 log('frozen',len(r0),spec[30])
if __name__=='__main__':catalog()
