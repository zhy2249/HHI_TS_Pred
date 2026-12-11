#!/usr/bin/env python3
"""Collect sufficient, compact actual-bin counts for a frozen retrained Current panel."""
import argparse,csv,gzip,io,json,os,subprocess
from pathlib import Path
from check_bugfix_anchor import check_log
from ts_grid_fit import native_table
from ts_r20_group_replay import ROOT,build_reader
from ts_r20_results import read_arm,publish,write_csv
from ts_r20_window import sha


def instrument(src):
    outer=src.index('void CABACReader::residual_coding_coef(');fn=src.index('void CABACReader::residual_coding_subblock(')
    end=src.index('\n}\n',fn);head=src[outer:fn];body=src[fn:end]
    k='  cctx.setScanPosLast(tu.lastPos[compID]);';assert head.count(k)==1
    head=head.replace(k,k+'\n  TsR38::observed.begin(tu,compID,cctx);')
    for native,probe in [('m_binDecoder.decodeBin(cctx.sigGroupCtxId())','TsR38::observed.read(m_binDecoder,cctx.sigGroupCtxId(),cctx.maxSubPos(),0)'),
                         ('m_binDecoder.decodeBin(sigCtxId)','TsR38::observed.read(m_binDecoder,sigCtxId,nextSigPos,1)'),
                         ('m_binDecoder.decodeBin(ctxId)','TsR38::observed.read(m_binDecoder,ctxId,nextSigPos,2)')]:
        if body.count(native)!=1:raise ValueError('native coefficient syntax site changed')
        body=body.replace(native,probe)
    return src[:outer]+f'#include "{ROOT}/scripts/ts_r38_probe.h"\n'+head+body+src[end:]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cases',nargs='+',type=Path);p.add_argument('--out',required=True,type=Path)
    p.add_argument('--work',required=True,type=Path);p.add_argument('--build',type=Path,default=ROOT/'build/r20');args=p.parse_args()
    w=args.work.resolve();w.mkdir(parents=True,exist_ok=True);args.out.mkdir(parents=True,exist_ok=True)
    build_reader(instrument((ROOT/'source/Lib/DecoderLib/CABACReader.cpp').read_text()),args.build.resolve(),w);tables=native_table()
    met=[];rows=[]
    for case in args.cases:
        rec,ref=read_arm(case.resolve(),'reference');sig=rec['signature'];base={k:sig[k] for k in ('sequence','start','qp')}
        log,trace=[w/f'{case.name}.{k}' for k in ('log','trace')]
        with log.open('w') as f,trace.open('w') as g:
            subprocess.run([str(w/'DecoderApp'),'-b',str(ref/'stream.bin')],env={k:v for k,v in os.environ.items() if not k.startswith('TS_')},stdout=f,stderr=g,check=True)
        pics,rd=check_log(ref/'encode.log',32,False,False)
        if pics!=check_log(log,32,True,True)[0]:raise ValueError('changed decoded reference')
        hist=[];state=[];price=observed=0;pop=reported=0
        for l in trace.read_text().splitlines():
            f=l.split()
            if f[0]=='R38_H':
                z=list(map(int,f[1:]));hist.append(z);pop+=sum(z[-2:]);price+=sum(int(x)*n for x,n in zip(tables[z[3]],z[-2:]))
            if f[0]=='R38_C':
                poc,c,kind,n,ones,pr,charge=map(int,f[1:]);observed+=charge;reported+=n
                rows.append(dict(**base,poc=poc,component=c,kind=kind,bins=n,ones=ones,sum_p=pr,anchor=charge))
            if f[0]=='R38_V':state.append(' '.join(f[1:]))
        if not hist or price!=observed or pop!=reported:raise ValueError('incomplete native histograms')
        buf=io.StringIO();wr=csv.writer(buf,lineterminator='\n');wr.writerow(['family','extent','depth','index','zero','one']);wr.writerows(hist)
        hp=w/f'{case.name}.csv.gz';binary=gzip.compress(buf.getvalue().encode(),mtime=0)
        if hp.exists() and hp.read_bytes()!=binary:raise ValueError('histogram changed')
        hp.write_bytes(binary);sp=w/f'{case.name}.txt';publish(sp,'\n'.join(state)+'\n')
        lean=subprocess.check_output(['lake','env','lean','--run','CheckSupportExtent.lean',str(sp)],cwd=ROOT/'lean',text=True).strip()
        met.append(dict(**base,case=case.name,stream=sha(ref/'stream.bin'),native_bins=reported,anchor_frac=price,
          picture_bits=sum(int(v[0]) for v in rd.values()),bins_sha=sha(hp),compressed_bytes=len(binary),lean=lean,probe=sha(w/'DecoderApp'),trace=sha(trace)))
    write_csv(args.out/'coverage.csv',rows);publish(args.out/'identity.json',json.dumps(met,indent=2)+'\n')


if __name__=='__main__':main()
