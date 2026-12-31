"""A single bit-exact evaluation alternative for D1. Keep the same cells and costed syntax."""
from install103 import *
import fcntl
def generate():
    original=R/'versions/D1/HHI';old=R/'versions/E2/HHI'
    p=common/'E103Engine.cpp'
    src=(original/p).read_text().replace('revision[]="D1"','revision[]="F1"')
    f=src.index('// Three adjacent')
    g=src.index('unsigned State::full')
    src=src[:f]+'''// The same 96-bit word, read through a two-byte window.
// Position 93 ends on the last in-bounds byte, padding permits the extra read.
template<unsigned S> inline int term(unsigned offset,unsigned a){
  const unsigned pos=3*a, i=offset+(pos>>3);
  uint16_t pair;
#if defined(__BYTE_ORDER__) && (__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__)
  std::memcpy(&pair,cells+i,sizeof(pair));
#else
  pair=uint16_t(cells[i]+(unsigned(cells[i+1])<<8));
#endif
  return int(((pair>>(pos&7))&7u)<<S);
}
'''+src[g:]
    edits=[0,0]
    def rewriteCase(match):
        body=match.group()
        for found in list(re.finditer(r'    const uint16_t (q\d+)=uint16_t\(clip\((.*)\)\);',body)):
            x=found[1];key=r'\b'+x+r'\b'
            if len(re.findall(key,body))!=1+len(re.findall(key+r'<=\d+',body)):continue
            body=body.replace(found[0],f'    const int {x}=int({found[2]});')
            edits[0]+=1
        for found in list(re.finditer(r'    const uint16_t (q\d+)=uint16_t\(bits\((trail\.age\(\d+,p\.tick\))\)\);',body)):
            x=found[1];key=r'\b'+x+r'\b'
            if len(re.findall(key,body))!=1+len(re.findall(key+r'<=\d+',body)):continue
            body=body.replace(found[0],f'    const unsigned {x}={found[2]};')
            body=re.sub(key+r'<=(\d+)',lambda h:x+'<'+str(1<<int(h[1]))+'u',body)
            edits[1]+=1
        return body
    src=re.sub(r'  case \d+: \{\n[\s\S]*?\n  \}',rewriteCase,src)
    i=src.index('unsigned State::request(')
    j=src.index('\n}',i)
    inline=src[i:j+2].replace('unsigned State::request','unsigned request').replace('\n','\n  ')
    s=(original/dest/'State.h').read_text().replace('phase 15','phase 7')
    s=s.replace('unsigned request(unsigned ctx,unsigned raw,const BinProbModel_Std& prob);',inline)
    assert 'blocked='in s and min(edits)>0
    src=src[:i]+src[j+2:]
    for file,text in [(p,src),(dest/'State.h',s),(dest/'Node.h',(original/dest/'Node.h').read_text()),(dest/'Observation.h',(original/dest/'Observation.h').read_text())]:
        assert (W/file).read_text() in [text,(old/file).read_text()]
        put(file,text)
    write(R/'F1/version.json',json.dumps(dict(json.loads((R/'D1/version.json').read_text()),tag='F1',equivalent='D1',terminal_clips=edits[0],ages=edits[1]),indent=1))
    write(R/'F1/shape.csv',(R/'D1/shape.csv').read_text())
    sync()
def test():
    if not (R/'F1/decoded.csv').exists():
        generate()
        build('F1')
    a=rows(R/'F1/decoded.csv');b=rows(R/'D1/decoded.csv')
    assert len(a)==len(b)==48 and all(all(v[k]==w[k]for k in ['input','samples','case','md5']) for v,w in zip(a,b))
    target=R/'F1/comparison.json'
    if not target.exists():
        src=R/'segments/probe.yuv';cfg=W/'cfg';loc=R/'F1'
        bit=loc/'trial.bin'
        with tempfile.TemporaryDirectory(dir=loc)as tmp:
            y=P(tmp)/'enc.yuv';z=P(tmp)/'dec.yuv'
            log,_,_=exec_checked([checkapp('F1','EncoderApp'),'-c',cfg/'encoder_lowdelay_nx2High.cfg','-c',cfg/'per-sequence/RaceHorsesC.cfg','-i',src,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',bit,'-o',y],loc,'encoder.log')
            assert 'revision=F1 profile=1'in log
            anchor=next(x for x in rows(R/'serial/check.csv')if x['candidate']=='D1')
            assert sha(bit)==anchor['stream']and sha(y)==anchor['samples']
            for exe in ['DecoderApp','DecoderAnalyserApp']:
                log,_,_=exec_checked([checkapp('F1',exe),'-b',bit,'-o',z],loc,exe+'.log')
                assert 'revision=F1 profile=1'in log and log.count('(OK)')==2 and sha(z)==sha(y)
            write(target,json.dumps(dict(compatible='D1',stream=sha(bit),samples=sha(y),frames=2),indent=1));sync()
    from timing103 import run,loadcheck
    while loadcheck()or float(P('/proc/loadavg').read_text().split()[0])>1.6:time.sleep(6)
    run('equivalent',2,['Current','D1','F1','F1_0'])
if __name__=='__main__':
    for step in range(600):
        if (R/'fromzip/reencode.json').is_file():break
        if not step%12:print(time.asctime(),'waiting for completed serial sample',flush=True)
        time.sleep(10)
    assert (R/'fromzip/reencode.json').is_file() and len(rows(R/'serial/check.csv'))==22
    with (R/'exclusive-benchmark.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        test()

