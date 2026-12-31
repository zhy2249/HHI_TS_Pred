from prior32 import *
profiles={'Z':[0,1,2,3,6,9,12,15,18,22,24],'S':[0,1,2,3,6,9,12,15,18,22,24]}
def lock(save=True):
 chosen=[a for a in settings(False)if int(a['name'][1:])in profiles[a['name'][0]]]
 s=''.join(' '.join(map(str,r.values()))+'\n'for r in chosen)
 if save:put(work32/'weigh.txt',s);save32('weigh_plan',chosen)
 else:assert (work32/'weigh.txt').read_text()==s
 items=[lab32/'blend32.cpp',work32/'weigh.txt',tb32/'weigh_plan.csv',tb32/'prior_select_summary.csv',work30/'Slim30.bin',work16/'Z4.data',work21/'signs.data',work29/'table.txt']
 stamp=dict(primary=['Z12','S12'],sources='BVI only. Select 25, check 35. Full prior versus reduced initial strength at common rate. Slower update, larger prior and short observation gate are sensitivity controls. No new CTC evaluation.',policies=profiles,files={str(f.relative_to(root)):sha(f)for f in items})
 f=pub32/'weigh.json';q=json.dumps(stamp,indent=2)+'\n'
 if not f.exists():assert save;put(f,q)
 else:assert q==f.read_text()
 return chosen
def evaluate(save=True):
 lock(False)
 data=tab32('weigh_check');points=[]
 frozen={(r['i'],r['label']):r for r in tab30('review')if r['label']in ('Current','Slim30')}
 own={(r['i'],r['name']):r for r in data}
 assert len(own)==len(data)==35*sum(map(len,profiles.values()))
 for (i,k),r in own.items():
  a=co[i];assert a['part']=='check'
  base=own[i,k[0]+'0'];cur=frozen[i,'Current'];s=100/int(a['bits'])
  if k in ('Z1','S0'):
   p=frozen[i,'Current'if k=='Z1' else 'Slim30'];assert p['digest']==r['digest'] and p['payload']==r['payload']
  d=lambda w:(float(base[w])-float(r[w]))*s
  inc=d('payload');ff=d('first')
  points.append(dict(i=i,seq=a['seq'],qp=a['qp'],cfg=a['cfg'],name=k,total=(int(cur['payload'])-int(r['payload']))*s,increment=inc,first=ff,later=inc-ff,nominal=d('nominal'),writes=int(r['writes'])/int(a['regular']),mature=int(r['mature'])/max(1,int(r['writes']))))
 return group32(points,'weigh_points','total increment first later nominal writes mature'.split(),['name'],'weigh_summary',save)
if __name__=='__main__':
 if len(sys.argv)==1:lock()
 else:
  for k,q in by(evaluate(),lambda r:r['name']).items():print(k,*[round(v[x],5)for x in ('total','increment')for v in q],*[v['win']for v in q])
