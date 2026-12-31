from pathlib import Path as P
import struct,numpy as np,subprocess,csv,re,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def u32(b,i):return struct.unpack_from('<I',b,i)[0]
rows=[]
for v in ['g0','g1','g2']:
 for name in ['EncoderApp','DecoderApp']:
  f=P(v,'bin/release',name)
  a=P('retain',v,name).read_bytes(); b=f.read_bytes();assert len(a)==len(b)
  assert re.search(r'build-id\s+NOTE\s+\S+\s+000368\s+000024',subprocess.check_output(['readelf','-SW',f],text=True))
  symbols=subprocess.check_output(['nm','-C',f],text=True)
  targets={int(l.split()[0],16)for l in symbols.splitlines()if 'Exception::operator<<' in l and l[0].isdigit()}
  assert targets
  diff=set(map(int,np.flatnonzero(np.frombuffer(a,'u1')!=np.frombuffer(b,'u1'))))
  # GNU build ID, 16-byte note header and SHA-1 in .note.gnu.build-id
  diff-=set(range(888,908))
  marks=[]
  while diff:
   i=min(diff)
   assert b[i-1]==190 and b[i+4]==232 and u32(a,i)+3==u32(b,i)
   addr=struct.unpack_from('<i',b,i+5)[0]+i+9
   assert addr in targets,hex(addr)
   marks.append(u32(b,i));diff-=set(range(i,i+4))
  print(v,name,len(marks),'diagnostic line offsets only',min(marks),max(marks))
  rows.append(dict(group=v,application=name,control_sha256=sha(a),release_sha256=sha(b),exception_line_changes=len(marks),offset=3,other_executable_changes=0))
with open('cert/controls.csv','w',newline='')as fp:
 x=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n');x.writeheader();x.writerows(rows)
