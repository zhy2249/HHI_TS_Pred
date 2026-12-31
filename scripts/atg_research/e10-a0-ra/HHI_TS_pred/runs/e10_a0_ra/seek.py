from pathlib import Path
import re,sys,subprocess,hashlib
for v in sys.argv[1:]:
 d=Path('tests',v+'_ra')
 assert (d/'sha256.txt').exists()
 data=(d/'v.bin').read_bytes()
 nals=[]
 for m in re.finditer(b'\x00\x00\x00?\x01',data):
  h,h2=data[m.end():m.end()+2]
  typ=((h>>3)&16)+(h&8)+(((h2&2)<<1) if h&1 else 0)+((h>>1)&3)
  nals.append((typ, m.start()))
 sps=[i for i,t in enumerate(nals) if t[0]==17]
 assert len(sps)==2 and sum(t[0]==26 for t in nals)==1
 j=sps[1]
 assert next(t[0] for t in nals[j:] if 8<=t[0]<16 or 24<=t[0]<28)==26
 print(v, nals[:j+4])
 cra=d/'from_cra.bin'
 cra.write_bytes(data[nals[j][1]:])
 dec=d/'from_cra.yuv'
 with (d/'from_cra.log').open('wb') as f:
  subprocess.run([str(Path(v,'bin/release/DecoderApp')),'-b',str(cra),'-o',str(dec),'--OutputBitDepth=10','--SEIDecodedPictureHash=1','--UpscaledOutput=2'],stdout=f,stderr=subprocess.STDOUT,check=True)
 orig=(d/'dec.yuv').read_bytes()[32*128*128*3:]
 frame=dec.read_bytes()
 parsed=(d/'from_cra.log').read_text(errors='replace')
 print(len(frame), len(orig),parsed.count('(OK)'), hashlib.sha256(frame).hexdigest())
 assert frame==orig and len(frame)==9*128*128*3 and parsed.count('(OK)')==9
