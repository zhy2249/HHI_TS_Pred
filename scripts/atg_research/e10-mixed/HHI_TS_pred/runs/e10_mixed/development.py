from dev import *
def screened(all_done=True):
  out=[]
  for m in (1,3):
    for label,name in [('parent','Original'),('nearest','Unified'),('list','Rank'),('fixed','evalfull%dbase'%m),('distance','evalfull%ddist'%m),('joint','evalfull%dsmooth'%m)]:
        pairs=[]
        for k,z in cases.items():
            if z['role']!='dev':continue
            f=R/'tapes'/('old%d_'%m+name)/k/'ok.json'
            if not f.exists()and not all_done:continue
            a=load(f)
            assert a['input']==z['digest']and a['bits']==count(z['file'].read_bytes())
            pairs.append(dict(group=m,design=label,case=k,config=z['cfg'],title=z['title'],qp=z['q'],frames=z['n'],current=a['bits'],trial=a['newbits'],delta_pct=a['delta']))
        if len(pairs)==7:
            print(m,label,*(round(st.mean(r['delta_pct']for r in pairs if r['config']==q),4) for q in ['LB','RA']))
            out.extend(pairs)
  if all_done:save(R/'dev_points.csv',out)
if __name__=='__main__':screened('partial'not in sys.argv)
