from pathlib import Path as P
src=P('lab/replay_bound.cpp').read_text().replace('int st=b.state(f,g,count);','int st=a.inter ? b.state(f,g,count):48;')
src=src.replace('s=clamp(s+t.d,t.l,t.u);tests+=6;','s+=t.d;tests+=6;').replace('return s;','return clamp(s,0,96);')
P('lab/vr.cpp').write_text(src)
