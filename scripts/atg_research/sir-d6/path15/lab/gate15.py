from port15 import *
def material():
 z=names(codes(new(src('ctc13.py')))).replace('matrix13.json','matrix15.json')
 z=sub(z,('path12/tables/ctc','path13/tables/ctc'),('path12/release/matrix12','path13/release/matrix13'),('68dd6c0d919abf06143623a558632c251f259cd35ef833ee059eedc3db44c13c','adeab982e213117ee83b5a863bf7c7b3a848f3202d1d5a02fdbe1ed9113df31c'),("'PrismH':work12/'Read12','PrismS':work12/'Read12'","'Axis4':work12/'Read12','Axis8':work12/'Read12','PrismH':work13/'Read13','PrismS':work13/'Read13'"),("identities['PrismH']='0xD65C'","identities['Axis4']='0xD65C';identities['Axis8']='0xD68C';identities['PrismH']='0xD68D'"),("else work12/'ctc'/x['cid'].zfill(3)if l in ('PrismH','PrismS')","else work13/'ctc'/x['cid'].zfill(3)if l in ('PrismH','PrismS')else work12/'ctc'/x['cid'].zfill(3)if l in ('Axis4','Axis8')"),("float(v['vsPrismS'])>0","float(v['vsPrismS'])>=-.06"))
 put(lab15/'ctc15.py',z)
 for k in ['time','proof','noise','rd']:
  z=names(new(src(k+'13.py'))).replace('ctc13 import','ctc15 import').replace("if not (tb13/","if not (tb15/")
  if k=='proof':
   z=sub(z,('D6-12 identity','D6-13 identity'),("'PrismS','PrismH','Pulse8'","'PrismS','PrismH','Axis8','Axis4','Pulse8'"),('axis8_exact','prismS_exact'))
  put(lab15/(k+'15.py'),z)
if __name__=='__main__':material()
