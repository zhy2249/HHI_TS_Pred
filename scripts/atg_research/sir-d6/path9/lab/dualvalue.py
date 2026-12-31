from nine import *
def assess():
 assert tab9('Dtrain16')==take('Jtrain16')
 raw=tab9('D16_select')
 rows=[]
 for (i,name,s),z in by(raw,lambda r:(r['i'],r['label'],r['scale'])).items():
  u=co[i];assert u['part']=='select'and len(z)==38
  value=lambda key:100*sum(float(x[key])for x in z)/int(u['bits'])
  rows.append(dict(i=i,seq=u['seq'],cfg=u['cfg'],model=name,scale=s,extra=value('bits'),total=value('base')+value('bits')))
 save9('train_dual',rows)
 z=report(rows,['extra','total'],['model','scale'])
 save9('initial_dual',z)
 for k,v in by(z,lambda r:r['model']).items():
  print(k,[(c['cfg'],c['scale'],round(c['extra'],6))for c in v if float(c['scale'])==.75])
if __name__=='__main__':assess()
