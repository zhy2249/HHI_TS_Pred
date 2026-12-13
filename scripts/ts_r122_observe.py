#!/usr/bin/env python3
"""Build a Current reader with R122 arithmetic and a signed trace of every actual exposure state."""
import argparse
import json
from pathlib import Path
import re

from ts_durable_result import publish_text,sync_files
from ts_r20_window import ROOT,sha,git
from ts_r80_rank import insert_once
from ts_r85_mirror import compile_mirror
from ts_r96_fixed import patch as fixed

WORK=ROOT/'runs/ts_r122'


def patch(lib,src,trace):
    src,live,extras=fixed(lib,src,trace)
    code=(lib/'CommonLib/TsTemporal.h').read_text()
    code=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',code,flags=re.M).replace('#pragma once','')
    line='    y = emitRow(ctx, id, base, row, emit);'
    code=insert_once(code,line,line+r'''
    std::fprintf(stderr,"R122_CBF %d %u %u %u %u %u %u %u %u %u %lld %llu %llu %u %u\n",
           active.current->poc, c, unit.seen, group, x, base, child, level, row, y,
           (long long)s.score, (unsigned long long)s.weight, (unsigned long long)s.moment,
           unsigned(a.width), unsigned(a.height));''')
    return src,live,[(k,insert_once(v,'#include "CommonLib/TsTemporal.h"',code)
                    if k=='CABACReader' else v) for k,v in extras]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True)
    p.add_argument('--work',type=Path,default=WORK/'fixed')
    args=p.parse_args()
    dest=args.work.resolve()/'mirror'
    if dest.exists():raise FileExistsError(dest)
    if git('status','--porcelain','--','source'):raise ValueError('source has uncommitted changes')
    compile_mirror(dest,build=args.base.resolve(),anchor_patch=patch)
    sync_files(x for x in dest.iterdir() if x.is_file())
    inputs=[Path(__file__),dest/'identity.json',args.base.resolve()/'CMakeCache.txt',
             ROOT/'scripts/ts_r96_fixed.py',ROOT/'source/Lib/CommonLib/TsExposure.h',
             ROOT/'source/Lib/CommonLib/TsTemporal.h']
    publish_text(dest/'build.json',json.dumps(dict(tree=git('rev-parse','HEAD:source'),
           hashes={str(x):sha(x) for x in inputs}),indent=2)+'\n')
