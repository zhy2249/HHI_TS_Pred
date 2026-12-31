from finaldata import *
import statistics as st
def measure():
 a=list(csv.DictReader(open(R/'timing.csv')))
 assert len(a)==128
 rows=[]
 for m in '0123':
    pairs=[]
    for k in sorted(set(r['case']for r in a)):
        c=[r for r in a if r['case']==k and r['group']==m]
        assert len(c)==8 and len(set(r['stream']for r in c))==1 and len(set(r['core']for r in c))==1
        sec=[st.median(float(r['cpu'])for r in c if r['side']==s) for s in ['M1','integration']]
        pairs.append(sec)
        rows.append(dict(group=m,case=k,old_s=sec[0],new_s=sec[1],ratio=100*sec[1]/sec[0]))
    sec=list(map(sum,zip(*pairs)))
    rows.append(dict(group=m,case='total',old_s=sec[0],new_s=sec[1],ratio=100*sec[1]/sec[0]))
 writecsv(R/'rates.csv',rows)
def symbols(exe):
 text=subprocess.check_output(['nm','-S','-C',exe],text=True)
 assert 'cabacmodel::' not in text and 'CabacModelCollect'not in text
 h={}
 patterns={'encodeBin':'TBinEncoder<BinProbModel_Std>::encodeBin(','decodeBin':'TBinDecoder<BinProbModel_Std>::decodeBin(','limited':'e10::State::limited(','request':'e10::State::request(','temporal':'e10::State::temporal(','additive':'e10::State::additive('}
 for l in text.splitlines():
    for name,pat in patterns.items():
        if pat in l and '[clone'not in l:
            t=l.split();addr,size=[int(a,16)for a in t[:2]]
            s=subprocess.check_output(['objdump','-d','-C','--no-show-raw-insn',f'--start-address={addr}',f'--stop-address={addr+size}',exe],text=True)
            lines=[]
            for line in s.splitlines():
                mat=re.match(r'^\s*[a-f0-9]+:\s+(.+)',line)
                if not mat:continue
                body=mat[1].split('#')[0].strip()
                body=re.sub(r'0x[0-9a-f]+\(%rip\)','ADDR(%rip)',body)
                body=re.sub(r' [0-9a-f]+ <',' TARGET <',body)
                lines.append(body)
            h[name]=(size,len(lines),hashlib.sha256('\n'.join(lines).encode()).hexdigest())
 return h
def static():
 res=[]
 for m in range(4):
    for exe in ['EncoderApp','DecoderApp']:
        a=symbols(X/f'prod{m}'/'bin/release'/exe);b=symbols(program(m)/exe)
        assert a.keys()==b.keys()and a and ('encodeBin'if exe=='EncoderApp'else'decodeBin')in a
        for k,v in a.items():
            w=b[k]
            res.append(dict(group=m,app=exe,fn=k,old_bytes=v[0],new_bytes=w[0],old_lines=v[1],new_lines=w[1],normalized_equal=v[2]==w[2]))
 writecsv(R/'instructions.csv',res)
 print('instructions',len(res),sum(r['normalized_equal']for r in res))
if __name__=='__main__':measure();static()
