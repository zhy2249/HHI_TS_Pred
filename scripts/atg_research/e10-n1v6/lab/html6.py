from query import *
numbers={name(i):i for i in [0,*selected()]}
def prepare(z):
 a={};pt={}
 for t in read(z+'summary'):
  i=numbers[t['candidate']];j=numbers[t['reference']]
  a.setdefault(i,{}).setdefault(j,{})[t['cfg']]=dict(val=float(t['bd_611_pct']),w=int(t['wins']),t1=t['seq1'],t2=t['seq2'],a=float(t['bd1']),d=float(t['bd2']),**{k:float(t[f'bd_{k}_pct'])for k in 'yuv'})
 for t in read(z+'points'):pt.setdefault(int(t['mode']),{})[t['case']]={k:t[k]for k in ('seq','cfg','start','qp','bits')}
 return dict(b=a,pt=pt)
times0={}
for (c,i),v in cpus.items():times0.setdefault(i,{})[c]=v
bundle=dict(sets=[prepare(z)for z in ['','hold_','extra_']if (tables/(z+'summary.csv')).exists()],models={t['mode']:t for t in read('models')},tm=times0)
s=(report/'head.tpl').read_text()+(report/'body.tpl').read_text().replace('__DATA__',json.dumps(bundle,ensure_ascii=False,separators=(',',':')))
put(out/'N1-V6.html',s);print('page generated',len(s))

