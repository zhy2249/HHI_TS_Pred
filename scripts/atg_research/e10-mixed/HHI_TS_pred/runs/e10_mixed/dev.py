from cases import *
def append():
 for q in (27,37):
    k=f'LB_KristenAndSara_s448_f32_q{q}'
    zz=next(z for z in rows(A/'cases.csv')if z['case']==k)
    z=P(next(l.split()[-1]for l in (A/'files.txt').read_text().splitlines()if l.split()[1]==k))
    cases[k]=dict(role='dev',cfg='LB',title='KristenAndSara',start=448,n=32,q=q,file=z/'input.bin',log=z/'encode.log',digest=zz['sha256'],kind='legacy',ip=-1)
 k='RA_PartyScene_s320_n65_q37'
 t=load(TS/k/'reference/ok.json');p=TS/k/'reference'/t['attempt']
 assert t['signature']['tree']==load(Q/'frozen.json')['original']and t['signature']['role']=='reference'
 cases[k]=dict(role='dev',cfg='RA',title='PartyScene',start=320,n=65,q=37,file=p/'stream.bin',log=p/'encode.log',digest=t['outputs']['stream.bin'],kind='RA_reference',ip=64)
append()
for a,b in itertools.combinations(cases.values(),2):
 if a['role']!=b['role']and a['title']==b['title']:assert a['start']+a['n']<=b['start']or b['start']+b['n']<=a['start']
if __name__=='__main__':
 for k,z in cases.items():
    if z['role']!='dev':continue
    for m in ['old1','old3']:
        trans(m,'Unified',k,z,True);trans(m,'Original',k,z)
