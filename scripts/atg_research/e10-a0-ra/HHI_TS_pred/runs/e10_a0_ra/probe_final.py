import re, subprocess, pathlib as pl, shlex, sys
P=pl.Path
v=sys.argv[1]
repo=P(v).resolve()
td=P('diag').resolve()
td.mkdir(exist_ok=True)
p=repo/'source/Lib/CommonLib/ContextModelling.cpp'
s=p.read_text()
def add(k,r):
 global s
 assert s.count(k)==1
 s=s.replace(k,k+r)
add('pair.secondary = nearest[1 - side] ? nearest[1 - side] : next[side];',r'''
  fprintf(stderr,"P,%d,%u,%d,%d,%d,%d,%d,%d\n", sl.m_poc,sl.m_uiTLayer,pair.primary?pair.primary->m_poc:-1,
      pair.secondary?pair.secondary->m_poc:-1,sl.m_iAssociatedIRAPPOC,sl.m_eNalUnitType,
      sl.m_numRefIdx[RPL0]?sl.getRefPOC(RPL0,0):-1,sl.m_numRefIdx[RPL1]?sl.getRefPOC(RPL1,0):-1);''')
add('base=motionBaseline(*p,other,info,idx);',r'''
      fprintf(stderr,"M,%d,%d,%d,%d,%d,%d,%d\n",sl.m_poc,int(info.interDir),int(idx),base,p->m_poc,other?other->m_poc:-1,info.sliceIdx);''')
add('dx5[j]=scale5(mvx);dy5[j]=scale5(mvy);',r'''
    fprintf(stderr,"D,%d,%d,%d,%d,%d,%d,%d,%d\n",sl.m_poc,int(idx),base,int(span),mvx,mvy,dx5[j],dy5[j]);''')
f=td/(v+'.cpp')
f.write_text(s)
obj=f.with_suffix('.o')
flags=(repo/('build/vscode-r' if v=='check3' else 'build')/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make').read_text()
par=[a for line in flags.splitlines() if re.match('CXX_(DEFINES|INCLUDES|FLAGS) = ',line) for a in shlex.split(line.split(' = ')[1])]
subprocess.run(['/usr/bin/c++',*par,'-c',str(f),'-o',str(obj)],check=True)
for target in ['DecoderApp']:
 work=repo/('build/vscode-r' if v=='check3' else 'build')/'source/App'/target
 cmd=shlex.split((work/f'CMakeFiles/{target}.dir/link.txt').read_text())
 cmd[cmd.index('-o')+1]=str(td/(v+target))
 cmd.insert(cmd.index('-o'),str(obj))
 subprocess.run(cmd,check=True,cwd=work)
