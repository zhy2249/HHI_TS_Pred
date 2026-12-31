from seven import *
def summary():
 control={(r['type'],r['i']):r for r in tab7('front7')}
 baseline={r['i']:r for r in tab7('record_select')}
 assert len(baseline)==25
 a=tab7('fusion7')
 assert len(a)==len(set((z['i'],z['model'])for z in a))==225
 for x in a:
  k=x['i'];v=co[k];m=x['model'];assert v['part']=='select';x.update(seq=v['seq'],cfg=v['cfg'],qp=v['qp'])
  if m=='identity':assert x['digest']==baseline[k]['digest']and x['saved']=='0'
  if m in ['count','chain']:
   b=control['4' if m=='count'else '9',k]
   assert abs(float(b['gain'])-float(x['saved']))<1e-5,(k,m,b['gain'],x['saved'])
  x.update(gain=100*float(x['saved'])/int(v['bits']),touch=100*int(x['change'])/int(x['n']),transfer=100*int(x['converted'])/int(x['ep']))
 r=report(a,['gain','touch','transfer'],['model'])
 for u in r:
  z=[x for x in a if x['cfg']==u['cfg']and x['model']==u['model']]
  u.update(win=sum(x['gain']>0 for x in z),worst=min(x['gain']for x in z),best=max(x['gain']for x in z),maxn=max(int(x['peak'])for x in z),maxsum=max(int(x['maxSum'])for x in z))
  print(u['model'],u['cfg'],round(u['gain'],6),u['win'],round(u['worst'],5),round(u['transfer'],3))
 save7('rollfusion',r)
 save7('ptfusion',a)
if __name__=='__main__':summary()
