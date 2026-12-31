from data import *
import collect,space,data
from aggregate import dat,label,agg
k='RA_PartyScene_s96_n33_q32'
def info(k):
 a=transfer.folds.data[k];r=load(transfer.F/f'anchors/{k}/done.json')
 raw,md=old.checks(a);assert len(md)==33 and r['stream']==sha(a['file'])
 w,h=r['w'],r['h'];s=w*h*3//2
 f=root/'cfg/per-sequence/PartyScene.cfg'
 assert sha(f)==r['seq_sha']
 fname=re.search(r'^InputFile\s*:\s*(\S+)',f.read_text(),re.M)[1]
 with (P.home()/'videos/classC'/fname).open('rb')as fp:
    fp.seek(s*a['start']);b=fp.read(33*s)
    assert hashlib.sha256(b).hexdigest()==r['raw']
 return dict(k=k,p=r['stream'],s=a['file'],h=md,r=r['rec'],raw=r['raw'],bits=r['bits'],title=a['title'],ss=a['start'],width=w,height=h,qp=32,n=33,x=np.frombuffer(b,np.uint8).reshape(33,s)[:,:w*h].astype(np.int32)*4,conf=r['config_sha'])
def arm():
 data.long.append(k)
 if k not in space.long:space.long.append(k)
if __name__=='__main__':
 arm()
 if 'read'in sys.argv:
    s=(here/'collect.py').read_text()
    assert 'encoder_lowdelay_nx2High' in s
    exec(s[s.index('def run(k):'):s.index("if __name__==")].replace('sourceinfo(k)','info(k)').replace('encoder_lowdelay_nx2High','encoder_randomaccess_nx2High'))
    run(k)
 if 'calc'in sys.argv:space.extract(k)
 tt=dat(k,'cover');g=tt[(tt['side']=='P')]
 print('all inter, bi, valid, diff, sameref, differentref',len(g),*(int(g[i].sum())for i in ('bi','vis','diff')),sum(g['eqref']*g['diff']),sum(g['diff']*(1-g['eqref'])))
 d=dat(k,'dirs');inter=np.loadtxt(here/'capture'/k/'inter.csv',delimiter=',',dtype=int)
 print('CAUTION: BDOF CU calls',np.sum(inter[:,8]),'valid',sum(inter[:,10]==1),'bad',sum(inter[:,10]==-1))
 rows=[]
 for l in ['pair','mirror','tangent','back']:
    t=d[d['kind']==l]
    for n,sel in [('all',t),('DCT2',t[t['base']==1])]:
        v=agg(sel,k);rows.append(dict(**label(k),kind=l,scope=n,**v))
        print(l,n,v['n'],*(round(v[h],5)for h in ['share','E','ang','paid','free','after1']))
 write('ra_cost.csv',rows)
 write('ra_scope.csv',[dict(**label(k),n=len(tt),inter=len(g),bi=sum(g['bi']),valid=sum(g['vis']),diff=sum(g['diff']),same=sum(g['eqref']*g['diff']),nBIOcu=sum(inter[:,8]),nWcu=sum(inter[:,10]==1),bad=sum(inter[:,10]==-1))])
