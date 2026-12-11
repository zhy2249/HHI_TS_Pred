"""Rebuild the selected encoder offline in a new directory from the shipped source archive."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ts_r19.full import ROOT, ROUND, digest, signatures, write_json


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True,help='separate program directory for this build')
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--source',type=Path,default=ROOT/'source_snapshot')
    p.add_argument('--reference',type=Path,default=ROOT/'bin'/ROUND)
    args=p.parse_args(argv)
    if args.jobs<1:p.error('positive worker count required')
    out=args.output.resolve()
    original=signatures(args.reference.resolve())
    source=json.loads((args.source/'identity.json').read_text(encoding='utf-8'))
    archive=args.source/source['archive']
    if digest(archive)!=source['source_sha256']:
        raise ValueError('wrong source archive')
    if out.exists():
        record=signatures(out)
        if record.get('source_sha256')!=source['source_sha256']:raise ValueError('different build in output')
        print('verified existing build',out)
        return
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as folder:
        tmp=Path(folder)
        tree=tmp/'src';tree.mkdir()
        subprocess.run(['tar','-xf',archive.resolve(),'-C',tree],check=True)
        build=tmp/'build'
        subprocess.run(['cmake','-S',tree,'-B',build,*source['cmake_options']],check=True)
        subprocess.run(['cmake','--build',build,'--target','EncoderApp','DecoderApp','parcat','TsFixedPredictorTest',
                        '-j',str(args.jobs)],check=True)
        subprocess.run([build/'bin/TsFixedPredictorTest'],cwd=tree,check=True)
        bundle=tmp/'programs'
        programs={}
        for role in ('Current','R19'):
            dst=bundle/role;dst.mkdir(parents=True)
            for name in ('EncoderApp','DecoderApp','parcat'):
                src=args.reference/role/name
                if role=='R19' and name=='EncoderApp':src=build/'bin'/name
                if name=='parcat':src=build/'bin'/name
                if role=='R19' and name!='EncoderApp':os.link(bundle/'Current'/name,dst/name)
                else:shutil.copy2(src,dst/name)
            programs[role]={n:digest(dst/n) for n in ('EncoderApp','DecoderApp','parcat')}
        record=dict(original,programs=programs,source_sha256=source['source_sha256'],
                    rebuilt_on=os.uname().machine,rebuilt_from=source['algorithm_commit'])
        write_json(bundle/'release.json',record)
        signatures(bundle)
        bundle.rename(out)
    print('rebuilt program identities:',out/'release.json')


if __name__=='__main__':
    main()
