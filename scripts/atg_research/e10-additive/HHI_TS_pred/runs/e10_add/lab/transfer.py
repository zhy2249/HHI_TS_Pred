from pathlib import Path as P
s=P('lab/replay_bound.cpp').read_text()
s=s.replace('int s=48;', 'int s=0;').replace('s=clamp(s+t.d,t.l,t.u);','s+=t.d;').replace('return s;','return clamp((s+194)>>2,0,96);').replace('.bound','.add')
s=s.replace('f>>t.d>>t.l>>t.u;','f>>t.d;t.l=0;t.u=96;')
P('lab/replay.cpp').write_text(s)
