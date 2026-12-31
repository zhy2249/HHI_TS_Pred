"""Derive the E9-R0 and projected model tables from source streams, never fill a point."""
from combine import *
import shutil,math
from collections import Counter
from streams import prefix
from time85 import save
out=r/'report10'
def view(scope):
    if scope=='dev32':return 'dev'
    if scope=='unseen32':return 'frozen'
    return 'earlier'
def evaluate(stage='first',include_B8=False):
    load()
    self_test()
    out.mkdir(exist_ok=True)
    other=[]
    assert stage in ('s10','b8')
    configs=[('CE3',['main']),('B3',['classB']),('CE32',['history','dev32','unseen32'])] if stage=='s10'else [('B8',['freshB'])]
    methods=['s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_metadata','s10_range','s10_pair','s10_pairLite']
    marks={'s2_med':0xe916,'s2_high':0xe915,'s3_synth':0xe918,'s3_rich':0xe919,'s8_leaf':0xe91d,'s8_joint':0xe91a,'s8_fused':0xe91b,'s8_fused_hi':0xe91c,'s9_pressure':0xe91e,'s9_early':0xe91f,'s9_adaptive':0xe920,'s9_node64':0xe921,'s10_pair':0xe922,'s10_range':0xe923,'s10_pairLite':0xe924,'s10_metadata':0xe925}
    reports={k:[]for k in ('points','curves','means','qp','class','pieces','qp_means')}
    previous={n:{a['case']:a for a in rows(r/n/'decoded.csv')}for n in methods if (r/n/'decoded.csv').exists()}
    for alg in ('s3_synth','s3_rich'):
        previous[alg]={v['case']:v for v in rows(r/('bound3'if stage=='s10'else'btest3')/(alg+'_verified.csv'))}
    for alg in ('s8_leaf','s8_joint','s8_fused','s8_fused_hi'):
        previous[alg]={v['case']:v for v in rows(r/('bound8'if stage=='s10'else'btest8')/(alg+'_verified.csv'))}
    for alg in ('s9_pressure','s9_early','s9_adaptive','s9_node64'):
        previous[alg]={v['case']:v for v in rows(r/('bound9'if stage=='s10'else'btest9')/(alg+'_verified.csv'))}
    for alg in ('s10_pair','s10_range','s10_pairLite','s10_metadata'):
        previous[alg]={v['case']:v for v in rows(r/('bound10'if stage=='s10'else'btest10')/(alg+'_verified.csv'))}
    for label,scopes in configs:
        pts={};parts=[]
        for tag,k,n,p in inventory():
            if tag not in scopes:continue
            raw=(p/'input.bin').read_bytes();cur=count(raw);assert bytedigest(raw)==json.loads((p/'ready.json').read_text())['hash']
            title,q,fps,ps=price9.data(tag,k,n,p)
            caseset={'Current':raw}
            for name in ['E85-M']+methods:
                folder=r/('rows'if name=='E85-M'else name)/k
                marker=0xe855 if name=='E85-M'else marks[name]
                bit=signal(rewrite(raw,p,folder,n)[0],marker)
                if (folder/'stream.bin').exists():assert bit==(folder/'stream.bin').read_bytes(),(k,name)
                caseset[name]=bit
            for name,bit in caseset.items():
                status='reference' if name=='Current'else 'offline'
                if k in previous.get(name,{}):
                    a=previous[name][k]
                    assert a['input']==bytedigest(bit)and a['output']==a['cur_sha']and int(a['checked'])==n
                    status='rewritten_decoded'
                if tag=='freshB'and name in ('E85-M','s2_med','s2_high'):
                    receipt=rows(r/'actual_freshB'/((name if name=='E85-M'else name.upper().replace('_','-').replace('HIGH','high').replace('MED','med').replace('LITE','lite'))+'_validation.csv'))
                    a,=[x for x in receipt if x['case']==k]
                    assert a['input']==bytedigest(bit) and int(a['checked'])==n
                    status='rewritten_decoded'
                for base in (r/'smoke'/k,r/'smoke2'/k/'S2-med',r/'smoke3'/k/'s3_synth',r/'smoke3'/k/'s3_rich',r/'smoke8'/k/'s8_joint',r/'smoke8'/k/'s8_fused_hi',r/'smoke9'/k/'s9_pressure',r/'smoke9'/k/'s9_adaptive',r/'smoke10'/k/'s10_pair',r/'smoke10'/k/'s10_pairLite'):
                    mark=base/'verified.json'
                    if mark.is_file()and json.loads(mark.read_text())['input']==bytedigest(bit):status='native_exact'
                cls={'FourPeople':'E','Johnny':'E','KristenAndSara':'E','Cactus':'B','BasketballDrive':'B','RitualDance':'B'}.get(title,'C')
                rate=count(bit)*fps/n/1000
                path=tag+'/'+k
                x=dict(scope=label,cohort=tag,case=k,title=title,category=cls,start=int(k.split('_')[2][1:]),frames=n,qp=q,name=name,bits=count(bit),file_bits=8*len(bit),rate_kbps=rate,
                       psnr_y_db=ps[0],psnr_u_db=ps[1],psnr_v_db=ps[2],current_rate_kbps=cur*fps/n/1000,
                       current_psnr_y_db=ps[0],current_psnr_u_db=ps[1],current_psnr_v_db=ps[2],current_bits=cur,baseline_M=count(caseset['E85-M']),pct_current=100*(count(bit)/cur-1),
                       pct_m=100*(count(bit)/count(caseset['E85-M'])-1),sha256=bytedigest(bit),status=status,source=path)
                assert (title,name,q)not in pts
                pts[title,name,q]=x;reports['points'].append(x)
            limits=[1,n]if n!=32 else [1,8,16,32]
            start=0;last={m:0 for m in caseset}
            for end in limits:
                now={m:count(prefix(bs,end))for m,bs in caseset.items()};bits={m:u-last[m] for m,u in now.items()}
                for m,val in bits.items():
                    reports['pieces'].append(dict(scope=label,case=k,title=title,qp=q,method=m,start=start,end=end-1,bits=val,cur=bits['Current'],M=bits['E85-M'],save=bits['E85-M']-val))
                start=end;last=now
        subjects=sorted({x[0]for x in pts})
        assert len(subjects)=={'B3':2,'CE3':2,'B8':1,'CE32-dev':5,'CE32':7}[label]
        order=['Current','E85-M']+methods
        for i,meth in enumerate(order):
            for ref0 in order[:i]:
                if ref0 not in ['Current','E85-M','s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_metadata','s10_range','s10_pair']:continue
                seqs=[];sub=[]
                for title in subjects:
                    a=curve(pts,title,ref0,meth)
                    assert float(a['gap'])<1.e-8
                    seqs.append(dict(**a,category=pts[title,meth,22]['category']))
                    for q in [22,27,32,37]:
                        qp=curve(pts,title,ref0,meth,q);assert qp['gap']<1.e-8
                        sub.append(dict(**qp,replaced=q))
                reports['curves']+=seqs;reports['qp']+=sub
                def avg(g):return dict(scope=label,method=meth,reference=ref0,**{col:st.mean(x[col]for x in g)for col in BD},sequences=len(g))
                a=avg(seqs)
                reports['means'].append(a)
                for cat in sorted(set(z['category']for z in seqs)):reports['class'].append(dict(**avg([z for z in seqs if z['category']==cat]),category=cat))
                for q in (22,27,32,37):reports['qp_means'].append(dict(**avg([v for v in sub if v['replaced']==q]),replaced=q))
                if ref0=='Current':print(label,meth,round(a['bd_611_pct'],5))
    for k,data in reports.items():save(out/(stage+'_'+k+'.csv'),data)
if __name__=='__main__':
    for stage in sys.argv[1:]:evaluate(stage)

