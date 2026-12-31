from common_report import *
from actual13r import versions, parent,alltags
from combine import inventory
from streams import prefix
from collections import defaultdict
part=outD/'part7'
cohorts={'CE3':['main'],'B3':['classB'],'CE32':['history','dev32','unseen32'],'CE3alt':['hold'],'C32alt':['extra'],'B8':['freshB']}
control={'s13_'+nm:parent[i] for i,nm in [(v,n[4:]) for n,sub,v in versions]}
preferred={'s13_high':'S13-22','s13_high_intra':'S13-23','s13_lite':'S13-24','s13_full':'S13-25','s10_pairLite':'S10-20','s10_pair':'S10-18','s8_fused_hi':'S8-12','Current':'Current','E85-M':'E85-M'}
def build_rates():
    folder=r/'results13'
    methods=rows(folder/'points.csv')
    assert len(methods)==549 and len(control)==4
    checks=rows(folder/'checks.csv')
    ident=app_info('S13R1')
    assert len(checks)==280
    assert len(rows(r/'gates13.csv'))==238
    index={(x['case'],x['algorithm']):x for x in checks}
    assert len(index)==len(checks)
    eligible={k:(s,n,p)for s,k,n,p in inventory()if s in alltags}
    bypoint={(x['case'],x['name']):x for x in methods}
    assert len(bypoint)==len(methods)
    for name,loc,v in versions:
        detail=[x for x in checks if x['algorithm']==name]
        assert len(detail)==61 and sum(int(x['checked'])for x in detail)==1131
        for x in detail:
            assert int(x['profile'])==v and x['decoder']==ident['apps']['DecoderApp']
    for x in checks:
        assert x['input']==bypoint[x['case'],x['algorithm']]['sha256'] and x['output']==x['cur_sha'] and x['checked']==x['frames']
    proofs=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for method in ['s13_high','s13_lite']:
        z0=r/'smoke13'/key/method
        test=json.loads((z0/'verified.json').read_text())
        assert test['exact']and test['encoder']==ident['apps']['EncoderApp']and test['decoder']==ident['apps']['DecoderApp']
        assert test['input']==sha(z0/'stream.bin')==bypoint[key,method]['sha256']
        assert test['output']==sha(z0/'encoder.yuv')==sha(z0/'rec.yuv')==index[key,method]['cur_sha']
        del test['sec'],test['seconds']
        a,b,c=test.pop('psnr')
        proofs.append(dict(name=method,**test,psnr_y_db=a,psnr_u_db=b,psnr_v_db=c))
    save(part/'native.csv',proofs)
    save(part/'checks.csv',checks)
    cp(r/'gates13.csv',part/'gates.csv')
    proof=rows(outD/'part3/s8_verification.csv')+rows(outD/'part5/s10_verification.csv')
    old={(x['case'],x['algorithm']):x['input']for x in proof}
    old.update({(x['case'],name):x['sha256']for x in rows(outD/'part6/B8/ritual_points.csv')for name in ('s8_fused_hi','s10_pair','s10_pairLite')if x['name']==preferred[name]})
    data=[];curves=[];parts=[];means=[];changes=[];single=[];freq=[];rates=[]
    for k,group in eligible.items():
        sc,n,p=group
        ctrl=bypoint[k,'Current']
        assert sha(p/'input.bin')==ctrl['sha256']
        raw_cost=rows(r/'where13_base'/k/'detail.csv');assert len(raw_cost)==n*2
        for m,a in control.items():
            x=bypoint[k,m];y=bypoint[k,a];name=m[4:]
            f=(r/m/k/'stream.bin').read_bytes();g=(r/a/k/'stream.bin').read_bytes()
            assert hashlib.sha256(f).hexdigest()==x['sha256'] and hashlib.sha256(g).hexdigest()==y['sha256']
            assert count(f)==int(x['bits'])and count(g)==int(y['bits'])
            if (k,a) in old:assert old[k,a]==y['sha256']
            else:assert index[k,a]['input']==y['sha256']
            f0=count(prefix(f,1));g0=count(prefix(g,1))
            totals=[]
            for i in range(n):
                u=(r/m/k/f'{i}.rbsp').read_bytes();v=(r/a/k/f'{i}.rbsp').read_bytes()
                same=u==v;totals.append(same)
                if i and name in ('high_intra','lite'):assert same,(k,m,i)
                if not i and name in ('high','high_intra','full'):assert u==(r/'s13_full'/k/'0.rbsp').read_bytes()
                f1,f2=raw_cost[2*i:2*i+2];assert f1['group']=='Sig'and f2['group']=='Level'
                freq.append(dict(cohort=sc,case=k,frame=i,method=m,reference=a,raw_before=8*len(v),raw_after=8*len(u),equal=same,
                                 sig=int(f1['n']),level=int(f2['n']),sig_visits=int(f1[name+'_n']),level_visits=int(f2[name+'_n'])))
            parts.append(dict(cohort=sc,case=k,method=m,reference=a,frames=n,qp=x['qp'],bits=int(x['bits']),ref_bits=int(y['bits']),delta_bits=int(x['bits'])-int(y['bits']),
                              idr_delta=f0-g0,after_idr_delta=count(f)-f0-count(g)+g0,unchanged_trailing=sum(totals[1:])))
    for item in methods:
        sc=item['scope'];k=item['case'];m=item['name']
        x=dict(item,cohort=sc,category='B'if sc in ('classB','market','freshB')else'E'if item['title']in ('FourPeople','Johnny','KristenAndSara')else'C')
        x['status']='native_current' if m=='Current'else 'integer'if m=='E85-M'else 'replayed_decoded'
        if (k,m) in index and any(a['input']==x['sha256']for a in proofs):x['status']='native_exact'
        if sc=='market':single.append(x);continue
        x['scope']=next(label for label,tags in cohorts.items()if sc in tags)
        data.append(x)
    for stage,cohort in cohorts.items():
        p={(v['title'],v['name'],int(v['qp'])):v for v in data if v['scope']==stage}
        titles=sorted({x[0]for x in p})
        assert len(p)==len(titles)*4*9
        for nz,m in enumerate(preferred):
            if m=='Current':continue
            for base in ['Current','E85-M','s8_fused_hi','s10_pair','s10_pairLite']:
                if m==base or (m not in control and base not in ('Current','E85-M'))or(m=='E85-M' and base!='Current'):continue
                z=[]
                for title in titles:
                    v=curve(p,title,base,m)
                    assert v['gap']<1.e-8
                    v['category']=p[title,m,22]['category']
                    z.append(v)
                    for q in (22,27,32,37):changes.append(dict(curve(p,title,base,m,q),replaced=q))
                curves+=z
                def avg(q):return dict(scope=stage,method=m,reference=base,sequences=len(q),wins=sum(v['bd_611_pct']<0 for v in q),**{k:st.mean(v[k] for v in q)for k in BD})
                means.append(avg(z))
                for cat in sorted({x['category']for x in z}):rates.append(dict(avg([v for v in z if v['category']==cat]),category=cat))
    for fn,x in [('points',data),('curves',curves),('means',means),('qp',changes),('class',rates),('market',single),('pieces',parts),('events',freq)]:
        save(part/('s13_'+fn+'.csv'),x)
    print('direct checked',recheck(part,'s13'),len(parts),len(freq))
    for nm,c in control.items():
        a=[x for x in parts if x['method']==nm and x['cohort']in ('dev32','unseen32','history')]
        print(nm,'delta I',sum(z['idr_delta'] for z in a),'others',sum(z['after_idr_delta']for z in a))
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':build_rates()
