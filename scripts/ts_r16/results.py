"""Audit the frozen local R16 panels. Read only the explicitly catalogued jobs."""
import argparse
import csv
import hashlib
import json
import re
import shlex
import statistics
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from batch_test import _observation_identity, _parse_encoder_summary, _r17_startup_matches
from check_bugfix_anchor import FRAME, MD5, RD
from ts_predictor_naming import directory_name, R16_MODE_NUMBERS, R16_REVISION
from ts_predictor_naming import R17_MODE_NUMBERS, r17_revision
from ts_results_ledger import BD, QPS, qp_result, sequence_result

# (method, run subdirectory, preserved binary directory relative to the run root)
PANELS = {
    'prefix3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median','dev/r16','release_v1'),
        ('r16_axial','dev/r16','release_v1'), ('r16_rank2','dev/rank2','release_v2'),
        ('r8_complete_sparse_max','dev/r8control','release_v2'),
        ('r16_median_syntax','dev/controls','release_v3'), ('r16_median_quant','dev/controls','release_v3'),
        ('r16_median_y','dev/components','release_v4'), ('r16_median_uv','dev/components','release_v4'))),
    'transfer3': (3, ('BasketballDrill','KristenAndSara'), (
        ('current','transfer','release_v1'), ('r16_median','transfer','release_v1'))),
    'dev_cu3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median','dev/r16','release_v1'),
        ('r16_median_inter','dev/cu','release_v5'), ('r16_median_intra','dev/cu','release_v5'))),
    'transfer_cu3': (3, ('BasketballDrill','KristenAndSara'), (
        ('current','transfer','release_v1'), ('r16_median','transfer','release_v1'),
        ('r16_median_inter','transfer_cu','release_v5'), ('r16_median_intra','transfer_cu','release_v5'))),
    'dev_ibc3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median','dev/r16','release_v1'),
        ('r16_median_ibc','dev/ibc','release_v6'), ('r16_median_nonibc','dev/ibc','release_v6'))),
    'transfer_ibc3': (3, ('BasketballDrill','KristenAndSara'), (
        ('current','transfer','release_v1'), ('r16_median','transfer','release_v1'),
        ('r16_median_ibc','transfer_ibc','release_v6'), ('r16_median_nonibc','transfer_ibc','release_v6'))),
    'transfer_components3': (3, ('BasketballDrill','KristenAndSara'), (
        ('current','transfer','release_v1'),('r16_median','transfer','release_v1'),
        ('r16_median_y','transfer_components','release_v4'),('r16_median_uv','transfer_components','release_v4'))),
    'dev_pps3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median_pps32','dev/pps','release_v7'))),
    'incumbent3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median','dev/r16','release_v1'),
        ('r8_complete_sparse_max','dev/r8control','release_v2'), ('r8_minimax','dev/incumbent','release_v7'))),
    'sparse_minimax3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'),
        ('r8_raw_sparse_max','dev/sparse_controls','release_v7'), ('r8_raw_sparse_min','dev/sparse_controls','release_v7'),
        ('r8_minimax','dev/incumbent','release_v7'), ('r16_minimax_sparse_min','dev/sparse_minimax','release_v8'))),
    'independent_sparse9': (9, ('RaceHorsesC','Johnny'), (
        ('current','independent_pps','release_v7'), ('r8_minimax','independent_sparse','release_v8'),
        ('r16_minimax_sparse_min','independent_sparse','release_v8'))),
    'dev_pps_r8_3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r8_minimax','dev/incumbent','release_v7'),
        ('r8_reject_sparse_max','dev/pps_r8','release_v9'), ('r16_pps_minimax_reject','dev/pps_r8','release_v9'))),
    'pair_exact3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_pps_minimax_reject','dev/pps_r8','release_v9'),
        ('r16_pps_minimax_reject_exact','dev/pps_r8_exact','release_pair_v10'))),
    'pair_exact_race150': (150, ('RaceHorses',), (
        ('current','lb150/current','release_v1'), ('r16_pps_minimax_reject','pps_r8_race/candidate','release_v9'),
        ('r16_pps_minimax_reject_exact','pps_r8_race/exact','release_pair_v10'))),
    'independent_pps9': (9, ('RaceHorsesC','Johnny'), (
        ('current','independent_pps','release_v7'), ('r16_median_pps32','independent_pps','release_v7'))),
    'held_cf2_9': (9, ('PartyScene','FourPeople'), (
        ('current','held_cf2/parents','release_v7'), ('r8_minimax','held_cf2/parents','release_v7'),
        ('current_cf2','held_cf2/new','release_cf2_v11'), ('r8_minimax_cf2','held_cf2/new','release_cf2_v11'))),
    'dev_cf2_3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r8_minimax','dev/incumbent','release_v7'),
        ('current_cf2','dev/cf2','release_cf2_v11'), ('r8_minimax_cf2','dev/cf2','release_cf2_v11'))),
    'dev_suffix_cf2_3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r8_minimax','dev/incumbent','release_v7'),
        ('current_suffix_cf2','dev/suffix_cf2','release_suffix_v12'),
        ('r8_minimax_suffix_cf2','dev/suffix_cf2','release_suffix_v12'))),
    'extra3': (3, ('BasketballPass','BQSquare'), (
        ('current','dev/current','anchor'), ('r16_median','dev/r16','release_v1'),
        ('current_extra','dev/level_apply','level_apply_binary'),('median_extra','dev/level_apply','level_apply_binary'))),
    'bubbles250': (250, ('BlowingBubbles',), (
        ('current','bubbles250/current','release_v1'), ('r16_median','bubbles250/r16','release_v1'))),
    'pps12_bubbles250': (250, ('BlowingBubbles',), (
        ('current','bubbles250/current','release_v1'), ('r16_median','bubbles250/r16','release_v1'),
        ('r16_median_pps32','pps12_full/bubbles','release_v7'))),
    'lb150': (150, ('RaceHorses',), (
        ('current','lb150/current','release_v1'), ('r16_median','lb150/r16','release_v1'))),
    'pps_r8_race150': (150, ('RaceHorses',), (
        ('current','lb150/current','release_v1'), ('r8_minimax','pps_r8_race/incumbent','release_v8'),
        ('r16_pps_minimax_reject','pps_r8_race/candidate','release_v9')))
}
FULL_SEQUENCES = {'lb150':('RaceHorses',150),'bubbles250':('BlowingBubbles',250)}
WHOLE_PANELS = {**FULL_SEQUENCES, 'pps12_bubbles250':('BlowingBubbles',250), 'pps_r8_race150':('RaceHorses',150), 'pair_exact_race150':('RaceHorses',150)}
EXTRA_RUNTIME = {'current_cf2':'current', 'r8_minimax_cf2':'r8_minimax', 'current_extra':'current', 'median_extra':'r16_median',
                 'current_suffix_cf2':'current','r8_minimax_suffix_cf2':'r8_minimax',
                 'r16_pps_minimax_reject_exact':'r16_pps_minimax_reject'}
