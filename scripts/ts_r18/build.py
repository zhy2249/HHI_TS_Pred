"""Export one Current-only, luma TS-RDOQ diagnostic from the frozen R17 source."""
import argparse
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ts_r17'))
import j_build
from j_build import OWNERS, ROOT, digest, replace_once
from j_capture import BANNER, LATTICE_BANNER

RAW = ROOT / 'runs/ts_amp_r18'
PROBE = RAW / 'lattice'
PROGRAM = LATTICE_BANNER
METHODS = ('r18_identity', 'r18_local', 'r18_children')


def prepare(folder):
    j_build.prepare(folder)
    src = folder / 'src/source'
    common = src / 'Lib/CommonLib'
    header = common / 'TsFixedPrediction.h'
    # The three existing private observation slots identify the quantizer
    # interventions only. Public mode() must always return Current, even inside
    # a trial. shareScale carries the owner's actual WCG scale selection.
    text = replace_once(header.read_text(), '  if (comparisonMode) { return comparisonMode; }', '')
    text = replace_once(text, 'inline thread_local int comparisonMode=0;',
                        'inline thread_local int comparisonMode=0;\ninline thread_local double shareScale=0;')
    header.write_text(text)
    main = src / 'App/EncoderApp/encmain.cpp'
    main.write_text(replace_once(main.read_text(), BANNER, PROGRAM))
    for owner, (unit, comp, joint, tr, prior) in OWNERS.items():
        path = src / 'Lib/EncoderLib' / (unit + '.cpp')
        old = f'R17Shadow::observe(tu,{comp},{joint},{tr},*m_CABACEstimator,{owner},{prior},repeatTrial);'
        if owner in (0, 4):
            unadjusted = 'true' if owner == 0 else 'false'
            code = f'''if ({comp} == COMP_Y && {tr} == MtsType::SKIP)
      {{
        TsFixedPrediction::shareScale=m_pcRdCost->calcRdCost(0,1,{unadjusted});
        {old}
      }}
      else {{ repeatTrial(); }}'''
            if owner == 0:
                code = code.replace('COMP_Y == COMP_Y && ', '')
        else:
            code = 'repeatTrial();'
        path.write_text(replace_once(path.read_text(), old, code))
    unit = common / 'QuantRDOQ.cpp'
    text = replace_once(unit.read_text(), '#include "TsRateReplay.h"',
                        '#include "TsRateReplay.h"\n#include "TsR18Lattice.h"')
    pos = text.index('void QuantRDOQ::xRateDistOptQuantTS(')
    insert = text.index('  //===== estimate last position', pos)
    hook = '''  if (TsR18::method() && compID==COMP_Y && isTransformSkip && m_bdpcm==BdpcmMode::NONE &&
      !tu.cu->slice->m_tsResidualCodingDisabledFlag)
  {
    const auto inverse = [&](CoeffBuf &out) { dequant(tu, out, compID, qp); };
    TsR18::refine(tu, ctx, qp, srcCoeff, dstCoeff, inverse);
  }

'''
    unit.write_text(text[:insert] + hook + text[insert:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--selected', action='store_true', help='Trace ownership through final Writer selection')
    study = parser.add_mutually_exclusive_group()
    study.add_argument('--line', action='store_true', help='Compare initial, stationary and coupled trials')
    study.add_argument('--bank', action='store_true', help='Collect the seven same-syntax subset costs')
    parser.add_argument('--probe', type=Path, default=PROBE)
    parser.add_argument('--jobs', type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    folder = args.probe.resolve()
    if (args.line or args.bank) and (not args.selected or folder == RAW/'selected'):
        parser.error('extended searches need --selected and their own --probe')
    if args.selected and folder == PROBE:
        parser.error('use a separate --probe for the selected-TU diagnostic')
    if args.prepare:
        prepare(folder)
        if args.selected:
            from selection import instrument
            instrument(folder)
        if args.bank:
            from bank_build import instrument as add_bank
            add_bank(folder)
    selected = folder / 'selected_owner.h'
    if args.selected != selected.exists():
        raise ValueError('selected-TU study and private build directory differ')
    if args.bank != (folder/'src/source/Lib/EncoderLib/TsR18Bank.h').exists():
        raise ValueError('subset study and private build directory differ')
    if not args.line and (folder/'src/source/Lib/CommonLib/TsR18Line.h').exists():
        raise ValueError('this directory was configured for --line')
    header = folder / 'src/source/Lib/CommonLib/TsR18Lattice.h'
    shutil.copyfile(HERE / 'lattice.h', header)
    methods=METHODS
    if args.line:
        from line_build import ARMS, extend
        methods=ARMS
        extend(folder)
    j_build.build(folder, args.jobs, False, selected if args.selected else None)
    sha = digest(folder / 'build/bin/EncoderApp')
    tag = folder / sha
    record = dict(encoder=sha, banner=PROGRAM, methods=methods, base=j_build.SOURCE,
                  lattice=digest(header), recipe=digest(Path(__file__)),
                  owner=digest(HERE.parent / 'ts_r17/j_probe.h'),
                  observer_recipe=digest(Path(j_build.__file__)))
    if args.selected:
        src = folder / 'src/source/Lib'
        record['selected'] = {k:digest(src/k) for k in (
            'CommonLib/Unit.h', 'CommonLib/Unit.cpp', 'CommonLib/TrQuant.cpp',
            'EncoderLib/TsR18Selected.h', 'EncoderLib/R17OwnerProbe.h')}
        record['selected_recipe'] = digest(HERE / 'selection.py')
    if args.line:
        record['line']=digest(HERE/'line.h')
        record['line_recipe']=digest(HERE/'line_build.py')
    if args.bank:
        record['bank']=digest(src/'EncoderLib/TsR18Bank.h')
        record['bank_recipe']=digest(HERE/'bank_build.py')
    identity = tag / 'lattice.json'
    if not identity.exists():
        with identity.open('x') as stream:
            json.dump(record, stream, indent=2)
            stream.write('\n')
    if json.loads(identity.read_text()) != json.loads(json.dumps(record)):
        raise ValueError('conflicting build receipt')


if __name__ == '__main__':
    main()
