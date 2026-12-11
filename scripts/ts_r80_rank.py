#!/usr/bin/env python3
"""Measure real collocated TS threshold coverage and the conditional native price ceiling."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

from check_bugfix_anchor import check_log
from ts_durable_result import sync_files
from ts_grid_fit import native_table
from ts_r20_results import publish, read_arm, write_csv
from ts_r20_window import ROOT, sha
from ts_r42_odds import folder
from ts_r77_gate import build

PACKET = struct.Struct('=12i')
THRESHOLDS = (1, 2, 4, 6, 8, 10)


def insert_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f'expected exactly one native observation site for {before}')
    return source.replace(before, after)


def instrument(source):
    include = '#include "CABACReader.h"'
    source = insert_once(source, include, include + f'\n#include "{ROOT}/scripts/ts_r80_rank.h"')
    first = source.index('void CABACReader::residual_codingTS(')
    last = source.index('//===== set final coefficents =====', first)
    part = source[first:last]
    tag = 'cctx.remRegBins               = maxCtxBins;'
    part = insert_once(part, tag, tag+'\n  TsR80::observer.begin(tu,compID,cctx);')
    for native, key, pos, threshold in [
            ('m_binDecoder.decodeBin(sigCtxId)', 'sigCtxId', 'blkPos', '1'),
            ('m_binDecoder.decodeBin(gt1CtxId)', 'gt1CtxId', 'blkPos', '2'),
            ('m_binDecoder.decodeBin(cctx.greaterXCtxIdAbsTS(cutoffVal >> 1))',
             'cctx.greaterXCtxIdAbsTS(cutoffVal >> 1)', 'cctx.blockPos(scanPos)', 'cutoffVal+2')]:
        part = insert_once(part, native, f'TsR80::observer.bin(m_binDecoder,{key},{pos},{threshold})')
    tag = '#if JVET_BJUT_TS_FIXED_PREDICTOR\n    if(cctx.tsR15Active())'
    part = insert_once(part, tag, '''    const int savedRank=int(tcoeff);
    const bool mapped=cutoffVal!=0 && cctx.bdpcm()==BdpcmMode::NONE;
    int left=0, above=0;
    if(mapped) cctx.neighTS(left,above,scanPos,coeff);
''' + tag)
    suffix='  }\n\n  '
    if not part.endswith(suffix):
        raise ValueError('final native TS third pass changed')
    part=part[:-len(suffix)]+'    TsR80::observer.level(cctx.blockPos(scanPos),savedRank,int(tcoeff),int(mapped),std::max(std::abs(left),std::abs(above)));\n'+suffix
    return source[:first]+part+source[last:]


class Replay:
    def __init__(self):
        self.current_picture = None
        self.previous, self.current, self.pending = {}, {}, defaultdict(list)
        self.witness, self.hist = Counter(), Counter()
        self.price = native_table()
        self.min_cost = self.price.min(axis=0)
        self.width = self.height = 0
        self.previous_geometry, self.geometry = {}, {}

    def key(self, pos):
        if not 0 <= pos < self.width*self.height:
            raise ValueError('invalid native coefficient index')
        return self.comp, self.x+pos%self.width, self.y+pos//self.width

    def observe(self, row):
        if row[0] == 0:
            _, poc, layer, referenced, self.comp, self.x, self.y, self.width, self.height, pw, ph, span = row
            if self.pending or span != 15 or min(self.x,self.y)<0 or self.x+self.width>pw or self.y+self.height>ph:
                raise ValueError('unsupported or incomplete TS block')
            if self.current_picture != (poc,layer):
                follows=self.current_picture==(poc-1,layer)
                self.previous,self.current=self.current if follows else {},{}
                self.previous_geometry,self.geometry=self.geometry if follows else {},{}
                self.current_picture=(poc,layer)
            self.geometry[self.comp]=(pw,ph)
            self.available=bool(referenced) and self.previous_geometry.get(self.comp)==(pw,ph)
            for pos in range(self.width*self.height):
                key=self.key(pos)
                if key in self.current:
                    raise ValueError('overlapping current TS blocks')
                self.current[key]=(0,0)
        elif row[0] == 1:
            _,pos,t,index,b,c0,c1,context,*_ = row
            if t not in THRESHOLDS or b not in (0,1) or not 0<=index<512 or tuple(self.price[index])!=(c0,c1):
                raise ValueError('native regular probability table or threshold disagrees')
            self.pending[pos].append((t,index,b,context))
        elif row[0] == 2:
            _,pos,rank,level,mapped,p,*_ = row
            key=self.key(pos)
            self.witness[0,mapped,p,level,rank]+=1
            previous=self.previous.get(key) if self.available else None
            if previous is None:
                known,raw,prior_rank=0,0,0
            else:
                known,(raw,prior_rank)=1,previous
            for t,index,b,context in self.pending.pop(pos, []):
                self.witness[1,t,known,raw,prior_rank,min(rank,10),b]+=1
                self.hist[self.current_picture[0],self.comp,t,known,int(raw>=t),int(prior_rank>=t),index,b,context]+=1
            self.current[key]=(min(10,level),min(10,rank))
        else:
            raise ValueError('unknown rank observation')


def collect(name, exe, work):
    case=folder(name)
    rec,source=read_arm(case,'reference')
    dest=work/name
    dest.mkdir(exist_ok=True)
    done=dest/'collected.json'
    if done.is_file():
        previous=json.loads(done.read_text())
        identity=previous['identity']
        if (previous['decoder']!=sha(exe) or identity['reference']!=sha(case/'reference/ok.json') or
                any(sha(dest/k)!=identity[v] for k,v in [('decode.log','decoded'),('hist.csv','hist'),('rank.txt','witness')])):
            raise ValueError('completed TS observation changed')
        return previous['detail'],previous['point'],identity
    log=dest/'decode.log'
    rd_fd,wr_fd=os.pipe()
    env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_R'))}
    env['HHI_R80_FD']=str(wr_fd)
    observer=Replay()
    with log.open('wb') as logfp:
        proc=subprocess.Popen([str(exe),'-b',str(source/'stream.bin')],env=env,stdout=logfp,stderr=subprocess.STDOUT,pass_fds=(wr_fd,))
    os.close(wr_fd)
    try:
        with os.fdopen(rd_fd,'rb') as incoming:
            while payload:=incoming.read(PACKET.size):
                observer.observe(PACKET.unpack(payload))
        if proc.wait() or observer.pending:
            raise ValueError('incomplete native TS replay')
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
    n=rec['signature']['frames']
    md,rd=check_log(source/'encode.log',n,False,False)
    if check_log(log,n,True,False)[0]!=md:
        raise ValueError('observed decode differs from the independently signed stream')
    witness=dest/'rank.txt'
    witness.write_text(''.join(' '.join(map(str,(key[0],count,*key[1:])))+'\n' for key,count in sorted(observer.witness.items())))
    lake=shutil.which('lake') or str(Path.home()/'.elan/bin/lake')
    proof=subprocess.check_output([lake,'env','lean','--run','CheckTemporalRank.lean',str(witness)],cwd=ROOT/'lean',text=True).strip()
    # Aggregate at the real threshold and picture. The exact native row is retained
    # only in the sufficient histogram used to verify prices or fit a future decoder.
    histfile=dest/'hist.csv'
    with histfile.open('w') as f:
        f.write('poc,component,threshold,known,raw_high,rank_high,row,bin,context,count\n')
        for k,count in sorted(observer.hist.items()): f.write(','.join(map(str,(*k,count)))+'\n')
    counts=defaultdict(Counter)
    for (poc,c,t,known,raw,rank,index,b,context),num in observer.hist.items():
        row=counts[poc]
        row['ts_bins']+=num
        row['known']+=num*known
        row['raw_rank_disagree']+=num*known*int(raw!=rank)
        row['eligible_cost']+=num*known*int(observer.price[index,b])
        row['min_row_reduction']+=num*known*int(observer.price[index,b]-observer.min_cost[b])
    keys=('ts_bins','known','raw_rank_disagree','eligible_cost','min_row_reduction')
    detail=[dict(name=name,poc=i,native_picture_bits=int(rd[i][0]),**{key:counts[i][key] for key in keys}) for i in rd]
    totals={k:sum(r[k] for r in detail) for k in ('native_picture_bits',*keys)}
    upper=100*totals['min_row_reduction']/32768/totals['native_picture_bits']
    sync_files([log,witness,histfile])
    point=dict(name=name,**totals,optimistic_frac_saving_pct=upper)
    identity=dict(name=name,reference=sha(case/'reference/ok.json'),stream=sha(source/'stream.bin'),decoded=sha(log),
                  hist=sha(histfile),witness=sha(witness),lean=proof,frames=n)
    publish(done,json.dumps(dict(decoder=sha(exe),detail=detail,point=point,identity=identity),indent=2)+'\n')
    return detail,point,identity


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('names',nargs='+')
    p.add_argument('--work',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    work=a.work.resolve();out=a.out.resolve()
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    base=ROOT/'runs/ts_r77/sealed_temporal_only'
    seal=json.loads((base/'ok.json').read_text())
    if seal['inputs']['revision']!='ea60e53919638d69e015811c2a4af618e0dccb41' or '-DJVET_BJUT_TS_FIXED_PREDICTOR=0' not in seal['inputs']['compiler_features']:
        raise ValueError('different codec configuration')
    header=ROOT/'scripts/ts_r80_rank.h';src=base/'source-tree'
    directory=work/'decoder';exe=directory/'DecoderApp'
    if not exe.is_file():
        build(src,base/'build',directory,instrument)
    if (directory/'CABACReader.cpp').read_text()!=instrument((src/'source/Lib/DecoderLib/CABACReader.cpp').read_text()):
        raise ValueError('reader experiment changed; use a fresh build directory')
    build_rec=dict(source=seal['inputs']['revision'],decoder=sha(exe),header=sha(header),reader=sha(directory/'CABACReader.cpp'),
                   library=sha(base/'build/lib/libDecoderLib.a'))
    publish(directory/'recipe.json',json.dumps(build_rec,indent=2)+'\n')
    points=[];pictures=[];identities=[]
    for name in a.names:
        detail,point,identity=collect(name,exe,work)
        points.append(point);pictures.extend(detail);identities.append(identity)
    write_csv(out/'points.csv',points);write_csv(out/'pictures.csv',pictures)
    publish(out/'identity.json',json.dumps(dict(build=build_rec,cases=identities,formal_full_points=0),indent=2)+'\n')


if __name__=='__main__':
    main()