CF2_PANELS = {'dev_cf2_3':'cf2','held_cf2_9':'cf2','dev_suffix_cf2_3':'suffix_cf2'}
ARCHIVE_SHA = '416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408'

@lru_cache(None)
def sha(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for b in iter(lambda: f.read(1<<20), b''):
            h.update(b)
    return h.hexdigest()

def pictures(text, n, decoder):
    found = {}
    for line in text.splitlines():
        if not line.startswith('POC'):
            continue
        frame, digest = FRAME.search(line), MD5.search(line)
        if not frame or not digest or decoder != bool(digest[2]):
            raise ValueError(f'invalid picture {line}')
        poc = int(frame[1])
        if poc in found:
            raise ValueError(f'duplicate POC {poc}')
        found[poc] = (frame[2], digest[1])
    if set(found) != set(range(n)):
        raise ValueError(f'incomplete POCs {sorted(found)}')
    return found

def seconds(text):
    return float(re.search(r'Total Time:\s*([0-9.]+) sec\.', text)[1])

def batch_fingerprint(mode, src, cfgs, qp, frames, encoder, decoder, bindir, frame_skip=None):
    # Frozen executable copies preserve the original size and nanosecond timestamp,
    # including the v1 jobs that ran from the build tree before the freeze.
    def identity(original, preserved):
        stat = preserved.stat()
        return [str(original), stat.st_size, stat.st_mtime_ns]

    spec = dict(encoder=identity(encoder, bindir/'EncoderApp'), decoder=identity(decoder, bindir/'DecoderApp'),
                input=identity(src, src), cfgs=[(str(c), c.read_text()) for c in cfgs],
                qp=qp, frames=frames, extra=['--PrintHexPSNR=1', '--SEIDecodedPictureHash=1'],
                rate_shadow='0', rate_rdoq_shadow='0', observation_env=_observation_identity(mode),
                decode=True, decoder_args=['-dph','1'], fixed_predictor=mode, no_recon=True)
    if frame_skip is not None:
        spec['extra'].append(f'--FrameSkip={frame_skip}')
    if mode in R17_MODE_NUMBERS:
        spec.update(r17_revision=r17_revision(mode), encoder_sha256=sha(bindir/'EncoderApp'),
                    decoder_sha256=sha(bindir/'DecoderApp'))
    if mode in R16_MODE_NUMBERS:
        spec.update(r16_revision=R16_REVISION, encoder_sha256=sha(bindir/'EncoderApp'),
                    decoder_sha256=sha(bindir/'DecoderApp'))
    if mode.startswith('r8_'):
        spec.update(r8_stats='0', r8_trace='0')
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()

def collect(root, phase, frames, seq, mode, folder, build, qp, anchor_bins, binaries, files, frame_skip=None):
    runtime = EXTRA_RUNTIME.get(mode, mode)
    sub = Path(folder)/directory_name(runtime)/f'LBeu_{seq}'
    stem = root/sub/f'LBeu_{seq}_QP{qp}'
    marker = stem.with_suffix('.done.json')
    row = dict(phase=phase,mode=mode,sequence=seq,qp=qp,frames=frames,result=str(sub/stem.name))
    if not marker.exists():
        return dict(row,status='unfinished')
    mark = json.loads(marker.read_text())
    result = mark['result']
    expected = dict(status='ok', encode_status='ok', decode_status='ok', returncode=0,
                    encode_returncode=0, decode_returncode=0, sequence=seq, fixed_predictor=runtime,
                    qp=qp, frames=frames, encoded_frames=frames, error_info='pass')
    if any(result.get(k) != v for k, v in expected.items()):
        raise ValueError(f'invalid completion marker {marker}')
    command = mark['command']
    if frame_skip is not None and command[command.index('-f')+2:] != [
            '--PrintHexPSNR=1','--SEIDecodedPictureHash=1',f'--FrameSkip={frame_skip}','-o','']:
        raise ValueError(f'wrong interval or argument order {marker}')
    if command[command.index('-q')+1] != str(qp) or command[command.index('-f')+1] != str(frames):
        raise ValueError(f'wrong parameters {marker}')
    src = Path(command[command.index('-i')+1])
    cfgs = [Path(command[i+1]) for i,v in enumerate(command) if v == '-c']
    if cfgs[-1].stem != seq or Path(command[command.index('-b')+1]) != stem.with_suffix('.bin'):
        raise ValueError(f'wrong sequence/output {marker}')
    enc, dec = [stem.with_suffix(f'.{kind}.log') for kind in ('encode','decode')]
    et, dt = enc.read_text(), dec.read_text()
    for text in (et,dt):
        if f'EXPERIMENT: TS_FIXED_PREDICTOR={runtime}; syntax=experimental-v1' not in text or 'RETURNCODE: 0' not in text:
            raise ValueError(f'mode or exit status {stem}')
        if runtime in R16_MODE_NUMBERS and f'TS R16 revision=spatial-support-v1; public={R16_MODE_NUMBERS[runtime]};' not in text:
            raise ValueError(f'R16 revision {stem}')
        if not _r17_startup_matches(text,runtime):
            raise ValueError(f'R17 revision or experimental role {stem}')
    if mode=='r16_pps_minimax_reject_exact' and any('TS R8 pair-exact=1; parents=11,17;' not in t for t in (et,dt)):
        raise ValueError(f'missing compiled exact R8 evaluation {stem}')
    cf2_banner = 'TS R16 RDOQ-CF2=1; profiles=current,r8_minimax; mode-bits=0'
    if mode in ('current_cf2','r8_minimax_cf2') and (cf2_banner not in et or cf2_banner in dt):
        raise ValueError(f'wrong encoder-only budget mode {stem}')
    if mode in ('current_suffix_cf2','r8_minimax_suffix_cf2'):
        banner='TS R16 RDOQ-SUFFIX-CF2=1; profiles=current,r8_minimax; mode-bits=0'
        if banner not in et or banner in dt or cf2_banner in et or cf2_banner in dt:
            raise ValueError(f'wrong independent suffix-price intervention {stem}')
    if mode in ('current_extra','median_extra') and f'TS R16 extra-level=apply-v1; syntax={runtime}; mode-bits=0' not in et:
        raise ValueError(f'wrong extended candidate binary {enc}')
    if pictures(et,frames,False) != pictures(dt,frames,True):
        raise ValueError(f'signed reconstruction hashes differ {stem}')
    rd = _parse_encoder_summary(et)
    stream = stem.with_suffix('.bin')
    if rd.get('encoded_frames') != frames or stream.stat().st_size != mark['bitstream_bytes']:
        raise ValueError(f'frame/byte count mismatch {stem}')
    bindir = anchor_bins if build == 'anchor' else binaries/build
    decoder_command = shlex.split(dt.splitlines()[1])
    if decoder_command[1:] != ['-b',str(stream),'-dph','1','-o','']:
        raise ValueError(f'unexpected decoder command {dec}')
    fingerprint = batch_fingerprint(runtime, src, cfgs, qp, frames, command[0], decoder_command[0], bindir, frame_skip)
    if fingerprint != mark['fingerprint']:
        raise ValueError(f'frozen binary/configuration identity mismatch {marker}')
    for path in [src,*cfgs,bindir/'EncoderApp',bindir/'DecoderApp']:
        files[str(path)] = sha(path)
    return dict(row,status='measured', rate_kbps=rd['kbps'],psnr_y_db=rd['ypsnr'],psnr_u_db=rd['upsnr'],
                psnr_v_db=rd['vpsnr'],enc_cpu_s=seconds(et),dec_cpu_s=seconds(dt),enc_elapsed_s=rd['reported_seconds'],
                input_sha=sha(src),cfg_sha=' '.join(sha(x) for x in cfgs),encoder_sha=sha(bindir/'EncoderApp'),
                decoder_sha=sha(bindir/'DecoderApp'),stream_bytes=stream.stat().st_size,stream_sha=sha(stream),
                encode_log_sha=sha(enc),decode_log_sha=sha(dec),resume_fingerprint=mark['fingerprint'],md5_pocs=frames,
                enc_vm_peak_kb=result['enc_vmpeak_kb'],dec_vm_peak_kb=result['dec_vmpeak_kb'])

def matched(anchor,test):
    row = dict(qp=test['qp'],status=test['status'] if test['status']=='measured' else 'missing',
               anchor_record_status='pass' if anchor['status']=='measured' else 'missing',
               test_record_status='pass' if test['status']=='measured' else 'missing')
    for label,p in [('anchor',anchor),('test',test)]:
        for metric in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
            row[f'{label}_{metric}'] = p.get(metric)
    if anchor['status'] == test['status'] == 'measured' and any(anchor[k] != test[k] for k in ('input_sha','cfg_sha','frames')):
        raise ValueError('mismatched input or configuration')
    return row

def write_csv(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def picture_rd(path):
    rows = []
    for line in path.read_text().splitlines():
        if not line.startswith('POC'):
            continue
        frame, rd = FRAME.search(line), RD.search(line)
        if not frame or not rd or int(frame[1]) != len(rows):
            raise ValueError(f'missing or unordered low-delay picture RD in {path}')
        rows.append(rd.groups())
    return rows


def paired_picture_identity(runs, points, sequences, frames, methods):
    rows = []
    for seq in sorted(sequences):
        for qp in QPS:
            original, sparse = [points[method, seq, qp] for method in methods]
            stems = [runs / point['result'] for point in (original, sparse)]
            logs = [stem.with_suffix('.encode.log') for stem in stems]
            hashes = [pictures(log.read_text(), frames, False) for log in logs]
            left, right = [picture_rd(log) for log in logs]
            if len(left) != frames or len(right) != frames:
                raise ValueError(f'incomplete picture RD for {seq} QP{qp}')
            rows.append(dict(
                sequence=seq, qp=qp,
                original_stream_bytes=original['stream_bytes'], sparse_stream_bytes=sparse['stream_bytes'],
                identical_stream=stems[0].with_suffix('.bin').read_bytes() == stems[1].with_suffix('.bin').read_bytes(),
                identical_reconstructed_pictures=sum(hashes[0][i] == hashes[1][i] for i in range(frames)),
                identical_picture_bit_counts=sum(a[0] == b[0] for a,b in zip(left, right)),
                identical_picture_hex_psnr=sum(a[1:] == b[1:] for a,b in zip(left, right)),
                same_reported_rd=all(original[k] == sparse[k] for k in ('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'))))
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('phase', choices=PANELS)
    ap.add_argument('--runs',type=Path,default=ROOT/'runs/ts_amp')
    ap.add_argument('--binaries',type=Path,default=ROOT/'runs/ts_amp')
    ap.add_argument('--anchor-bins',type=Path,default=ROOT.parent/'HHI_TS_pred/build/anchor-sync-20261201/ts/bin')
    ap.add_argument('--archive',type=Path,default=ROOT.parent/'HHI_baseline_fixed_2/experiments/anchors/anchor_bugfix_20261201/anchor_bugfix_20261201.csv')
    ap.add_argument('--out',type=Path,required=True,help='new or separate derived results directory')
    ap.add_argument('--partial', action='store_true', help='permit visibly incomplete interim output')
    args=ap.parse_args()
    frames,seqs,methods=PANELS[args.phase]
    files, points, curves, qps, groups = {}, {}, [], [], []
    for mode, folder, build in methods:
        for seq in seqs:
            for qp in QPS:
                points[mode,seq,qp]=collect(args.runs.resolve(),args.phase,frames,seq,mode,folder,build,qp,args.anchor_bins.resolve(),args.binaries.resolve(),files)
    missing = [key for key, point in points.items() if point['status'] != 'measured']
    if missing and not args.partial:
        raise SystemExit(f'waiting for {len(missing)} points, first {missing[0]}')
    comparisons=[('current',mode) for mode,_,_ in methods if mode!='current']
    if args.phase=='prefix3':
        comparisons += [('r16_median',m) for m in ('r16_axial','r16_rank2','r16_median_syntax','r16_median_quant','r8_complete_sparse_max','r16_median_y','r16_median_uv')]
        comparisons += [('r16_median_syntax','r16_median_quant'),
                        ('r16_median_syntax','r16_median'), ('r16_median_quant','r16_median')]
    if args.phase=='transfer_components3':
        comparisons += [('r16_median','r16_median_y'),('r16_median','r16_median_uv')]
    if args.phase=='incumbent3':
        comparisons += [('r8_minimax','r16_median'),('r8_complete_sparse_max','r8_minimax')]
    if args.phase=='sparse_minimax3':
        comparisons += [('r8_raw_sparse_max','r8_raw_sparse_min'), ('r8_raw_sparse_max','r8_minimax'),
                        ('r8_raw_sparse_min','r16_minimax_sparse_min'), ('r8_minimax','r16_minimax_sparse_min')]
    if args.phase=='independent_sparse9':
        comparisons.append(('r8_minimax','r16_minimax_sparse_min'))
    if args.phase=='pps12_bubbles250':
        comparisons.append(('r16_median','r16_median_pps32'))
    if args.phase=='pps_r8_race150':
        comparisons.append(('r8_minimax','r16_pps_minimax_reject'))
    if args.phase in ('pair_exact3', 'pair_exact_race150'):
        comparisons.append(('r16_pps_minimax_reject', 'r16_pps_minimax_reject_exact'))
    if args.phase=='dev_pps_r8_3':
        comparisons += [('r8_minimax','r16_pps_minimax_reject'),('r8_reject_sparse_max','r16_pps_minimax_reject')]
    if args.phase in ('dev_cu3','transfer_cu3'):
        comparisons += [('r16_median','r16_median_inter'),('r16_median','r16_median_intra'),
                        ('r16_median_inter','r16_median_intra')]
    if args.phase in ('dev_ibc3','transfer_ibc3'):
        comparisons += [('r16_median_ibc','r16_median'), ('r16_median_nonibc','r16_median'),
                        ('r16_median_ibc','r16_median_nonibc')]
    if args.phase in CF2_PANELS:
        variant=CF2_PANELS[args.phase]
        comparisons += [('r8_minimax','r8_minimax_'+variant),('current_'+variant,'r8_minimax_'+variant),
                        ('r8_minimax','current_'+variant)]
    if args.phase=='extra3':
        comparisons += [('r16_median','median_extra'), ('current_extra','median_extra')]
    for amode,tmode in comparisons:
        summary=[]
        for seq in seqs:
            head=dict(phase=args.phase,sequence=seq,anchor=amode,test=tmode)
            pair=[(points[amode,seq,q],points[tmode,seq,q]) for q in QPS]
            rows=[matched(a,t) for a,t in pair]
            curve=sequence_result(rows)
            if curve['status']=='complete':
                for name in ('enc_cpu_s','dec_cpu_s','enc_elapsed_s'):
                    curve[f'{name}_ratio_pct']=100*sum(t[name] for a,t in pair)/sum(a[name] for a,t in pair)
            curves.append(dict(head,**curve))
            summary.append(curve)
            qps.extend(dict(head,**qp_result(rows, qp)) for qp in QPS)
        valid=[c for c in summary if c['status']=='complete']
        g=dict(phase=args.phase,anchor=amode,test=tmode,sequences=len(seqs),complete=len(valid))
        if len(valid)==len(seqs):
            g.update({k:statistics.mean(c[k] for c in valid) for k in BD})
            for key in ('enc_cpu_s','dec_cpu_s','enc_elapsed_s'):
                g[f'{key}_ratio_pct']=100*sum(points[tmode,s,q][key] for s in seqs for q in QPS)/sum(points[amode,s,q][key] for s in seqs for q in QPS)
        groups.append(g)
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    write_csv(out/'rd_points.csv',list(points.values()))
    write_csv(out/'sequence_bdrate.csv',curves)
    write_csv(out/'qp_bdrate.csv',qps)
    write_csv(out/'group_summary.csv',groups)
    if args.phase=='independent_sparse9' and not missing:
        identity=paired_picture_identity(args.runs,points,seqs,frames,('r8_minimax','r16_minimax_sparse_min'))
        write_csv(out/'paired_picture_identity.csv',identity)
    if args.phase in ('dev_ibc3','transfer_ibc3','sparse_minimax3') or args.phase in CF2_PANELS:
        interactions = []
        modes = ('current','r16_median_ibc','r16_median_nonibc','r16_median')
        difference = 'both_minus_ibc_minus_nonibc_plus_current_'
        if args.phase=='sparse_minimax3':
            modes = ('r8_raw_sparse_max','r8_raw_sparse_min','r8_minimax','r16_minimax_sparse_min')
            difference = 'combined_minus_sparse_min_minus_minimax_plus_raw_max_'
        if args.phase in CF2_PANELS:
            variant=CF2_PANELS[args.phase]
            modes = ('current','current_'+variant,'r8_minimax','r8_minimax_'+variant)
            difference = 'combined_minus_'+variant+'_minus_minimax_plus_current_'
        for seq in seqs:
            for q in QPS:
                base, first, second, both = (points[m,seq,q] for m in modes)
                complete = all(p['status']=='measured' for p in (base,first,second,both))
                row = dict(sequence=seq,qp=q,status='complete' if complete else 'unfinished')
                if complete:
                    for metric in ('stream_bytes','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db'):
                        row[difference+metric] = round(both[metric] - first[metric] - second[metric] + base[metric], 8)
                interactions.append(row)
        write_csv(out/'factorial_qp.csv',interactions)
    if args.phase in WHOLE_PANELS:
        if sha(args.archive)!=ARCHIVE_SHA:
            raise ValueError('unexpected repaired Current archive fingerprint')
        files[str(args.archive)]=ARCHIVE_SHA
        entries={r[0].strip():r[1:5] for r in csv.reader(args.archive.open(encoding='utf-8-sig')) if r and len(r)>9 and r[9].strip()=='pass'}
        verified=[]
        for seq in seqs:
            for q in QPS:
                p=points['current',seq,q]
                archive=list(map(float,entries[f'{seq}.Q{q}.*.lb']))
                k=('rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db')
                verified.append(dict(sequence=seq,qp=q,archive=','.join(map(str,archive)),
                    local=','.join(str(p[x]) for x in k) if p['status']=='measured' else '',
                    status=('exact' if archive==[p[x] for x in k] else 'different') if p['status']=='measured' else 'unfinished'))
        write_csv(out/'archive_check.csv',verified)
        if any(row['status'] == 'different' for row in verified):
            raise ValueError(f'local Current differs from the repaired archive; inspect {out}/archive_check.csv')
    (out/'sources.json').write_text(json.dumps(files,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    for g in groups: print(g['anchor'],g['test'],g['complete'],g.get('bd_611_pct'))

if __name__=='__main__':
    main()
