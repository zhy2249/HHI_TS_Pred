from ledger import *
a=root/'builds/universal';w=a/'build/vscode-r';folder=root/'tests/audit';folder.mkdir(exist_ok=True)
lib=a/'source/Lib/CommonLib'
src=lib/'ContextModelling.cpp';p=folder/src.name;o=p.with_suffix('.o')
prog=folder/'AuditApp'
def build():
 s=src.read_text()
 s=replace(s,'namespace e10 {\n#if ST2_SCHEMA == 3','''namespace e10 {
#if ST2_SCHEMA == 3
struct ST2Audit{
 unsigned long long node=0,contacts=0,resid=0,band=0,modes=0;
 ~ST2Audit(){
   FILE *f=std::fopen("read.txt","w");
   if(f){std::fprintf(f,"%llu %llu %llu %llu %llu %zu %zu %zu %zu\\n",node,contacts,resid,band,modes,sizeof(State),sizeof(View),sizeof(Evidence),sizeof(Memory));std::fclose(f);}
 }
} reads;
''')
 for key,v in [('  const unsigned stmask=s.mode/32;','node'),('    ++e.pieces[edge];','contacts'),('    const unsigned band=spanOf(*u,fill);','band')]:
  s=replace(s,key,'++reads.'+v+';\n'+key)
 for key,v in [('unsigned typeOf(const CodingUnit &cu)','modes'),('inline unsigned residual(const CodingUnit &cu)','resid')]:
  s=replace(s,key+'\n{',key+'\n{\n  ++reads.'+v+';')
 put(p,s)
 flags=w/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
 args=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 run(['g++','-I'+str(lib),*args,'-c',p,'-o',o],folder,'compile',10)
 loc=w/'source/App/DecoderApp'
 args=shlex.split((loc/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 args[args.index('-o')+1]=str(prog);args.insert(args.index('-o'),str(o))
 subprocess.run(args,cwd=loc,check=True)
def check():
 out=[];s1=rows(root.parent/'e10-st1/tables/audit.csv')
 for k,t in cases.items():
  if t['role']!='test':continue
  jobs=[(15,-1)]
  if int(t['qp'])==37 and t['seq']=='BQMall':jobs.extend([(1,12),(2,0),(4,2),(8,10),(15,18)])
  for mask,g in jobs:
   h=folder/k/label(mask,g);exe=srcfile(k,mask,g)
   run([prog,'-b',exe,'--SEIDecodedPictureHash=1'],h,'audit',10)
   assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(h/'audit.log').read_text())==t['md5']
   fields='nodes edges residuals bands P_modes state_B view_B evidence_B history_B'.split()
   r=dict(zip(fields,map(int,(h/'read.txt').read_text().split()),strict=True))
   prev={e['method']:e for e in s1 if e['case']==k}
   assert r['nodes']==int(prev['S']['nodes'])
   assert r['edges']==(int(prev['S']['contacts'])if mask&10 else 0)
   assert r['residuals']==(int(prev['S']['residuals'])if mask&2 else 0)
   assert r['bands']==(int(prev['F']['bands'])if mask&8 else 0)
   if not(mask&4):assert r['P_modes']==0
   out.append(dict(case=k,mask=mask,scope=g,**r))
   log('checked',k,mask,g,r['state_B'])
 write(tables/'access.csv',out)
if __name__=='__main__':
 build();check()
