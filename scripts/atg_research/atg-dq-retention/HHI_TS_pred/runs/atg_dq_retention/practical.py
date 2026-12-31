from summary import describe
from amounts import *
def main():
 c=read(R/'control.csv');b=read(R/'attribution.csv');out=[]
 for name,ks in [('main',keys),('other',hold)]:
    a=[x for x in c if x['case']in ks and x['part']=='all']
    S=lambda q:sum(float(g[q])for g in a)
    P=lambda q:100*S(q)/S('early')
    q=dict(group=name,n=S('n'),early=S('early'),moveLo=P('moveLower'),moveHi=P('moveUpper'),Kchange=P('countChange'),last=P('lastChange'),sameEnd=P('sameTerminal'),moreR=P('plusR'),moreD=P('plusD'),both=P('both'),rawBad=S('rawReversal')/S('n'))
    print(name,q)
    for z in a:
        v=next(x for x in b if x['case']==z['case']);N=float(v['n']);B=int(v['bits']);get=lambda k:float(z[k]);S1=float(v['G1_pct'])
        out.append(dict(case=z['case'],group=name,N=int(N),reference=B,paidEight=100*get('k8joint')/B,additional8=100*get('k8inc')/B,paid8Count=get('k8allcost')/N,survivors=get('survivors')/N,allJ0=get('stage0')/N,allSplices=get('branch')/N,
           gated=100*get('k8mask')/B+S1,gatedExtra=100*get('k8mask')/B,gatedCount=get('k8maskcost')/N,conditional=100*get('gated8')/B,
           moveLo=100*get('moveLower')/get('early'),moveHi=100*get('moveUpper')/get('early'),moreR=100*get('plusR')/get('early'),moreD=100*get('plusD')/get('early'),both=100*get('both')/get('early'),corrected=100*get('sameTerminal')/get('early')))
    print(describe([z for z in out if z['group']==name],['paidEight','additional8','paid8Count','survivors','allJ0','allSplices','gated','gatedExtra','gatedCount','conditional']))
 save(R/'practical.csv',out)
 print('chart')
 for z in b:
    print(z['case'],*[round(float(z[k]),4)for k in ('G1_pct','last_pct','early_pct','forced_pct','G5_pct','K8_pct','G2K8_pct','raw_pct','rawReal_pct','K8_capture')])
if __name__=='__main__':main()
