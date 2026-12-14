#!/usr/bin/env python3
"""Relink the normal R85 writer to read the two skip prices on the same final decision.
The diagnostic records sums per CTU and never changes either search or CABAC probabilities.
"""
import argparse
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess

from ts_durable_result import publish_text, sync_files
from ts_r20_window import ROOT, sha, git
from ts_r80_rank import insert_once
from ts_r85_probe import AREA


def seal(dest,encoder,decoder,rev,extra):
    dest.mkdir(exist_ok=True,parents=True)
    progs={}
    for k,src in [('EncoderApp',encoder),('DecoderApp',decoder)]:
        dst=dest/k
        if not dst.exists():
            shutil.copy2(src,dst)
        if sha(dst)!=sha(src):
            raise ValueError('different archived program')
        progs[k]=sha(dst)
    sync_files(dest/k for k in progs)
    publish_text(dest/'identity.json',json.dumps(dict(revision=rev,tree=git('rev-parse',rev+':source'),
                 programs=progs,**extra),indent=2)+'\n')


def link_writer(src_root,base,out,*,joint=False,causal=False,prefix=False,rank=False,budget=False,exposure=False,survival=False,neighbour=False,scale=False,borders=False,mixture=False):
    temp=(src_root/'CommonLib/TsTemporal.h').read_text()
    temp=re.sub(r'^#include "(\w+.h)"',r'#include "CommonLib/\1"',temp,flags=re.M)
    tag='inline thread_local Stream active;'
    temp=insert_once(temp,tag,tag+"""
struct JPair
{
  uint64_t before=0, after=0, events=0, changed=0;
};
inline thread_local JPair paired;
""")
    hook='  const unsigned value=emitRow(ctx,id,raw,row,emit);'
    if temp.count(hook)!=2:
        raise ValueError('unexpected regular emission')
    temp=temp.replace(hook,hook+"""
  paired.before+=Price::at(twoRow,value);
  paired.after+=Price::at(row,value);
  paired.events++;
  paired.changed+=(row!=twoRow);""",1)
    if joint:
        temp=insert_once(temp,'  uint64_t before=0, after=0, events=0, changed=0;',"""
  uint64_t before=0, after=0, events=0, changed=0;
  uint64_t bracket=0, suffix[3]{}, group[3]{};""")
        temp=insert_once(temp,'  paired.after+=Price::at(row,value);',"""
  paired.bracket+=Price::at(bracketRow,value);
  paired.after+=Price::at(row,value);""")
        for field,expr in [('suffix','TsSuffixOdds::rows[k - 1][base]'),
                           ('group','TsGroupOdds::rows[TsGroupOdds::pool[k - 1]][base]')]:
            temp=insert_once(temp,'  return emitRow(ctx, id, base, '+expr+', emit);',f"""
  const unsigned alt = {expr};
  const unsigned bit = emitRow(ctx, id, base, alt, emit);
  paired.{field}[0]++;
  paired.{field}[1]+=Price::at(base,bit);
  paired.{field}[2]+=Price::at(alt,bit);
  return bit;""")
    if causal:
        tag='  uint64_t bracket=0, suffix[3]{}, group[3]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t cbf[3][4]{};')
        tag='        const unsigned value = emitRow(ctx,id,base,row,emit);'
        temp=insert_once(temp,tag,tag+"""
        paired.cbf[f][0]++;
        paired.cbf[f][1]+=Price::at(base,value);
        paired.cbf[f][2]+=Price::at(row,value);
        paired.cbf[f][3]+=(row!=base);""")
    if prefix:
        tag='  uint64_t cbf[3][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t post[6]{};')
        tag='    return emitRow(ctx, id, base, adjusted, emit);'
        temp=insert_once(temp,tag,r"""
    const unsigned bit = emitRow(ctx, id, base, adjusted, emit);
    const unsigned full = TsPrefixScore::project(base, score, false);
    paired.post[0]++;
    paired.post[1]+=Price::at(base,bit);
    paired.post[2]+=Price::at(full,bit);
    paired.post[3]+=Price::at(adjusted,bit);
    paired.post[4]+=(base!=adjusted);
    paired.post[5]+=(base!=full);
    return bit;""")
    if rank:
        tag='  uint64_t post[6]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t rank[2][4]{};')
        tag='    return emitRow(ctx, id, base, target, emit);'
        temp=insert_once(temp,tag,r"""
    const unsigned bit = emitRow(ctx, id, base, target, emit);
    auto &v = paired.rank[bucket-1];
    ++v[0];
    v[1]+=Price::at(base,bit);
    v[2]+=Price::at(target,bit);
    v[3]+=(base!=target);
    return bit;""")
    if budget:
        tag='  uint64_t rank[2][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t direction[2][5]{};')
        tag='  if (score)\n    *score = TsTemporalEvidence::advance(*score, Price::at(edgeOnly,value)-Price::at(original,value));'
        temp=insert_once(temp,tag,r"""
  if (score)
  {
    auto &v=paired.direction[original>edgeOnly];
    ++v[0];
    v[1]+=Price::at(original,value);
    v[2]+=Price::at(row,value);
    v[3]+=(row!=original);
    v[4]+=Price::at(edgeOnly,value);
  }
"""+tag)
    if exposure:
        tag='  uint64_t direction[2][5]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t support[3][5]{};')
        tag='    y = emitRow(ctx, id, base, row, emit);'
        temp=insert_once(temp,tag,tag+r"""
    auto &trace = paired.support[group >= 10 ? 2 : group >= 5 ? 1 : 0];
    ++trace[0];
    trace[1] += Price::at(base, y);
    trace[2] += Price::at(level, y);
    trace[3] += Price::at(row, y);
    trace[4] += (row != base);""")
    if survival:
        tag='  uint64_t support[3][5]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t survival[3][4]{};')
        tag='    trace[3] += Price::at(row, y);\n    trace[4] += (row != base);'
        temp=insert_once(temp,tag,r"""    trace[3] += Price::at(areaRow, y);
    trace[4] += (areaRow != base);
    if (group >= 11 && CS::isDualITree(*active.cs))
    {
      auto &cross = paired.survival[group - 11];
      ++cross[0];
      cross[1] += Price::at(areaRow, y);
      cross[2] += Price::at(row, y);
      cross[3] += (row != areaRow);
    }""")
    if neighbour:
        tag='  uint64_t survival[3][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t neighbour[3][4]{};')
        tag='    if (active.cs->sps->m_tsRaVersion >= 126 && TsStrongDelta::enabled[group])'
        temp=insert_once(temp,tag,'    const unsigned beforeEdge = row;\n'+tag)
        tag='      cross[2] += Price::at(row, y);\n      cross[3] += (row != areaRow);'
        temp=insert_once(temp,tag,r"""      cross[2] += Price::at(beforeEdge, y);
      cross[3] += (beforeEdge != areaRow);
    }
    {
      auto &edge = paired.neighbour[group >= 10 ? 2 : group >= 5 ? 1 : 0];
      ++edge[0];
      edge[1] += Price::at(beforeEdge,y);
      edge[2] += Price::at(row,y);
      edge[3] += (row != beforeEdge);""")
    if scale:
        tag='  uint64_t neighbour[3][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t footprint[3][4]{};')
        tag='  if (active.cs->sps->m_tsRaVersion >= 131 && endpoint < 7 && n <= 1024)'
        temp=insert_once(temp,tag,'  const unsigned priorScale = row;\n'+tag)
        for old,new in [('paired.after+=Price::at(row,value);','paired.after+=Price::at(priorScale,value);'),
                        ('paired.changed+=(row!=twoRow);','paired.changed+=(priorScale!=twoRow);'),
                        ('v[2]+=Price::at(row,value);','v[2]+=Price::at(priorScale,value);'),
                        ('v[3]+=(row!=original);','v[3]+=(priorScale!=original);')]:
            temp=insert_once(temp,old,new)
        tag='  paired.changed+=(priorScale!=twoRow);'
        temp=insert_once(temp,tag,tag+r"""
  auto &charge=paired.footprint[endpoint==0 || endpoint==4 ? 2 : endpoint==1 || endpoint==2 || endpoint==5 ? 1 : 0];
  ++charge[0];
  charge[1]+=Price::at(priorScale,value);
  charge[2]+=Price::at(row,value);
  charge[3]+=(row!=priorScale);""")
    if borders:
        tag='  uint64_t footprint[3][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t border[3][4]{};')
        tag='  if (active.cs->sps->m_tsRaVersion >= 136)'
        temp=insert_once(temp,tag,'  const unsigned beforeBorder = row;\n'+tag)
        temp=insert_once(temp,'  charge[2]+=Price::at(row,value);\n  charge[3]+=(row!=priorScale);',r"""  charge[2]+=Price::at(beforeBorder,value);
  charge[3]+=(beforeBorder!=priorScale);
  const unsigned skips=id-Ctx::SkipFlag.Offset;
  CHECK(skips>2,"unexpected native skip vote count");
  auto &border=paired.border[skips];
  ++border[0];
  border[1]+=Price::at(beforeBorder,value);
  border[2]+=Price::at(row,value);
  border[3]+=(row!=beforeBorder);""")
    if mixture:
        tag='  uint64_t border[3][4]{};'
        temp=insert_once(temp,tag,tag+'\n  uint64_t transition[3][4]{};')
        temp=insert_once(temp,'  border[2]+=Price::at(row,value);\n  border[3]+=(row!=beforeBorder);',r"""  border[2]+=Price::at(borderBase,value);
  border[3]+=(borderBase!=beforeBorder);
  auto &transition=paired.transition[TsForcedBreak::counts[borderIndex]];
  ++transition[0];
  transition[1]+=Price::at(borderBase,value);
  transition[2]+=Price::at(row,value);
  transition[3]+=(row!=borderBase);""")
    header=out/'ObservedTemporal.h'
    publish_text(header,temp)
    flags=(base/'source/Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make').read_text().splitlines()
    cc=['c++']
    for k in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        cc+=shlex.split(next(line.split('=',1)[1] for line in flags if line.startswith(k+' =')))
    profile=142 if mixture else 136 if borders else 131 if scale else 126 if neighbour else 123 if survival else 122 if exposure else 114 if budget else 109 if rank else 102 if prefix else 92 if causal else 89 if joint else 85
    if f'-DJVET_BJUT_TS_R{profile}=1' not in cc:
        raise ValueError('audit requires joint build')
    objects=[]
    for k in ('CABACWriter','EncSlice','EncLib'):
        src=(src_root/'EncoderLib'/(k+'.cpp')).read_text()
        src=insert_once(src,'#include "CommonLib/TsTemporal.h"',f'#include "{header}"')
        if k=='EncSlice':
            token='      m_pcCuEncoder->compressCtu(cs, ctuArea, ctuRsAddr, prevQP, currQP);'
            src=insert_once(src,token,r"""
      const auto oldD = cs.dist;
      const auto oldR = cs.fracBits;
"""+token+r"""
      CHECK(oldD>cs.dist || oldR>cs.fracBits, "non-monotone CTU accumulators");
      std::fprintf(stderr,"R85_SEARCH %d %u %llu %llu %.17g %.17g\n",
                   pic->m_poc,ctuRsAddr,(unsigned long long)(cs.dist-oldD),
                   (unsigned long long)(cs.fracBits-oldR),pRdCost->calcRdCost(0,1),
                   pRdCost->calcRdCost(cs.fracBits-oldR,cs.dist-oldD));""")
            token='      TsTemporal::CtuScope syntax(cs,ctuRsAddr);'
            src=insert_once(src,token,token+'\n      TsTemporal::paired={};')
            token='      syntax.complete=true;'
            src=insert_once(src,token,token+r"""
      const auto &p=TsTemporal::paired;
      std::fprintf(stderr,"R85_FINAL %d %u %llu %llu %llu %llu %.17g %.17g\n",
                   pic->m_poc,ctuRsAddr,(unsigned long long)p.events,(unsigned long long)p.changed,
                   (unsigned long long)p.before,(unsigned long long)p.after,
                   m_pcRdCost->calcRdCost(p.before,0),m_pcRdCost->calcRdCost(p.after,0));""")
            if joint:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R89_FINAL %d %u %llu %llu %llu %llu %llu %llu %llu %.17g %.17g\n",
                   pic->m_poc,ctuRsAddr,(unsigned long long)p.bracket,
                   (unsigned long long)p.suffix[0],(unsigned long long)p.suffix[1],(unsigned long long)p.suffix[2],
                   (unsigned long long)p.group[0],(unsigned long long)p.group[1],(unsigned long long)p.group[2],
                   m_pcRdCost->calcRdCost(p.before+p.suffix[1]+p.group[1],0),
                   m_pcRdCost->calcRdCost(p.after+p.suffix[2]+p.group[2],0));""")
            if causal:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      uint64_t prev=p.before+p.suffix[1]+p.group[1], next=p.after+p.suffix[2]+p.group[2];
      std::fprintf(stderr,"R92_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &family : p.cbf) {
        prev+=family[1];
        next+=family[2];
        for (const auto v : family) std::fprintf(stderr," %llu",(unsigned long long)v);
      }
      std::fprintf(stderr," %.17g %.17g\n",m_pcRdCost->calcRdCost(prev,0),m_pcRdCost->calcRdCost(next,0));""")
            if prefix:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R102_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto v : p.post) std::fprintf(stderr," %llu",(unsigned long long)v);
      for (int t=1;t<=3;++t) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(p.post[t],0));
      std::fprintf(stderr,"\n");""")
            if rank:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R109_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &v : p.rank) {
        for (auto number : v) std::fprintf(stderr," %llu",(unsigned long long)number);
        std::fprintf(stderr," %.17g %.17g",m_pcRdCost->calcRdCost(v[1],0),m_pcRdCost->calcRdCost(v[2],0));
      }
      std::fprintf(stderr,"\n");""")
            if budget:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R114_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &v : p.direction) {
        for (auto number : v) std::fprintf(stderr," %llu",(unsigned long long)number);
        std::fprintf(stderr," %.17g %.17g",m_pcRdCost->calcRdCost(v[1],0),m_pcRdCost->calcRdCost(v[2],0));
      }
      std::fprintf(stderr,"\n");""")
            if exposure:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R122_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.support) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=3;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
            if survival:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R123_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.survival) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=2;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
            if neighbour:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R126_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.neighbour) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=2;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
            if scale:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R131_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.footprint) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=2;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
            if borders:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R136_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.border) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=2;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
            if mixture:
                token='      const auto &p=TsTemporal::paired;'
                src=insert_once(src,token,token+r"""
      std::fprintf(stderr,"R142_FINAL %d %u",pic->m_poc,ctuRsAddr);
      for (const auto &group : p.transition) {
        for (const auto number : group) std::fprintf(stderr," %llu",(unsigned long long)number);
        for (int i=1;i<=2;++i) std::fprintf(stderr," %.17g",m_pcRdCost->calcRdCost(group[i],0));
      }
      std::fprintf(stderr,"\n");""")
        cpp=out/(k+'.cpp')
        publish_text(cpp,src)
        obj=cpp.with_suffix('.o')
        subprocess.run([*cc,'-c',str(cpp),'-o',str(obj)],cwd=base,check=True)
        objects.append(str(obj))
    app=base/'source/App/EncoderApp'
    link=shlex.split((app/'CMakeFiles/EncoderApp.dir/link.txt').read_text())
    i=link.index('-o')
    link[i+1]=str(out/'EncoderApp')
    link[i:i]=objects
    subprocess.run(link,cwd=app,check=True)
    return out/'EncoderApp'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,default=ROOT/'build/r85')
    p.add_argument('--dest',type=Path,default=AREA/'native')
    p.add_argument('--audit',action='store_true')
    p.add_argument('--joint',action='store_true',help='include the R86 edge and R87/R89 TS branches')
    p.add_argument('--causal',action='store_true',help='include all R89 branches and R92 causal CBF')
    p.add_argument('--prefix',action='store_true',help='audit R92, R100 and R102 TS post-hit costs in the active R102 writer')
    p.add_argument('--rank',action='store_true',help='audit the two R109 GT1 classes and all previous R100 layers')
    p.add_argument('--budget',action='store_true',help='audit both adaptive R114 directions relative to R109')
    p.add_argument('--exposure',action='store_true',help='audit R122 CBF prices relative to R114 and R120')
    p.add_argument('--survival',action='store_true',help='audit R123 luma evidence on R122 support conditions')
    p.add_argument('--neighbour',action='store_true',help='audit R126 edge charges relative to R123')
    p.add_argument('--scale',action='store_true',help='audit R131 footprint charges relative to R126')
    p.add_argument('--borders',action='store_true',help='audit R136 border charges relative to R131')
    p.add_argument('--mixture',action='store_true',help='audit R142 transition blend relative to R136')
    p.add_argument('--revision',required=True)
    a=p.parse_args()
    if a.mixture:a.borders=True
    if a.borders:a.scale=True
    if a.scale:a.neighbour=True
    if a.neighbour:a.survival=True
    if a.survival:a.exposure=True
    if a.exposure:a.budget=True
    if a.budget:a.rank=True
    if a.rank:a.prefix=True
    if a.prefix and not a.audit:p.error('writer observations require --audit')
    rev=git('rev-parse',a.revision+'^{commit}')
    if git('status','--porcelain','--','source') or git('rev-parse','HEAD:source')!=git('rev-parse',rev+':source'):
        raise ValueError('source not at recorded revision')
    base=a.build.resolve()
    root=ROOT/'source/Lib'
    encoder=base/'bin/EncoderApp'
    if a.audit:
        work=AREA/('writer_'+rev[:10])
        work.mkdir(exist_ok=True)
        encoder=link_writer(root,base,work,joint=a.joint or a.causal or a.prefix,
                            causal=a.causal or a.prefix,prefix=a.prefix,rank=a.rank,budget=a.budget,
                            exposure=a.exposure,survival=a.survival,neighbour=a.neighbour,scale=a.scale,borders=a.borders,
                            mixture=a.mixture)
    seal(a.dest.resolve(),encoder,base/'bin/DecoderApp',rev,dict(audit=a.audit,
         cmake_cache=sha(base/'CMakeCache.txt'),temporal=sha(root/'CommonLib/TsTemporal.h'),
         masses=sha(root/'CommonLib/TsBracketMass.h'),script=sha(Path(__file__))))


if __name__=='__main__':
    main()
