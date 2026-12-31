from port13 import *
def material():
 z=names(codes(new(src('ctc12.py'))))
 z=sub(z,('path11/tables/ctc','path12/tables/ctc'),('path11/release/matrix11','path12/release/matrix12'),('matrix12.json','matrix13.json'),('path12/release/matrix13','path12/release/matrix12'),('977e9d4a51c8b01f66ff1cb202af722d6dde2d2c9835e9dd7908f5e0feeac842','68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c'),("'Axis4':work11/'Read11','Axis8':work11/'Read11'","'Pulse4':work11/'Read11','Pulse8':work11/'Read11','Axis4':work12/'Read12','Axis8':work12/'Read12'"),("identities['Axis4']='0xD65B'","identities['Pulse4']='0xD65B';identities['Pulse8']='0xD68B';identities['Axis4']='0xD65C'"),("else work11/'ctc'/x['cid'].zfill(3)if l in ('Axis4','Axis8')","else work12/'ctc'/x['cid'].zfill(3)if l in ('Axis4','Axis8')else work11/'ctc'/x['cid'].zfill(3)if l in ('Pulse4','Pulse8')"),("v['vs'+v['label'].replace('Axis','Pulse')]","v['vsAxis8']"),("signs=sha(tb/'sources_ctc.csv')","signs=sha(tb12/'sources_ctc.csv')"),("f12=wk/'ctcsigns'","f12=work12/'ctcsigns'"),("r in take('sources_ctc')","r in tab12('sources_ctc')"))
 z=sub(z,(" assert len(index)==308"," assert len(index)==308"),(" assert all(float(v['vsAxis8'])", " assert len([v for v in take('bvi_charges') if v['label']in frozen])==4\n assert all(float(v['vsAxis8'])"))
 put(lab13/'ctc13.py',z)
 for k in ['time','proof','noise','rd']:
  z=names(new(src(k+'12.py'))).replace('ctc12 import','ctc13 import').replace("if not (tb12/","if not (tb13/")
  if k=='proof':
   z=sub(z,('D6-11 identity','D6-12 identity'),("'Axis8','Axis4','Scale8'","'Axis8','Axis4','Pulse8','Pulse4','Scale8'"))
  put(lab13/(k+'13.py'),z.replace('pulse8_exact','axis8_exact'))
if __name__=='__main__':material()
