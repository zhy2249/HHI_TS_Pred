"""Read-only experiment catalog. Reuse project PCHIP, independent integration and QP definitions."""
import argparse
import csv
import io
import json
import math
from pathlib import Path
from statistics import mean
import struct
import sys

from run import ROOT, SEQS, digest

sys.path.append(str(ROOT/'scripts'))
import ts_results_ledger as ledger

QPS=ledger.QPS
BD=ledger.BD
COMP=ledger.METRICS
NAMES='single explicit aligned replay quotient phase private soft projected pair late collapse meet exact endpoint apair ameet aluma fpair fmeet fluma freplay ffreeze fendpoint acFast acLight'.split()
D=list(SEQS)[:4]
C=list(SEQS)[4:8]


def check(test,why):
    if not test:
        raise ValueError(why)


def catalog():
    # Only explicitly named folders count. Never discover runs from a glob.
    return {
        'discovery':('v1','explicit',{
            D[0]:'single explicit private aligned replay quotient phase soft projected'}),
        'revision':('v2','pair',{
            D[0]:'pair late collapse meet exact endpoint',
            'BQSquare':'pair late collapse meet exact endpoint phase private',
            'RaceHorses':'pair late collapse meet exact endpoint private',
            D[3]:'pair late collapse meet exact endpoint private'}),
        'continuous':('v3','pair',{name:'pair' for name in C}),
        'main':('v3','apair',{
            **{name:'apair ameet aluma fpair fmeet fluma freplay ffreeze' for name in D},
            **{name:'apair ameet aluma fpair fluma ffreeze' for name in C}})
    }


def text_csv(rows):
    rows=list(rows)
    out=io.StringIO(newline='')
    wr=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    wr.writeheader()
    wr.writerows(rows)
    return out.getvalue()


