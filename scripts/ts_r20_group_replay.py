#!/usr/bin/env python3
"""Build a bounded Reader trace by recompiling one TU against the supplied CMake build."""
import argparse
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
START = """  const int r20Entry = cctx.remRegBins;
  struct Observed { int left=0, above=0, rank=0, prefix=0, remainderPlusOne=0, cut=0; };
  std::array<Observed, 1 << MLS_CG_SIZE> r20Sites{};
"""
PREFIX = """    auto &r20 = r20Sites[scanPos - firstSigPos];
    r20.prefix = int(tcoeff);
    r20.cut = cutoffVal;
"""
EMIT = """
  if (cctx.tsIntervalRank())
  {
    static thread_local std::array<unsigned, 8> counts{};
    bool changed = false;
    for (int s = firstSigPos; s <= minSubPos; ++s)
      changed |= r20Sites[s-firstSigPos].rank != std::abs(int(coeff[cctx.blockPos(s)]));
    const unsigned key = (lastScanPosPass1 < minSubPos) + 2*(lastScanPosPass2 < lastScanPosPass1) + 4*changed;
    if (counts[key] < 12)
    {
      ++counts[key];
      const int p1 = std::max(0, lastScanPosPass1-firstSigPos+1);
      const int p2 = std::max(0, lastScanPosPass2-firstSigPos+1);
      std::fprintf(stderr,"R20_GROUP %d %d %d %d %d",r20Entry,cctx.remRegBins,minSubPos-firstSigPos+1,p1,p2);
      for (int s = firstSigPos; s <= minSubPos; ++s)
      {
        const auto &v = r20Sites[s-firstSigPos];
        std::fprintf(stderr," %d %d %d %d %d %d %d",std::abs(v.left),std::abs(v.above),
                     std::abs(int(coeff[cctx.blockPos(s)])),v.rank,v.prefix,v.remainderPlusOne,v.cut);
      }
      std::fputc('\\n',stderr);
    }
  }
"""


def insert(source, before, addition):
    if source.count(before) != 1:
        raise ValueError(f'Reader source layout changed at {before!r}')
    return source.replace(before,addition + before)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,default=ROOT/'build/r20')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    lib=ROOT/'source/Lib/DecoderLib'
    source=(lib/'CABACReader.cpp').read_text()
    fn=source.index('void CABACReader::residual_coding_subblockTS(')
    head,body=source[:fn],source[fn:]
    stop=body.index('\n}\n')
    body,tail=body[:stop],body[stop:]
    body=insert(body,'  int lastScanPosPass1 = -1;',START)
    third=body.index('//===== 3rd PASS')
    h,third=body[:third],body[third:]
    third=insert(third,'    if (tcoeff >= cutoffVal)',PREFIX)
    third=insert(third,'      tcoeff += (scanPos <= lastScanPosPass1)', '      r20.remainderPlusOne = rem+1;\n')
    third=insert(third,'    if(cctx.tsR15Active())', '    r20.rank = int(tcoeff);\n    cctx.neighTS(r20.left,r20.above,scanPos,coeff);\n')
    third=insert(third,'  cctx.finishTsR14SyntaxCG(',EMIT)
    build_reader(head+h+third+tail, args.build.resolve(), out)


def build_reader(source, build, out):
    lib=ROOT/'source/Lib/DecoderLib'
    path=out/'Reader.cpp'
    path.write_text(source)
    flags=(build/'source/Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()
    compile=['c++']
    for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS'):
        compile.extend(shlex.split(next(l.split('=',1)[1] for l in flags if l.startswith(key+' ='))))
    subprocess.run([*compile,'-I',str(lib),'-c',str(path),'-o',str(out/'Reader.o')],cwd=build,check=True)
    app=build/'source/App/DecoderApp'
    link=shlex.split((app/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
    link[link.index('-o')+1]=str(out/'DecoderApp')
    link.insert(link.index('-o'),str(out/'Reader.o'))
    subprocess.run(link,cwd=app,check=True)


if __name__ == '__main__':
    main()
