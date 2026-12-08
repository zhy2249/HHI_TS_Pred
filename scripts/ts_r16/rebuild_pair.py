"""Reproduce the frozen pair executable and compare the later observer-only build on both PPS branches."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess

from results import ROOT, picture_rd, pictures, sha


VERSION = '58177089c80d3f94da29e68fb3c09a18ea6dba82'
PROFILE = 'r16_pps_minimax_reject'
UNIT = Path('source/Lib/DecoderLib/CABACReader.cpp')


def reproduce(build, raw, production):
    decoder = build/'source/Lib/DecoderLib'
    flags = (decoder/'CMakeFiles/DecoderLib.dir/flags.make').read_text()
    compiler = ['/usr/bin/c++','-iquote',str((ROOT/UNIT).parent)]
    for key in ('CXX_DEFINES', 'CXX_INCLUDES', 'CXX_FLAGS'):
        compiler.extend(shlex.split(re.search(rf'^{key} = (.*)$', flags, re.M)[1]))
    original = subprocess.check_output(['git','show',f'{VERSION}:{UNIT}'], cwd=ROOT)
    source = raw/UNIT.name
    source.write_bytes(f'#line 1 "{ROOT/UNIT}"\n'.encode() + original)
    exception_line = re.compile(r'(' + re.escape(f'"{ROOT/UNIT}" << ":" << ') + r')(\d+)')
    preprocessed = []
    for label, path in [('production', source), ('tip', ROOT/UNIT)]:
        content = subprocess.check_output([*compiler,'-E','-P',path], cwd=decoder).decode()
        (raw/f'{label}.ii').write_text(content)
        preprocessed.append(content)
    numbers = [[int(m[1]) for m in exception_line.findall(t)] for t in preprocessed]
    if (not numbers[0] or numbers[0] == numbers[1] or len(numbers[0]) != len(numbers[1])
            or exception_line.sub(r'\1LINE',preprocessed[0]) != exception_line.sub(r'\1LINE',preprocessed[1])):
        raise ValueError('preprocessing differs outside the diagnostic line numbers or no difference found')

    obj = raw/'CABACReader.cpp.o'
    subprocess.run([*compiler,'-o',obj,'-c',source], cwd=decoder, check=True)
    archive = raw/'libDecoderLib.a'
    shutil.copyfile(build/'lib/libDecoderLib.a',archive)
    subprocess.run(['ar','rcs',archive,obj], check=True)
    binaries = {}
    for target in ('EncoderApp','DecoderApp'):
        appdir = build/'source/App'/target
        args = shlex.split((appdir/f'CMakeFiles/{target}.dir/link.txt').read_text())
        args[args.index('-o')+1] = str(raw/target)
        args[args.index('../../../lib/libDecoderLib.a')] = str(archive)
        subprocess.run(args, cwd=appdir, check=True)
        frozen, rebuilt, current = (sha(d/target) for d in (production,raw,build/'bin'))
        if rebuilt != frozen:
            raise ValueError(f'relinked {target} differs from the frozen production program')
        binaries[target] = dict(frozen=frozen, reconstructed=rebuilt, observer_tip=current)
    return dict(production_commit=VERSION, tip_tree=subprocess.check_output(['git','rev-parse','HEAD:source'],cwd=ROOT,text=True).strip(),
                translation_unit=str(UNIT), diagnostic_lines=len(numbers[0]),
                changed_line_numbers=sum(i != j for i,j in zip(*numbers)), binaries=binaries)


def compare(panel, runs, raw, tip, frozen):
    with (panel/'rd_points.csv').open() as file:
        points = {(r['sequence'],int(r['qp'])): r for r in csv.DictReader(file) if r['mode'] == PROFILE+'_exact'}
    results = []
    for seq,qp in [('BasketballPass',27),('BQSquare',32)]:
        row = points[seq,qp]
        stem = runs/row['result']
        n = int(row['frames'])
        reference = stem.with_suffix('.encode.log')
        md5s = pictures(reference.read_text(),n,False)
        path = raw/f'{seq}_Q{qp}'
        stream = path.with_suffix('.bin')
        args = json.loads(stem.with_suffix('.done.json').read_text())['command']
        if sha(stem.with_suffix('.bin')) != row['stream_sha'] or sha(frozen/'EncoderApp') != row['encoder_sha']:
            raise ValueError('archived reference identity mismatch')
        args[0] = str(tip/'EncoderApp')
        args[args.index('-b')+1] = str(stream)
        jobs = [(args,path.with_suffix('.encode.log'),False),
                ([frozen/'DecoderApp','-b',stream,'-dph','1','-o',''],path.with_suffix('.frozen.decode.log'),True),
                ([tip/'DecoderApp','-b',stem.with_suffix('.bin'),'-dph','1','-o',''],path.with_suffix('.tip.decode.log'),True)]
        logs = []
        for cmd,log,is_decoder in jobs:
            with log.open('x') as file:
                subprocess.run(cmd,cwd=ROOT/'scripts/HHI测试cfg/LBeu',env={**os.environ,'TS_FIXED_PREDICTOR':PROFILE},
                               stdout=file,stderr=subprocess.STDOUT,check=True)
            text = log.read_text()
            if (pictures(text,n,is_decoder) != md5s or sha(stream) != row['stream_sha'] or
                    f'TS_FIXED_PREDICTOR={PROFILE};' not in text or 'TS R8 pair-exact=1;' not in text):
                raise ValueError(f'bitstream, decoder or profile mismatch: {log}')
            if not is_decoder and picture_rd(log) != picture_rd(reference):
                raise ValueError(f'per-picture bits or hex PSNR differs: {log}')
            logs.append(dict(file=log.name,sha256=sha(log)))
        results.append(dict(sequence=seq,qp=qp,frames=n,stream_sha256=sha(stream),cross_decodes=2,logs=logs))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path,default=ROOT/'build/ts_amp_pair_v10')
    parser.add_argument('--raw',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    raw,build = args.raw.resolve(),args.build.resolve()
    if args.out.exists():
        raise FileExistsError(args.out)
    raw.mkdir(parents=True,exist_ok=False)
    runs = ROOT/'runs/ts_amp'
    frozen = runs/'release_pair_v10'
    report = reproduce(build,raw,frozen)
    report['points'] = compare(ROOT/'docs/experiments/results/r16_spatial/pair_exact3',runs,raw,build/'bin',frozen)
    with args.out.open('x') as file:
        json.dump(report,file,indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()