def load(src,phase,seq,qp,method,exe_sha,input_sha):
    cls,_,w,h,fps,n=SEQS[seq]
    rel=Path(phase)/seq/('Q'+str(qp))/method
    f=src/rel/'result.json'
    data=json.loads(f.read_text(encoding='utf-8'))
    meta=data['identity']
    enc=data['encoder']
    dec=data['decoder']
    bs=src/rel/'full.e3'
    check(meta==dict(sequence=seq,category=cls,width=w,height=h,fps=fps,frames=n,qp=qp,
                     profile=method,binary=exe_sha,input_sha256=input_sha),f'run identity {rel}')
    check(data['verified'] is True and data['stream']==digest(bs) and enc['bytes']==bs.stat().st_size,rel)
    with bs.open('rb') as handle:
        head=handle.read(16)
        check(head==struct.pack('<4s6H',b'E3V1',w,h,fps,n,qp,NAMES.index(method)),rel)
        if phase=='main':
            for i in range(n):
                length=int.from_bytes(handle.read(4),'big')
                check(length>0 and len(handle.read(length))==length,rel)
            check(handle.tell()==enc['bytes'],rel)
    check(data['verified'] and dec['method']==enc['method']==method and enc['qp']==dec['qp']==qp,rel)
    check(n==dec['frames']==enc['frames'] and dec['bytes']==enc['bytes'] and
          enc['fractional_bits']==dec['fractional_bits'] and enc['blocks']==w*h*n*3//32,rel)
    check(abs(enc['rate_kbps']-enc['bytes']*8*fps/1000/n)<1e-7,rel)
    for which,key in [('encode','encoder'),('decode','decoder')]:
        last=(src/rel/(which+'.log')).read_text(encoding='utf-8').strip().splitlines()[-1]
        check(json.loads(last)==data[key],f'log {rel}')
    accounting=''
    allowance=''
    if 'priced_bits' in enc:
        # Four nonnegative floating-point sums, each independently accumulated
        # in the frozen encoder. Charge half a final-binade ulp per addition
        # for each sum, plus 1e-4 bit for log/JSON evaluation.
        accounting=math.fsum([enc['priced_bits'],-enc['local_bits'],-enc['floor_cost'],-enc['transfer_cost']])
        allowance=enc['blocks']*.5*sum(math.ulp(enc[k]) for k in
                    ('priced_bits','local_bits','floor_cost','transfer_cost'))+1e-4
        check(abs(accounting)<=allowance,rel)
        balance=enc['fractional_bits']-enc['priced_bits']
        check(16*n-1e-4<=balance<=17*n+1e-4,rel)
        check(enc['floor_cost']>=-1e-4 and enc['transfer_cost']>=-1e-4 and
              enc['floor_cost']<=enc['shared']*math.log2(1+2**-24)+1e-4 and
              enc['transfer_cost']<=enc['blocks']*math.log2(1+2**-16)+1e-4,rel)
        check(enc['shared']==enc['active']-enc['disclosed'],rel)
    extra=['sse_y','sse_u','sse_v','blocks','active','disclosed','alt','inner','vertices',
           'ideal','alias_bits','fractional_bits','local_bits','floor_cost','transfer_cost','priced_bits',
           'shared','uneven','route1','max_gap','discarded']
    return dict(phase=phase,sequence=seq,cls=cls,method=method,qp=qp,frames=n,fps=fps,width=w,height=h,
                bytes=enc['bytes'],**{k:enc[k] for k in COMP},**{k:enc.get(k,'') for k in extra},
                enc_cpu_s=enc['cpu'],dec_cpu_s=dec['cpu'],file_bits=enc['bytes']*8,headers=16+(4*n if phase=='main' else 0),
                accounting_bits=accounting,sum_round_allowance=allowance,verified=True,source_file=str(rel/'result.json'),source_sha256=digest(f),
                input_sha256=input_sha,binary_sha256=exe_sha,stream_sha256=data['stream'],recon_sha256=data['reconstruction'])


def pairs(phase,anchor,mode_string):
    modes=mode_string.split()
    out=[(m,anchor) for m in modes if m!=anchor]
    if phase=='discovery':
        out+=[('replay','aligned'),('quotient','aligned'),('quotient','replay')]
    if phase=='revision':out+=[('meet','late'),('meet','endpoint')]
    if phase=='main':
        out+=[('fluma','fpair'),('ffreeze','aluma'),('fluma','ffreeze'),('fluma','aluma'),
              ('aluma','ameet')]
        if 'fmeet' in modes:out+=[('fmeet','fpair'),('freplay','ameet'),('fmeet','freplay')]
    return out


def evaluate(points,seq,phase,test,anchor,anchor_phase=None):
    rows=[]
    src=phase if anchor_phase is None else anchor_phase
    meta=dict(phase=phase,test=test,anchor=anchor,sequence=seq,cls=SEQS[seq][0])
    frozen=(test,anchor) in [('replay','aligned'),('collapse','pair'),('freplay','ameet'),('ffreeze','aluma')]
    frozen=frozen or phase=='matched'
    for q in QPS:
        x=points[src,seq,anchor,q]
        y=points[phase,seq,test,q]
        if frozen:
            check(x['recon_sha256']==y['recon_sha256'] and all(x[k]==y[k] for k in COMP[1:]),meta)
        rows.append(dict(**meta,qp=q,anchor_record_status='pass',test_record_status='pass',status='measured',
                         **{'anchor_'+k:x[k] for k in COMP},**{'test_'+k:y[k] for k in COMP},
                         anchor_source=x['source_file'],test_source=y['source_file'],fixed_reconstruction=frozen))
    res=ledger.sequence_result(rows)
    check(res['status'] in ('complete','invalid'),res)
    ratios={}
    for part in ['enc','dec']:
        def cpu(m):
            return sum(points[src if m==anchor else phase,seq,m,q][part+'_cpu_s'] for q in QPS)
        ratios[part+'_ratio']=cpu(test)/cpu(anchor) if phase!='matched' and not anchor_phase else ''
    full=dict(**meta,**res,**ratios)
    by_qp=[dict(**meta,**ledger.qp_result(rows,q)) for q in QPS]
    return full,by_qp,rows


def averages(scores,by_qp):
    def pool(rows):
        valid=[r for r in rows if r['status'] in ('complete','calculated')]
        return dict(n=len(valid),**{name:mean(r[name] for r in valid) if valid else '' for name in BD})
    result=[]
    for phase,test,anchor in sorted({(r['phase'],r['test'],r['anchor']) for r in scores}):
        def chosen(r):
            return (r['phase'],r['test'],r['anchor'])==(phase,test,anchor)
        for group,seqs in [('D',D),('C',C),('CD',D+C)]:
            rows=[r for r in scores if chosen(r) and r['sequence'] in seqs]
            if not rows or (group=='CD' and len(rows)<8):continue
            scopes=[r['sequence'] for r in rows]
            meta=dict(phase=phase,test=test,anchor=anchor,group=group if len(rows)==len(seqs) else group+' subset',
                      scope=' '.join(scopes))
            def ratio(k):
                return mean(r[k] for r in rows) if rows[0][k]!='' else ''
            result.append(dict(**meta,qp='all',**pool(rows),enc_ratio=ratio('enc_ratio'),
                               dec_ratio=ratio('dec_ratio')))
            for q in QPS:
                sub=[r for r in by_qp if chosen(r) and r['qp']==q and r['sequence'] in scopes]
                result.append(dict(**meta,qp=q,**pool(sub),enc_ratio='',dec_ratio=''))
    return result


def analyze(src,videos,partial):
    points={}
    scores=[]
    qps=[]
    pairs_out=[]
    inputs={}
    for phase,(binary,anchor,scope) in catalog().items():
        identity=digest(src/binary)
        for seq,mode_string in scope.items():
            cls,stem,w,h,fps,n=SEQS[seq]
            if partial and not all((src/phase/seq/('Q'+str(q))/m/'result.json').exists()
                                   for q in QPS for m in mode_string.split()):
                continue
            if seq not in inputs:
                inputs[seq]=digest(videos/('class'+cls)/f'{stem}_{w}x{h}_{fps}.yuv',w*h*3*n//2)
            for m in mode_string.split():
                for q in QPS:
                    points[phase,seq,m,q]=load(src,phase,seq,q,m,identity,inputs[seq])
            for m,ref in pairs(phase,anchor,mode_string):
                full,qprows,pairrows=evaluate(points,seq,phase,m,ref)
                scores.append(full)
                qps.extend(qprows)
                pairs_out.extend(pairrows)
    if not partial:check(len(points)==388,'scope')
    for seq in D+C:
        base='revision' if seq in D else 'continuous'
        if not all(('main',seq,'fluma',q) in points and (base,seq,'pair',q) in points for q in QPS):continue
        for m in ('apair','fluma','aluma'):
            full,qr,pr=evaluate(points,seq,'main',m,'pair',base)
            scores.append(full)
            qps.extend(qr)
            pairs_out.extend(pr)
    matched=[]
    for seq in D:
        for prec in (32,40):
            label='marginal'+str(prec)
            path=src/'matched'/seq
            if partial and not all((path/f'Q{q}'/str(prec)/'result.json').is_file() for q in QPS):continue
            for q in QPS:
                f=path/f'Q{q}'/str(prec)/'result.json'
                r=json.loads(f.read_text(encoding='utf-8'))
                target=points['main',seq,'ffreeze',q]
                check(r['original']==target['stream_sha256'] and r['reconstruction']==target['recon_sha256'],f)
                bs=f.with_name('full.mx')
                check(r['verified'] and r['sha256']==digest(bs) and bs.stat().st_size==r['continuous_bytes'],f)
                check(r['binary']==digest(src/'match') and r['qp']==q and r['ac_bits']==prec and r['sequence']==seq,f)
                check(abs(float(r['local_reference'])-target['local_bits'])<.5*math.ulp(target['local_bits'])*target['blocks']+1e-4,f)
                matched.append(r)
                item={k:'' for k in target}
                for k in ('sequence','cls','qp','frames','fps','width','height','sse_y','sse_u','sse_v',
                          'psnr_y_db','psnr_u_db','psnr_v_db','blocks','headers','verified','input_sha256','recon_sha256'):
                    item[k]=target[k]
                item.update(phase='matched',method=label,bytes=r['continuous_bytes'],file_bits=8*r['continuous_bytes'],
                            stream_sha256=r['sha256'],source_file=str(f.relative_to(src)),binary_sha256=r['binary'],
                            source_sha256=digest(f),local_bits=float(r['local_reference']),
                            rate_kbps=8*r['continuous_bytes']*item['fps']/1000/item['frames'])
                points['matched',seq,label,q]=item
            full,qr,pr=evaluate(points,seq,'matched',label,'ffreeze','main')
            scores.append(full);qps.extend(qr);pairs_out.extend(pr)
    if not partial:check(len(points)==420 and len(matched)==32,'finite-law controls')
    rows=averages(scores,qps)
    files={'rd_points':list(points.values()),'sequence_bdrate':scores,
           'qp_bdrate':qps,'summary':rows,'pairing':pairs_out}
    if matched:files["matched"]=matched
    for name,records in files.items():
        print(name,len(records))
    for r in rows:
        if r['qp']=='all' and r['phase']=='main':
            print(r['group'],r['test'],r['anchor'],r['n'],
                  *(round(r[k],5) if r[k]!='' else 'missing' for k in (*BD,'enc_ratio','dec_ratio')))
    return {name+'.csv':text_csv(x) for name,x in files.items()}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--videos',type=Path,default=Path.home()/'videos')
    parser.add_argument('--partial',action='store_true',help='preview only; omit unfinished sequence panels')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    tables=analyze(args.runs,args.videos,args.partial)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,body in tables.items():
        f=args.out/name
        if args.check:
            check(f.read_bytes()==body.encode(),name)
        else:f.write_bytes(body.encode())
