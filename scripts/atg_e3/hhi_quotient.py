"""Actual HHI BO quotient recode. Uses no hidden sidecar at playback."""
import argparse
from pathlib import Path
import csv
import hashlib
import json
import shlex
import subprocess as sp
import sys
from hhi_audit import HERE,ROOT,REV

E2=HERE.parent/'atg_entropy'
sys.path.insert(0,str(E2))
from run import INPUTS,BLIND,VALIDATION,check,decode,replace,save
from build_probe import build


def compiler(base,out):
    build(base,out)
    adapter=(E2/'adapter.hpp').read_text(encoding='utf-8')
    adapter=adapter.replace('src[0] >= 0xb0 && src[0] - 0xb0 < std::size(profiles)','src[0]==0xdd')
    adapter=adapter.replace('profiles[src[0] - 0xb0]', 'profiles[21]')
    (out/'adapter.hpp').write_text(adapter,encoding='utf-8')
    probe=out/'Probe.cpp'
    code=probe.read_text(encoding='utf-8')
    code='void bo_finish();\n'+code.replace('  if(geom::end())','  bo_finish();\n  if(geom::end())')+'\n#include "bo.hpp"\n'
    probe.write_text(code,encoding='utf-8')
    source=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    original=sp.check_output(['git','show',REV+':'+str(source.relative_to(ROOT))],cwd=ROOT)
    check(source.read_bytes()==original,'wrong base')
    content=original.decode('utf-8').replace('#include "CABACReader.h"','''#include "CABACReader.h"
size_t bo_start();
bool bo_reader();
int bo_table(size_t,int*,int,int);''')
    loc='    offset[0] = (int)unary_max_eqprob(maxOffsetQVal);'
    check(content.count(loc)==1,'bad entry')
    content=content.replace(loc,'''    const size_t checkpoint=bo_start();
    if (bo_reader() && saoPars.typeIdc.newType == SAOModeNewTypes::START_BO) {
      int values[4]={0,0,0,0};
      int start=bo_table(checkpoint,values,0,maxOffsetQVal);
      saoPars.typeAuxInfo=start;
      for(int j=0;j<4;j++)saoPars.offset[(start+j)%32]=values[j];
      continue;
    }
'''+loc)
    loc='saoPars.typeAuxInfo = m_binDecoder.decodeBinsEP(NUM_SAO_BO_CLASSES_LOG2);'
    check(content.count(loc)==1,'bad position')
    content=content.replace(loc,loc+'\n      if(!bo_reader())saoPars.typeAuxInfo=bo_table(checkpoint,offset,saoPars.typeAuxInfo,maxOffsetQVal);')
    reader=out/'Reader.cpp'
    reader.write_text(content,encoding='utf-8')
    entries=json.loads((base/'compile_commands.json').read_text(encoding='utf-8'))
    objects=[]
    for name,modified in [('BinDecoder',probe),('CABACReader',reader)]:
        obj=out/(name+'.o')
        c=shlex.split(next(e['command'] for e in entries if e['file'].endswith('/'+name+'.cpp')
                       and 'CMakeFiles/DecoderLib.dir/' in e['command']))
        sp.run(c[:c.index('-o')]+['-I'+str(HERE),'-I'+str(E2),'-c',modified,'-o',obj],check=True)
        objects.append(str(obj))
    app=base/'source/App/DecoderApp'
    cmd=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text(encoding='utf-8'))
    cmd[cmd.index('-o')+1]=str(out/'DecoderGeom')
    sp.run(cmd[:1]+objects+cmd[1:],check=True,cwd=app)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,default=ROOT/'build/retrained-cabac-20261211-verified/current')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--inputs',type=Path,default=ROOT/'runs/retrained_cabac_anchor_20261211/bugfix-anchor-rfndzl3f')
    p.add_argument('--controls',type=Path,default=ROOT.parent/'HHI_TS_R82_fast/runs/decoder_speed/control')
    args=p.parse_args()
    out=args.out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    compiler(args.base.resolve(),out)
    reports=ROOT/'docs/experiments/results/atg_entropy_20261214'
    anchor={r['case']:r for name in ['streams','validation_streams','blind_streams']
            for r in csv.DictReader((reports/(name+'.csv')).open(encoding='utf-8')) if r['profile']=='ac32-mid'}
    rows=[]
    for name,(frames,sha) in (INPUTS|VALIDATION|BLIND).items():
        old=args.inputs/(name+'.ts.bin') if name in INPUTS else args.controls/name/'Current.bin'
        data=old.read_bytes()
        check(hashlib.sha256(data).hexdigest()==sha,'input changed')
        work=out/name
        md=decode(out,'capture',old.resolve(),work,frames)
        pairs=[((work/f'{i}.rbsp').read_bytes(),(work/f'{i}.e3').read_bytes()) for i in range(frames)]
        coded=replace(data,pairs)
        stream=work/'coded.bin'
        stream.write_bytes(coded)
        check(decode(out,'read',stream,work/'check',frames)==md,'different pictures')
        for i in range(frames):
            check((work/f'{i}.ev').read_bytes()==(work/'check'/f'{i}.ev').read_bytes(),'event mismatch')
        ref=anchor[name]
        n=sum(len(x[1]) for x in pairs)
        rows.append(dict(case=name,frames=frames,ac32_bytes=int(ref['coded']),quotient_bytes=len(coded),
                  difference=len(coded)-int(ref['coded']),payload_delta=n-int(ref['payload_new']),
                  escaped_delta=len(coded)-int(ref['coded'])-n+int(ref['payload_new']),
                  sha256=hashlib.sha256(coded).hexdigest()))
        print(name,rows[-1]['difference'],flush=True)
    save(out/'recode.csv',rows)


if __name__=='__main__':
    main()
