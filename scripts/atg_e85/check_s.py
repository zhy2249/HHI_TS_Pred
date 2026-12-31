"""Check the sparse rule against byte-level streams. Keep CP1 reports separate."""
from pathlib import Path
import sys,subprocess,csv,statistics as st,json,shutil
from rates import table,curve,BD,summary
from archive85 import header
from remux import marks,run,dump,count,sha
from time85 import clean

def make(r,sets):
    law=(Path(__file__).parent/'final.spec').read_text().splitlines()[-1].split(maxsplit=1)[1]
    (r/'delta9.spec').write_text('current C00\n+probe9 '+law+'\n')
    subprocess.run(['g++','-O3','-std=gnu++17','-Isource/Lib/CommonLib','-Iscripts/atg_e85',str(r/'sparse.cpp'),'-o',str(r/'delta9')],check=True)
    for s in sets:
        subprocess.run([str(r/'delta9'),str(r),s,'p9-'+s,str(r/'delta9.spec')],check=True)

def check(r,dec,sets):
    marks[9]=0xe853
    cache=r/'s-streams';cache.mkdir(exist_ok=True)
    summaries=[];curves=[];qpcol=[];points=[];items=[]
    names={0:'Current',1:'E4.1',3:'E8.2',5:'E8.3-F',7:'E85-B',8:'E85-H',9:'E85-S'}
    for scope in sets:
        stage='p9-'+scope
        emitted=run(r,scope,stage,[(9,'probe9')],dec)
        records=table(r,'ref-'+scope)|table(r,'cp-'+scope)|table(r,stage)
        p={};titles=[]
        for v in emitted:
            case=v['case']
            n=v['n']
            _,title,start,_,qp=case.split('_');qp=int(qp[1:])
            raw=r/'data'/case
            md=json.loads((raw/'ready.json').read_text())['md5']
            if scope not in ('smoke','ra'):
                fps={'RaceHorsesC':30,'FourPeople':60,'Johnny':60,'BasketballDrill':50}[title]
                poc,yuv,seconds=(header if scope=='extra' else summary)(raw/'encode.log',n,(raw/'input.bin').read_bytes(),fps)
                assert [z[-1] for z in poc]==md
                if title not in titles:titles.append(title)
            sample=dict(case=case,scope=scope,frames=n,ref=md,revision='CP2')
            (cache/case).mkdir(exist_ok=True)
            for m in names:
                x=records[case,m];src=r/x['stream']
                assert x['sha256']==sha(src.read_bytes())
                if m in (0,5,7,8,9):
                    sample[str(m)]=x['sha256']
                    shutil.copyfile(src,cache/case/f'v{m}.bin')
                if scope in ('ra','smoke'):continue
                row=dict(scope=scope,case=case,title=title,start=int(start[1:]),frames=n,qp=qp,mode=m,name=names[m],
                    rate_kbps=int(x['bits'])*fps/(n*1000),psnr_y_db=yuv[0],psnr_u_db=yuv[1],psnr_v_db=yuv[2],
                    bits=x['bits'],file_bits=x['total'],current_bits=records[case,0]['bits'],
                    current_rate_kbps=int(records[case,0]['bits'])*fps/(n*1000),current_psnr_y_db=yuv[0],current_psnr_u_db=yuv[1],current_psnr_v_db=yuv[2],
                    source=x['stream'],sha256=x['sha256'],status='archive-rewrite' if m else 'Current')
                p[title,m,qp]=row
                if m==9 or scope=='extra':points.append(row)
            items.append(sample)
        if scope in ('smoke','ra'):continue
        for k in ([7,8,9] if scope=='extra' else [9]):
            for m in names:
                if m>=k:continue
                a=[curve(p,v,m,k)for v in titles];curves.extend(a)
                summaries.append(dict(scope=scope,reference=names[m],method=names[k],**{j:st.mean(x[j]for x in a) for j in BD},points=4*len(titles)))
                for v in titles:
                    for q in (22,27,32,37):
                        qpcol.append(dict(**curve(p,v,m,k,q),replaced=q))
    for key,z in [('means',summaries),('curves',curves),('points',points),('qp',qpcol)]:
        dump(r/'results'/('supplement_'+key+'.csv'),z)
    (cache/'cases.json').write_text(json.dumps(items,indent=2)+'\n')
    print('checked CP2',len(items),flush=True)
if __name__=='__main__':
    root=Path(sys.argv[1])
    stages=sys.argv[3:]
    if sys.argv[2]=='build':make(root,stages)
    else:check(root,Path(sys.argv[2]),stages)
