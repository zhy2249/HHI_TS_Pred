from study2 import *
def publish(live):
 records=read('matrix' if live else 'draft')
 obj={'LB':{},'RA':{}}
 for z in records:
  item={}
  for k,v in z.items():
   try:item[k]=float(v)
   except ValueError:item[k]=v
  if not live:
   item['solo_cpu_pct']=None;item['marg_cpu_pct']=None
  item['bg']=[];item['title']=caption(z['scope'])
  obj[z['cfg']].setdefault(z['scope'],{})[z['source']]=item
 for x in read('backgrounds'):obj[x['cfg']][x['scope']][x['source']]['bg'].append([x['base'],x['joint'],float(x['bd_611_pct'])])
 assert all(len(t['bg'])==8 for v in obj.values()for row in v.values()for t in row.values())
 src=(lab/'dashboard.html').read_text()
 content=json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
 target=root/'ST2.html' if live else lab/'preview.html'
 put(target,replace(src,'@@DATA@@',content));print(target.name,target.stat().st_size)
if __name__=='__main__':publish('--draft'not in sys.argv)
