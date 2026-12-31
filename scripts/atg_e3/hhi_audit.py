"""Exercise semantics-preserving BO alias changes on frozen Current bitstreams."""
import argparse
import csv
from hashlib import sha256
import json
from math import log2
import os
from pathlib import Path
import re
import shlex
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REV = 'dab4d9ad6e1d1077ef1d9002615cd5772bc9eea1'

PROBE = r'''
      // Every window containing the support of the same table is equivalent.
      int table[32] = {};
      int count = 0;
      int winner = saoPars.typeAuxInfo;
      for (int j=0; j<4; ++j) table[(winner+j)%32]=offset[j];
      for (int origin=0; origin<32; ++origin) {
        bool ok = true;
        for (int j=4; j<32; ++j) ok &= table[(origin+j)%32]==0;
        if (ok) {
          ++count;
          if (origin!=saoPars.typeAuxInfo) winner=origin;
        }
      }
      fprintf(stderr,"E3BO %d %d %d %d %d %d %d %d %d\n",int(compID),int(ctuRsAddr),
              int(saoPars.typeAuxInfo),count,winner,offset[0],offset[1],offset[2],offset[3]);
      saoPars.typeAuxInfo=winner;
      for (int j=0; j<4; ++j) offset[j]=table[(winner+j)%32];
'''


def compile_reader(base,out):
    src=ROOT/'source/Lib/DecoderLib/CABACReader.cpp'
    original=subprocess.check_output(['git','show',REV+':'+str(src.relative_to(ROOT))],cwd=ROOT)
    if src.read_bytes()!=original:
        raise ValueError("unexpected base revision")
    line='saoPars.typeAuxInfo = m_binDecoder.decodeBinsEP(NUM_SAO_BO_CLASSES_LOG2);'
    text=original.decode()
    if text.count(line)!=1:
        raise ValueError('expected one BO position field')
    patch=out/'Reader.cpp'
    patch.write_text(text.replace(line,line+'\n'+PROBE),encoding='utf-8')
    db=json.loads((base/'compile_commands.json').read_text(encoding='utf-8'))
    cmd=shlex.split(next(e['command'] for e in db if e['file']==str(src)
                         and 'CMakeFiles/DecoderLib.dir/' in e['command']))
    obj=out/'Reader.o'
    subprocess.run(cmd[:cmd.index('-o')]+['-c',str(patch),'-o',str(obj)],check=True)
    app=base/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text(encoding='utf-8'))
    link[link.index('-o')+1]=str(out/'Reader')
    link.insert(1,str(obj))
    subprocess.run(link,cwd=app,check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--base',type=Path,default=ROOT/'build/retrained-cabac-20261211-verified/current')
    parser.add_argument('--inputs',type=Path,default=ROOT/'runs/retrained_cabac_anchor_20261211/bugfix-anchor-rfndzl3f')
    parser.add_argument('--controls',type=Path,default=ROOT.parent/'HHI_TS_R82_fast/runs/decoder_speed/control')
    args=parser.parse_args()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    compile_reader(args.base.resolve(),out)
    results=[]
    identity=ROOT/'docs/experiments/results/atg_entropy_20261214/identity.csv'
    for row in csv.DictReader(identity.open(encoding='utf-8')):
        case=row['case']
        f=args.inputs/(case+'.ts.bin') if row['split']=='dev' else args.controls/case/'Current.bin'
        if sha256(f.read_bytes()).hexdigest()!=row['input_sha256']:
            raise ValueError('input identity')
        log=out/(case+'.log')
        with log.open('wb') as stream:
            subprocess.run([out/'Reader','-b',f],stdout=stream,stderr=subprocess.STDOUT,
                           env={k:v for k,v in os.environ.items() if not k.startswith('TS_')},check=True)
        text=log.read_text(encoding='utf-8')
        rows=[tuple(map(int,line.split())) for line in re.findall(r'E3BO ([0-9 -]+)\n',text)]
        if text.count('(OK)')!=int(row['frames']) or 'TS_FIXED_PREDICTOR=current' not in text:
            raise ValueError('picture hash')
        counts={k:0 for k in [1,2,3,4,32]}
        for comp,ctu,start,m,alt,*levels in rows:
            counts[m]+=1
            nz=[i for i,q in enumerate(levels) if q]
            expected=32 if not nz else 4-(nz[-1]-nz[0])
            if expected!=m or (m>1)!=(alt!=start):
                raise ValueError('fiber count')
        bit=sum(counts[k]*log2(k) for k in counts)
        results.append(dict(case=case,frames=int(row['frames']),bytes=f.stat().st_size,
                            bo=len(rows),changed=len(rows)-counts[1],**{f'k{k}':v for k,v in counts.items()},
                            ideal_bits=bit,hash_ok=text.count('(OK)')))
        print(case,len(rows),len(rows)-counts[1],round(bit,3),flush=True)
    with (out/'observed.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(results)


if __name__=='__main__':
    main()
