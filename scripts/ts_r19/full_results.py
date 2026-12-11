"""Validate native logs and refresh the full-frame R19 BD-rate workbook."""
import argparse
from collections import Counter
import csv
import fcntl
import json
from pathlib import Path
import re
from statistics import mean
from tempfile import TemporaryDirectory
import zipfile

from ts_r19.full import FRAMES, QPS, ROOT, ROLES, ROUND, digest, write_json
from batch_test import _parse_encoder_summary
from check_bugfix_anchor import FRAME, MD5
from pss_report_workbook import COLS, FIELDS, data_rows, put, recalculate_on_open, write_summary
from ts_results_ledger import BD, qp_result, sequence_result
import xlsm_table_fill as xl

METRICS=('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
TIME=re.compile(r'Total Time:\s*([\d.]+) sec\.')
ACTIVE='TS R19 version=owner-lattice-v1 mask=5 compiled=5 role=apply stats=0 syntax=current signal-bits=0'


def hashes(text,frames,decodes):
    expected={}
    decoded=Counter()
    for line in text.splitlines():
        if not line.startswith('POC'):continue
        f,h=FRAME.search(line),MD5.search(line)
        if not f or not h:raise ValueError('incomplete POC/hash line')
        poc=int(f[1])
        if h[2]:
            if expected.get(poc)!=h[1]:raise ValueError('decoder picture differs')
            decoded[poc]+=1
        else:
            if poc in expected:raise ValueError('repeated encoder POC')
            expected[poc]=h[1]
    if (set(expected)!=set(range(frames)) or set(decoded)!=set(expected) or
            set(decoded.values())!={decodes}):
        raise ValueError('wrong picture count or decoder repetition count')


def from_native(role,seq,q,enc,dec,stream,repeats):
    e=enc.read_text(encoding='utf-8',errors='replace')
    separate=enc!=dec
    d=dec.read_text(encoding='utf-8',errors='replace') if separate else ''
    text=e+'\n'+d
    if ('EXPERIMENT: TS_FIXED_PREDICTOR=current; syntax=experimental-v1' not in e or
            (ACTIVE in e)!=(role=='R19') or '(ERROR)' in text or 'MISMATCH' in text.upper()):
        raise ValueError('incorrect executable role or decode failure')
    frames=FRAMES[seq]
    hashes(text,frames,repeats)
    rd=_parse_encoder_summary(e)
    times=list(map(float,TIME.findall(text)))
    if rd.get('encoded_frames')!=frames or len(times)!=1+repeats or min(times)<=0 or stream.stat().st_size<=0:
        raise ValueError('incomplete native RD or timing result')
    return dict(role=role,sequence=seq,qp=q,frames=frames,status='measured',rate_kbps=rd['kbps'],
                psnr_y_db=rd['ypsnr'],psnr_u_db=rd['upsnr'],psnr_v_db=rd['vpsnr'],
                enc_cpu_s=times[0],dec_cpu_s=mean(times[1:]),decodes=repeats,
                bytes=stream.stat().st_size,stream_sha256=digest(stream),
                encoder_log=str(enc),decoder_log=str(dec),encoder_log_sha256=digest(enc),
                decoder_log_sha256=digest(dec))


def chart_rows(path):
    result={}
    if path.is_file():
        with path.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.reader(f):
                key=row[0].strip().replace('.*.','.ecm.') if row else ''
                if not re.fullmatch(r'\w+\.Q\d+\.ecm\.lb',key):continue
                if key in result:raise ValueError('duplicate station chart key')
                result[key]=row
    return result


def collect(out,plan):
    records={}
    for role in ROLES:
        folder=out/role
        pss=plan['backend']=='pss'
        aj=chart_rows(folder/'AJ2017_2.csv') if pss else {}
        lane='LBeu1' if role=='Current' else 'LBeu2'
        for seq,frames in FRAMES.items():
            for q in QPS:
                key=role,seq,q
                row=dict(role=role,sequence=seq,qp=q,frames=frames,status='missing')
                records[key]=row
                try:
                    if pss:
                        source=aj.get(f'{seq}.Q{q}.ecm.lb',[])
                        if len(source)<10 or not source[9].strip():continue
                        if source[9].strip().lower()!='pass':raise ValueError(source[9])
                        stem=folder/lane/f'{seq}_{q}'
                        enc=dec=stem.with_suffix('.log')
                        copies=10
                    else:
                        stem=folder/'current'/f'LBeu_{seq}'/f'LBeu_{seq}_QP{q}'
                        marker=stem.with_suffix('.done.json')
                        if not marker.is_file():continue
                        done=json.loads(marker.read_text(encoding='utf-8'))
                        if any(done['result'].get(k)!=v for k,v in
                               dict(sequence=seq,qp=q,frames=frames,encoded_frames=frames,status='ok',
                                    decode_status='ok',error_info='pass').items()):
                            raise ValueError('invalid completion receipt')
                        enc,dec=stem.with_suffix('.encode.log'),stem.with_suffix('.decode.log')
                        copies=1
                    verified=from_native(role,seq,q,enc,dec,stem.with_suffix('.bin'),copies)
                    if pss:
                        for i,metric in enumerate(METRICS,1):
                            if abs(float(source[i])-verified[metric])>0.0051:
                                raise ValueError('station chart and native RD differ')
                    records[key]=verified
                except (OSError,ValueError,KeyError) as err:
                    row.update(status='failed',reason=str(err))
    return records


def paired(records):
    curves=[];per_qp=[]
    for seq in FRAMES:
        inputs=[]
        for q in QPS:
            a=records['Current',seq,q];b=records['R19',seq,q]
            status='measured' if a['status']==b['status']=='measured' else 'missing'
            r=dict(qp=q,status=status,anchor_record_status='pass' if a['status']=='measured' else a['status'],
                   test_record_status='pass' if b['status']=='measured' else b['status'])
            for name,side in [('anchor',a),('test',b)]:
                for k in METRICS:r[f'{name}_{k}']=side.get(k)
            inputs.append(r)
        item=dict(sequence=seq,**sequence_result(inputs))
        if item['status']=='complete':
            for k in ('enc_cpu_s','dec_cpu_s'):
                item[k+'_ratio_pct']=100*sum(records['R19',seq,q][k] for q in QPS)/sum(records['Current',seq,q][k] for q in QPS)
        curves.append(item)
        per_qp.extend(dict(sequence=seq,**qp_result(inputs,q)) for q in QPS)
    if all(r['status']=='complete' for r in curves):
        average=dict(sequence='CE mean',status='complete',**{k:mean(r[k] for r in curves) for k in BD})
        for k in ('enc_cpu_s','dec_cpu_s'):
            average[k+'_ratio_pct']=100*sum(r[k] for (m,_,_),r in records.items() if m=='R19')/sum(r[k] for (m,_,_),r in records.items() if m=='Current')
        curves.append(average)
    return curves,per_qp


def matrix(rows):
    header=list(dict.fromkeys(k for r in rows for k in r))
    return [header,*[[r.get(k) for k in header] for r in rows]]


def workbook(template,out,records,role):
    with zipfile.ZipFile(template) as src,zipfile.ZipFile(out,'w') as dst:
        strings=xl._load_shared_strings(src)
        changed={'xl/workbook.xml':recalculate_on_open(src.read('xl/workbook.xml'))}
        for sheet,side in [('Reference','Current'),('Test',role)]:
            name=xl._get_sheet_xml_by_name(src,sheet)
            xml=xl._read_xml(src,name)
            lookup,header=data_rows(xml,strings)
            expected={f'{s}.Q{q}.ecm.lb' for s in FRAMES for q in QPS}
            if not expected<=lookup.keys():raise ValueError(f'{sheet}: incomplete JVET template')
            for col,title in zip(COLS[1:],FIELDS[1:]):put(header,col,title)
            for key,row in lookup.items():
                for col in COLS[1:]:put(row,col,None)
                if key not in expected:continue
                seq,suffix,_,_=key.split('.')
                point=records[side,seq,int(suffix[1:])]
                if point['status']=='measured':
                    values=[point[k] for k in (*METRICS,'enc_cpu_s','dec_cpu_s')]
                    for col,v in zip('BCDEFG',values):put(row,col,v)
                    put(row,'J','pass')
                elif point['status']=='failed':
                    put(row,'J','fail')
            changed[name]=xl._write_xml_bytes(xml)
        for item in src.infolist():
            dst.writestr(item,changed.get(item.filename,src.read(item.filename)))


def summarize(run,template_path):
    plan=json.loads((run/'run.json').read_text(encoding='utf-8'))
    if plan['round']!=ROUND or plan['mask']!=5 or set(plan['qps'])!=set(QPS):
        raise ValueError('unexpected run identity')
    records=collect(run,plan)
    curves,qp=paired(records)
    counts=Counter(r['status'] for r in records.values())
    status=dict(complete=counts['measured']==56 and len(curves)==8,counts=dict(counts),
                plan_sha256=digest(run/'run.json'),scope='full per-sequence frames, independently integrated Y/U/V, CE equal sequence mean')
    target=run/'reports'
    target.mkdir(exist_ok=True)
    candidate_templates=[ROOT/'scripts/JVET-hhi.xlsm',ROOT/'scripts/HHI测试cfg/JVET-hhi.xlsm']
    template=template_path or next((f for f in candidate_templates if f.is_file()),None)
    if template is None:raise ValueError('provide the project JVET-hhi.xlsm using --template')
    with TemporaryDirectory(dir=target) as scratch:
        stage=Path(scratch)
        tables={'原始测点':matrix(list(records.values())),'逐序列':matrix(curves),'逐QP替换':matrix(qp)}
        write_summary(stage/'汇总.xlsx',tables)
        for name,sheet in zip(('points','bdrate','qp_bdrate'),tables.values()):
            with (stage/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:csv.writer(f).writerows(sheet)
        for role in ROLES:workbook(template,stage/f'{role}.xlsm',records,role)
        for f in stage.iterdir():f.replace(target/f.name)
    write_json(target/'coverage.json',status)
    print(status)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT.parent.parent/'zhy'/ROUND)
    p.add_argument('--template',type=Path)
    p.add_argument('--if-complete',action='store_true',help='refresh after the final PSS chart entry')
    args=p.parse_args(argv)
    run=args.out.resolve()
    if args.if_complete:
        for role in ROLES:
            rows=chart_rows(run/role/'AJ2017_2.csv')
            if any(len(row:=rows.get(f'{s}.Q{q}.ecm.lb',[]))<10 or row[9].strip().lower()!='pass'
                   for s in FRAMES for q in QPS):
                return
    with (run/'.r19-report.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        summarize(run,args.template)
