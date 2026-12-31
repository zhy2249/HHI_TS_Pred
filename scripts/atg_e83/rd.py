"""Frozen short-curve manifest; HHI and corrected SPS counts. One native point per mode, no imputation."""
from pathlib import Path
import argparse,json,sys,csv,hashlib,subprocess,os,struct,re,statistics,itertools
at=Path(__file__).resolve().parent
sys.path.insert(0,str(at.parent/'atg_e81'))
from ledger import dump,summary,sequence_result,BD,self_test
from streams import count,sha
from validate import decode
from mark import modes
names={0:'Current',1:'E4.1',3:'E8.2',5:'E8.3-F',6:'E8.3-L'}
comp=[(0,1),(0,3),(1,3),(0,5),(1,5),(3,5),(0,6),(1,6),(3,6),(5,6)]
def report(root,dest,stage,decoder):
    fresh=stage in ('native','replay')
    real=stage=='native'
    label='main' if fresh else 'history'
    checked=json.loads((root/label/'marked.json').read_text())
    assert len(checked)==32 and all(r['verified'] for r in checked)
    paired={(z['case'],z['mode']):z for z in checked}
    cfg=json.loads((at/'cohort.json').read_text())
    cases=cfg['main'] if fresh else [['RaceHorsesC',32],['FourPeople',96]]
    n=cfg['frames'] if fresh else 32
    qps=cfg['qp']
    out=[];curves=[];sub=[]
    for title,start in cases:
        fps=30 if title=='RaceHorsesC' else 60
        seq=Path('cfg/per-sequence')/(title+'.cfg')
        seen={}
        for q in qps:
            case=('lowdelay_' if fresh else 'LB_')+f'{title}_s{start}_f{n}_q{q}'
            src=root/'data'/case
            current=(src/'input.bin').read_bytes()
            log=root/'native'/case/'v0'/'encode.log' if fresh else src/'encode.log'
            expected,quality,_=summary(log,n,current,fps)
            ref=[m[-1] for m in expected]
            assert json.loads((src/'ready.json').read_text())['md5']==ref
            for m in names:
                oracle=src/'input.bin' if not m else root/label/case/modes[m][0]/'trial.bin'
                refBlob=oracle.read_bytes()
                if m:
                    evt=paired[(case,m)]
                    assert evt['sha256']==sha(refBlob) and count(refBlob)==evt['bits'] and evt['src']==count(current)
                sec=exe=rec=decoded=''
                joblog=log
                if real:
                    path=root/'native'/case/f'v{m}'
                    stream=path/'stream.bin'
                    run=json.loads((path/'run.json').read_text())
                    blob=stream.read_bytes()
                    z=run['job']
                    exe=z['sha']
                    assert z['mode']==m and z['qp']==q and z['start']==start and z['n']==n
                    assert z['seq']==sha(seq.read_bytes()) and z['cfg']==sha((Path('cfg')/cfg['config']).read_bytes())
                    assert sha(blob)==run['stream']
                    joblog=path/'encode.log'
                    ident=joblog.read_text()
                    assert f'ATG E8.1 encoder compiled=3 mode={m}' in ident
                    if m in (5,6):assert f'ATG E8.3 encoder compiled=1 profile={m-4}' in ident
                    actual,ps,sec=summary(joblog,n,blob,fps)
                    assert ps==quality and expected==actual,(case,m,"changed decisions or reconstruction")
                    assert blob==refBlob,(case,m,"native bytes disagree with independent replay")
                    rec=sha((path/'rec.yuv').read_bytes())
                    assert rec==run['rec']
                    marks=decode(decoder,stream,m,n,path/'check.log',path/'verified.yuv')
                    decoded=sha((path/'verified.yuv').read_bytes())
                    assert marks==ref and rec==decoded and rec==(seen.get((0,q),{}).get('rec',rec))
                else:blob=refBlob;stream=oracle
                bits=count(blob)
                row=dict(stage=stage,title=title,category='C' if fps==30 else 'E',start=start,frames=n,qp=q,
                    profile=m,method=names[m],bits=bits,file_bits=len(blob)*8,rate_kbps=bits*fps/1000/n,
                    psnr_y_db=quality[0],psnr_u_db=quality[1],psnr_v_db=quality[2],
                    current_bits=count(current),current_rate_kbps=count(current)*fps/1000/n,
                    current_psnr_y_db=quality[0],current_psnr_u_db=quality[1],current_psnr_v_db=quality[2],
                    delta82=paired[(case,3)]['bits']-bits,vs82_pct=100*(bits/paired[(case,3)]['bits']-1.),
                    seconds=sec,exe=exe,rec=rec,decoder_rec=decoded,md5_count=n,sha256=sha(blob),
                    source=str(stream.relative_to(root)),log=str(joblog.relative_to(root)),
                    status='native_rec_md5_replay_match' if real else 'fixed_path_md5')
                seen[m,q]=row
                out.append(row)
        for a,b in comp:
            def curve(replace=None):
                arr=[]
                for q in qps:
                    x=dict(qp=q,anchor_record_status='pass',status='measured')
                    for side,y in [('anchor',a),('test',b if replace==None or replace==q else a)]:
                        for col in ['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']:x[side+'_'+col]=seen[y,q][col]
                    arr.append(x)
                z=sequence_result(arr)
                assert z['status']=='complete',z
                return dict(stage=stage,title=title,start=start,frames=n,reference=names[a],method=names[b],
                   **{k:z[k] for k in BD},vba_gap=z['max_vba_gap_pp'],points=4)
            curves.append(curve())
            if real:
                for qp in qps:sub.append(dict(**curve(qp),replaced=qp))
    means=[]
    for a,b in comp:
        arr=[v for v in curves if v['reference']==names[a] and v['method']==names[b]]
        assert len(arr)==len(cases)==2
        means.append(dict(stage=stage,reference=names[a],method=names[b],
                        **{k:statistics.mean(x[k] for x in arr) for k in BD},points=8))
        print(stage,names[b],names[a],*(f"{means[-1][k]:.6f}" for k in BD))
    for k,v in [('points',out),('curves',curves),('means',means),('qp',sub)]:
        if v:dump(dest/(stage+'_'+k+'.csv'),v)
if __name__=='__main__':
    if not __debug__:raise ValueError("assertions required")
    self_test()
    root,out,exe,*sets=sys.argv[1:]
    for name in sets:report(Path(root),Path(out),name,Path(exe))
