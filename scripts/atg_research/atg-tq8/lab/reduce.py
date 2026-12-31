from records import *
import statistics
def stats():
 a=read(Z/'long_envelope.csv');v=read(Z/'long_pairs.csv');r=[];parts=[]
 for name in ['LB','RA']:
    for qp in [22,27,32,37,'all']:
        b=[w for w in a if w['label']=='pair'and w['k'].startswith(name)and (qp=='all'or w['k'].endswith('q'+str(qp)))]
        if not b:continue
        r.append(dict(config=name,qp=qp,n=len(b),**{s:statistics.mean(float(w[s])for w in b)for s in ['eff','flag','positive','negative','later']}))
 write('strata',r)
 for name in ['short','long']:
    src=read(Z/('phase_all.csv' if name=='short'else 'long_envelope.csv'))
    for w in src:
        if w['K']!='2'or w['label']!='pair'or w['tax']!='1.0'or w['cap']!='15'or float(w['tilt'])!=0:continue
        if name=='short':
            k=w['k'];src0=orig()[k];n=3;cfg='LB';title=src0['title'];start=src0['start'];qp=src0['qp'];den=int(src0['totalBits']);role=prefix(k)
        else:
            k=w['k'];s=next(v0 for v0 in v if v0['k']==k);n=int(s['poc']);cfg=s['cfg'];title=s['title'];start=s['start'];qp=s['qp'];den=int(s['bits']);role=s['set']
        parts.append(dict(case=k,scope=name,role=role,cfg=cfg,title=title,start=start,frames=n,qp=qp,whole_bits=den,tu=w['tu'],groups=w['groups'],gain_eq_bits=den*float(w['eff'])/100,percent=w['eff'],net24=w['flag'],first=w['first'],later=w['later'],positive=w['positive'],negative=w['negative']))
 write('points',parts)
 print('coverage',sum(int(q['tu'])for q in v),sum(int(q['nz'])for q in v));print('short',sum(r['whole_bits']for r in parts if r['scope']=='short'))
 for which in ['twin','grid']:
    rr=read(Z/(which+'_ideal.csv'));print(which,[round(statistics.mean(float(q[p])for q in rr),5)for p in ['free','baseword','value_reselect','bestconstant','one_bit_upper']])
    print('fit',[(key,round(statistics.mean(float(w['test_gain'])for w in read(Z/(which+'_rules.csv')) if w['view']==key),5)) for key in sorted(set(q['view']for q in read(Z/(which+'_rules.csv'))))])
 print('total entries',sum(int(t['rows'])for t in read(Z/'inputs_q.csv')))
 sources=[]
 for p in read(Z/'inputs_q.csv'):
    sources.append(dict(scope='Q',case=p['case'],tree=p['sourceTree'],cfg_sha=p['cfg'],seq_sha=p['sequence'],raw_sha=p['raw'],stream_sha=p['stream'],recon_sha=p['reconstruction'],data_sha=p['sha_region']))
 from pairs import long_rows
 for x in long_rows():
    k=x['case'];a0=next(r for r in v if r['k']==k)
    assert sha(D/'data'/k/'tu.bin')==a0['tu_sha'] and sha(D/'data'/k/'slope.bin')==a0['sha']
    sources.append(dict(scope='L',case=k,tree=sources[0]['tree'],cfg_sha=x['config'],seq_sha=x['seq'],raw_sha=x['raw'],stream_sha=x['stream'],recon_sha=x['reference'],data_sha=a0['tu_sha']))
 write('sources',sources)
if __name__=='__main__':stats()
