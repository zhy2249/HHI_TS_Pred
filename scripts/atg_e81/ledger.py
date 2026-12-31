"""Strict manifest for E8.1. Reuse the project's four-point validation and workbook cross-check."""
from pathlib import Path
import struct,sys,csv,json,re,statistics,collections,itertools
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ts_results_ledger import BD,sequence_result,self_test
from streams import count,sha
from validate import models,decode
cat=json.loads(Path(__file__).with_name('catalog.json').read_text())
def dump(dst,rows):
    dst.parent.mkdir(exist_ok=True,parents=True)
    with dst.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
def summary(log,n,blob,fps):
    txt=log.read_text()
    assert all(k in txt for k in ('TS_FIXED_PREDICTOR=current','SignPred:4','WPP:0','Slices: 1','Tiles: 1x1','Total Time:'))
    poc=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',txt,re.M)
    assert len(poc)==n and sorted(int(t[0]) for t in poc)==list(range(n))
    m=re.search(r'^\s*'+str(n)+r'\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}(\w+)\s+(\w+)\s+(\w+)',txt,re.M)
    d=lambda u:struct.unpack('>d',bytes.fromhex(u.zfill(16)))[0]
    yuv=[d(a) for a in m.groups()[1:]]
    assert max(abs(sum(d(u[j+3]) for u in poc)/n-yuv[j]) for j in range(3))<1.e-9
    assert count(blob)==sum(int(u[2]) for u in poc)
    assert abs(count(blob)*fps/n/1000-float(m[1]))<.000051
    sec=float(re.search(r'Total Time:\s+([0-9.]+) sec',txt)[1])
    return [(x[0],x[1],*x[3:]) for x in poc],yuv,sec
def point(root,cohort,case,n,mode,fps,decoder,verify):
    is_native=cohort=='native'
    src=root/'native'/case/f'v{mode}' if is_native else root/'data'/case
    origin=src/('stream.bin' if is_native else 'input.bin')
    original=origin.read_bytes()
    marks,yuv,sec=summary(src/'encode.log',n,original,fps)
    prog='';rec='';kind='native' if is_native else 'archive-current' if mode==0 else 'integer-replay'
    chk=''
    if is_native:
        run=json.loads((src/'run.json').read_text())
        assert run['stream']==sha(original) and run['job']['mode']==mode
        assert run['job']['cfg']==sha(Path(cat['config']).read_bytes())
        assert run['job']['seq']==sha((Path('cfg/per-sequence')/(run['job']['title']+'.cfg')).read_bytes())
        prog=run['job']['sha']
        log=(src/'encode.log').read_text()
        display='ATG E4.1 encoder compiled=1 depth='+str(4*mode) if run['job']['legacy'] else ' mode='+str(mode)+'\n'
        assert display in log
        rec=sha((src/'rec.yuv').read_bytes())
        assert run['rec']==rec
        if mode and (root/'main'/case/models[mode]/'trial.bin').exists():
            assert original==(root/'main'/case/models[mode]/'trial.bin').read_bytes()
            chk='byte_match'
        if verify:
            y=src/'verify.yuv'
            md5=decode(decoder,origin,mode,n,src/'verify.log',y)
            assert [a[-1] for a in marks]==md5 and rec==sha(y.read_bytes())
            chk=(chk+'|' if chk else '')+'decoder_rec_md5'
        stream=origin
    else:
        sec=''
        if mode:
            folder=root/('extended' if cohort=='archive' else 'main')
            stream=folder/case/models[mode]/'trial.bin'
            if mode==4:
                folder=root/('mix-'+cohort);stream=folder/case/'trial.bin'
            check=next(r for r in json.loads((folder/'verified.json').read_text()) if r['case']==case and r['mode']==mode)
            assert check['md5']==[a[-1] for a in marks] and check['orig']==count(original)
            assert check['hash']==sha(stream.read_bytes()) and check['bits']==count(stream.read_bytes())
            chk='native_decode_md5'
        else:
            stream=origin
            assert json.loads((src/'ready.json').read_text())['md5']==[a[-1] for a in marks]
            chk='probe_decode_md5'
    blob=stream.read_bytes()
    values=dict(bits=count(blob),file_bits=len(blob)*8,rate_kbps=count(blob)*fps/n/1000,
                **{'psnr_'+k+'_db':v for k,v in zip('yuv',yuv)})
    return dict(**values,kind=kind,encoder_s=sec,sha256=sha(blob),encoder_sha=prog,rec_sha=rec,
       mark_sha=sha(json.dumps(marks).encode()),check=chk,source=str(stream.relative_to(root)),log=str((src/'encode.log').relative_to(root)))
def run(root,cohort,out,exe,verify=False):
    s=cat['sets'][cohort];names=cat['modes'];n=s['frames']
    pts=[];curves=[]
    for title,start in s['positions'].items():
        flag=cat['classes'][title]
        fps=cat['fps'][title]
        seen={}
        for q in cat['qp']:
            prefix='LB' if cohort=='archive' else 'lowdelay'
            case=f'{prefix}_{title}_s{start}_f{n}_q{q}'
            for m in s['modes']:
                x=point(root,cohort,case,n,m,fps,exe,verify)
                seen[m,q]=x
                anchor=seen[0,q]
                assert x['mark_sha']==anchor['mark_sha'] and x['rec_sha']==anchor['rec_sha']
                pts.append(dict(set=cohort,title=title,category=flag,start=start,frames=n,qp=q,method=names[m],**x,
                     **{'current_'+k:anchor[k] for k in ('bits','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')},
                     vs_current_pct=100*(x['bits']/anchor['bits']-1),vs_e41_pct='' if not m else 100*(x['bits']/seen[1,q]['bits']-1)))
        for a,t in itertools.combinations(s['modes'],2):
            rows=[]
            for q in cat['qp']:
                r=dict(qp=q,anchor_record_status='pass',status='measured')
                for label,v in [('anchor',seen[a,q]),('test',seen[t,q])]:
                    for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):r[label+'_'+k]=v[k]
                rows.append(r)
            z=sequence_result(rows)
            assert z['status']=='complete',(a,t,z)
            curves.append(dict(set=cohort,title=title,category=flag,start=start,frames=n,reference=names[a],method=names[t],
                   source=s['kind'],**{k:z[k] for k in BD},max_workbook_error=z['max_vba_gap_pp'],points=4,status=z['status']))
    means=[]
    for a,t in itertools.combinations(s['modes'],2):
        data=[v for v in curves if v['reference']==names[a] and v['method']==names[t]]
        assert len(data)==2
        means.append(dict(set=cohort,reference=names[a],method=names[t],source=s['kind'],
                          **{k:statistics.mean(v[k] for v in data) for k in BD},points=8))
        print(cohort,names[t],names[a],*(round(means[-1][k],6) for k in BD),flush=True)
    for file,rows in [('points',pts),('curves',curves),('means',means)]: dump(out/f'{cohort}_{file}.csv',rows)
if __name__=='__main__':
    assert __debug__
    self_test()
    root,out=map(Path,sys.argv[1:3])
    for k in sys.argv[3:]:run(root,k,out,root/'release/bin/DecoderApp',k=='native')
