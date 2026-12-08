"""Check the signed PPS code in the native VLC classes and the QP29/30 boundary in real GOP16 streams."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from results import ROOT, pictures, sha
from verify_pps_r8 import MODE, decode, verify_proofs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    parser.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pps_r8_clean')
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists(): raise FileExistsError(args.out)
    args.raw.mkdir(parents=True,exist_ok=False)
    lean=ROOT/'lean'
    axioms=verify_proofs(lean)
    checker=['lake','env','lean','--run','CheckPpsField.lean']
    probe=(args.raw/'pps_field').resolve()
    cmd=['c++','-std=c++17','-O2','-DENABLE_CABAC_DUMP=0','-DENABLE_TRACING=0','-DTARGET_SIMD_X86','-msse4.1',
         *['-I'+str(ROOT/d) for d in ('source/Lib','source/Lib/CommonLib','source/Lib/EncoderLib','source/Lib/DecoderLib','source/Lib/libmd5','thirdparty')],
         ROOT/'scripts/ts_r16/pps_field.cpp','-L'+str((args.build/'lib').resolve()),'-Wl,--start-group',
         '-lEncoderLib','-lDecoderLib','-lCommonLib','-lUtilities','-Wl,--end-group','-o',probe]
    subprocess.run(cmd,check=True)
    codes=subprocess.check_output([probe],text=True).splitlines()
    if {(int(s.split()[1]),int(s.split()[2])) for s in codes}!={(d,i) for d in range(-26,38) for i in range(8)} or len(codes)!=512:
        raise ValueError('incomplete native signed VLC coverage')
    rows=codes.copy()
    with (ROOT/'docs/experiments/results/r16_spatial/incumbent3/rd_points.csv').open() as f:
        source=next(r for r in csv.DictReader(f) if r['sequence']=='BQSquare')
    marker=json.loads((args.runs/source['result']).with_suffix('.done.json').read_text())
    input_file=Path(marker['command'][marker['command'].index('-i')+1])
    if sha(input_file)!=source['input_sha']: raise ValueError('unexpected source')
    cfg=ROOT/'cfg/encoder_randomaccess_nx2_gop16.cfg'
    sequence=ROOT/'cfg/per-sequence/BQSquare.cfg'
    legacy=args.runs/'release_v7'
    observer=args.runs/'pps_r8_diag/DecoderApp'
    sources=[]
    for q in (29,30):
        parent=17 if q==29 else 11
        selected='r8_minimax' if parent==17 else 'r8_reject_sparse_max'
        encodings={}
        for mode in (MODE,'r8_minimax','r8_reject_sparse_max'):
            directory=args.runs/'release_v9' if mode==MODE else legacy
            stem=args.raw/f'BQSquare_GOP16_QP{q}_{mode}'
            stream=stem.with_suffix('.bin').resolve()
            enc=stem.with_suffix('.encode.log')
            dec=stem.with_suffix('.decode.log')
            cmd=[(directory/'EncoderApp').resolve(),'-c',cfg,'-c',sequence,'-i',input_file,'-q',str(q),
                 '-f','2','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o','','-b',stream]
            with enc.open('x') as f:
                subprocess.run(cmd,env={**os.environ,'TS_FIXED_PREDICTOR':mode},cwd=ROOT/'scripts/HHI测试cfg/RAeu',
                               stdout=f,stderr=subprocess.STDOUT,check=True)
            log=enc.read_text()
            if f'TS_FIXED_PREDICTOR={mode};' not in log: raise ValueError('wrong boundary encoder')
            expected=pictures(log,2,False)
            obs=mode==MODE
            lines=decode(observer if obs else directory/'DecoderApp',stream,mode,dec,expected,observe=obs)
            entry=dict(mode=mode,stream_sha256=sha(stream),encode_log_sha256=sha(enc),decode_log_sha256=sha(dec),
                       encoder_sha256=sha(directory/'EncoderApp'),decoder_sha256=sha(observer if obs else directory/'DecoderApp'),
                       matched_pictures=2,command=list(map(str,cmd)))
            if obs:
                tus=[int(s.split()[1]) for s in lines if s.startswith('@R16PPSTU ')]
                sampled={int(s.split()[2]) for s in lines if s.startswith('@R16PPSCASE ')}
                if not tus or set(tus)!={q-24} or sampled!={parent}: raise ValueError('GOP16 did not exercise the expected signed PPS')
                rows.append(f'stream {q} 16 0 12 {tus[0]} {parent}')
                cross=stem.with_suffix('.parent.log')
                decode(legacy/'DecoderApp',stream,selected,cross,expected)
                entry.update(actual_pps_delta=tus[0],native_parent=parent,ts_tus=len(tus),parent_decode_log_sha256=sha(cross))
            encodings[mode]=entry
        if encodings[selected]['stream_sha256']!=encodings[MODE]['stream_sha256']:
            raise ValueError(f'GOP16 candidate did not match selected native parent at QP{q}')
        other='r8_reject_sparse_max' if parent==17 else 'r8_minimax'
        sources.append(dict(nominal_qp=q,matched_parent=selected,other_parent_differs=encodings[other]['stream_sha256']!=encodings[MODE]['stream_sha256'],
                            encodings=list(encodings.values())))
    transcript=args.raw/'transcript.txt'
    transcript.write_text('\n'.join(rows)+'\n')
    with transcript.open() as f:checked=subprocess.check_output(checker,stdin=f,cwd=lean,text=True).strip()
    if checked!='PASS native_codes=512 native_streams=2':raise ValueError(checked)
    wrong=rows[-1].split()
    wrong[-1]='17'
    broken=subprocess.run(checker,cwd=lean,input=' '.join(wrong)+'\n',capture_output=True,text=True)
    if broken.returncode==0 or 'native PPS or profile differs' not in broken.stdout+broken.stderr:
        raise ValueError('nominal-QP selector incorrectly passed at GOP16 QP30')
    report=dict(checked=checked,axioms=axioms,streams=sources,corrupted_nominal_qp_parent='rejected',
                config_sha256=sha(cfg),sequence_config_sha256=sha(sequence),input_sha256=sha(input_file),
                probe_sha256=sha(probe),transcript_sha256=sha(transcript))
    with args.out.open('x') as f:json.dump(report,f,indent=2,ensure_ascii=False);f.write('\n')
    print(checked)


if __name__=='__main__':
    main()
