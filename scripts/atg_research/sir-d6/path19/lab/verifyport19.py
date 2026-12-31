from port19 import *
def copyfrom(v):
 return v.replace('from eighteen import *','from nineteen import *').replace('wk=work18;dist=pub18;srcdir=lab18;take=tab18;export=save18;tb=tb18','wk=work19;dist=pub19;srcdir=lab19;take=tab19;export=save19;tb=tb19').replace('from ctc18 import','from ctc19 import').replace('replay18','replay19').replace('path17/tables/','path18/tables/').replace('matrix18.json','matrix19.json')
def gen():
 s=copyfrom(source('ctc18.py'))
 i=s.index('codes={');j=s.index('decoders=',i)
 s=s[:i]+"""codes={65535:'Current',567:'567',0xd694:'Wave18',0xd697:'Gate19'}
frozen=['Gate19'];labels=['Current','567','A4','Sum512','Pair17','Wave18']+frozen
"""+s[j:]
 s=s.replace("wk/'Read18","work18/'Read18").replace("identities={key:","decoders['Gate19']=wk/'ReadGate19'\nidentities={key:").replace("identities['Pulse4']=","identities['Pair17']='0xD691';identities['Pulse4']=")
 s=s.replace("else work17/'ctc'/","else work18/'ctc'/x['cid'].zfill(3)if l in ('Wave18','Swift18','Byte18')else work17/'ctc'/")
 s=s.replace("path17/release/matrix17.json","path18/release/matrix18.json")
 s=s.replace("fe4df16ef7492a141fd977744511b7809e3bc1426fac9f0f0b95677d4d805eb3","f703cc4c371dfd3c5588330f743e6c7696f738bb3bd3e93758510b989e0f1270")
 s=s.replace("if v['label']in frozen])==6","if v['label']in frozen])==2").replace("v['vsPair17'])>=-.08","v['vsWave18'])>=-.07")
 s=s.replace("labels[:5]","labels[:6]").replace("assert len(out)==3","assert len(out)==1").replace("if mode in ('Swift18',","if mode in ('Gate19','Swift18',")
 put(lab19/'ctc19.py',s)
 v=copyfrom(source('proof18.py')).replace('==352','==308').replace('len(packets)==6','len(packets)==4')
 a=v.index('pair17_exact=');b=v.index(" export('match'",a)
 v=v[:a]+"""wave18_exact=1,added_readers=1,Gate19=res['Gate19']['stream']))
"""+v[b:]
 v=v.replace("('Pair17','Byte18','Wave18','Swift18')","('Wave18','Gate19')")
 a=v.index(' for name,reader,pattern');b=v.index('  u=file0',a)
 v=v[:a]+""" for name,reader,pattern in [('Current','Gate19','expected D6-19 signal')]+[(k,'Gate19','expected unique SIR-D6-19 identity')for k in ['567','A4','Pair17','Lean17','One17','Sum384','Sum512','Arc512','Arc384','PrismS','PrismH','Axis8','Axis4','Pulse8','Pulse4','Scale8','Scale4','Flow8','Flow4','Proj4','Edge4','C8','Fold16','P128','Unknown','Wave18','Swift18','Byte18']]+[('Gate19','567','model mismatch'),('Gate19','Wave18','expected unique SIR-D6-18 identity')]:
"""+v[b:]
 v=v.replace('==252','==216').replace('==42','==36')
 put(lab19/'proof19.py',v)
 v=copyfrom(source('rd18.py'))
 v=v[:v.index('ids=')]+"""ids=['Current','567','A4','Sum512','Pair17','Wave18','Gate19']
pairs=[(n,'Current')for n in ids[1:]]+[(n,'567')for n in ids[2:]]+[('Gate19',k) for k in ['A4','Sum512','Pair17','Wave18']]
"""+v[v.index('def project('):]
 put(lab19/'rd19.py',v)
 v=copyfrom(source('time18.py')).replace('tb18/','tb19/')
 v=v.replace("methods=['Current','567','Pair17','Byte18','Wave18','Swift18']","methods=['Current','567','Wave18','Gate19']").replace('==352','==308').replace('252','216').replace('range(7)','range(9)').replace('six-order','four-order').replace('range(6))if step==0','range(4))if step==0').replace('%6 for i in [0,1,5,2,4,3]','%4 for i in [0,1,3,2]').replace("==list(range(6))","==[0,0,1,1,2,2,3,3]").replace("Pair17","Wave18")
 put(lab19/'time19.py',v)
if __name__=='__main__':gen()
