"""Common direct recalculation from actual discrete streams. All study comparisons are paired."""
from common_report import *
import collections
settings={
 'score':('test4','test4_', ['calibration','current','past','joint','independent','previous']),
 'warp':('registration_main','reg_',['dc','warp','dc_rich','warp_rich']),
 'tree':('label_main','tree_',['area','leaf','area_rich','leaf_rich'])}
sets=[('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32'])]
def compute(tag):
    folder,label,modes=settings[tag]
    directory=r/'combined'/tag;directory.mkdir(parents=True,exist_ok=True)
    pts=rows(r/folder/'points.csv')
    base={(x['case'],x['name']):x for x in rows(r/'bound3/points.csv')}
    for x in pts:
        if x['name']in ('Current','E85-M','s3_synth','s3_rich'):
            for k in ('sha256','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','file_bits','bits'):
                assert x[k]==base[x['case'],x['name']][k],(x['case'],k)
    summary=[];data=[];ones=[];rank=[]
    for scope,tags in sets:
        p={(x['title'],x['name'],int(x['qp'])):dict(x,cohort=x['scope'],scope=scope)for x in pts if x['scope'] in tags}
        assert len(p)==sum(x['scope']in tags for x in pts)
        titles=sorted({v[0]for v in p})
        assert len(titles)==(5 if scope=='CE32dev' else 2)
        data.extend(p.values())
        for method in modes:
            sibling='s3_rich' if 'rich'in method else 's3_synth'
            peers=['Current','E85-M',sibling]
            if tag=='score' and method!='calibration':peers.append(label+'calibration')
            if method.startswith('warp') or method.startswith('leaf'):
                peers.append(label+method.replace('warp','dc').replace('leaf','area'))
            for ref in peers:
                g=[]
                for title in titles:
                    z=curve(p,title,ref,label+method)
                    assert z['gap']<1.e-8
                    g.append(z)
                    for q in [22,27,32,37]:
                        sub=curve(p,title,ref,label+method,q)
                        ones.append(dict(sub,replaced=q))
                rank.extend(g)
                v=dict(scope=scope,method=label+method,reference=ref,sequences=len(g),wins=sum(x['bd_611_pct']<0 for x in g),**{k:st.mean(x[k]for x in g)for k in BD})
                summary.append(v)
                if ref==sibling and scope=='CE32dev':
                    print(v['method'],v['wins'],*['%.5f'%x['bd_611_pct']for x in g],'=>','%.5f'%v['bd_611_pct'])
    for name,z in [('points',data),('curves',rank),('qp',ones),('means',summary)]:save(directory/(tag+'_'+name+'.csv'),z)
    print(tag,recheck(directory,tag))
if __name__=='__main__':
    for tag in settings:compute(tag)
