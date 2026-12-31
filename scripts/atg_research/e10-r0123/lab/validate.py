from design import *
s1=p/"e10-st1"
full_names={'R0':'Frozen-R0','H':'History-H','R1':'BVI-R1'}
binaries={}
def exe(z,g,app='DecoderApp'):
 if z=='Slim':return root/'light'/app
 if z=='Current':return ab/'bin/Current'/app
 if z=='off':return root/'bin/DecoderOff'
 if z in full_names:return root/'bin'/f'{z}_{g}'/app
 return root/'bin'/app
def imageof(z,g,t,k):
 if z=='Slim':return directory('R3',3,7)/(k+'.bin')
 return Path(cases[k]['file']) if z in ('Current','fallback','off')else directory(z,g,t)/(k+'.bin')
def title(z,g,t):return name(z,g,t)if z not in ('Current','fallback','off')else z
def measure(path,r,k,z,g,t,core,what,expected,recon=False):
 app=exe(z,g);src=imageof(z,g,t,k)
 if app not in binaries:binaries[app]=sha(app)
 m=title(z,g,t);stem=str(r)+'_'+m
 val=dict(case=k,cfg=cat[k]['config'],title=cat[k]['sequence'],qp=cat[k]['qp'],stage=z,group=g,task=t,method=m,core=core,round=what,idx=r,app=binaries[app],stream=expected)
 stamp=path/(stem+'.ok')
 if stamp.exists():
  v=rd(stamp);assert all(v[f]==y for f,y in val.items())and sha(path/(stem+'.log'))==v['log'];return v
 assert sha(src)==expected
 cmd=[app,'-b',src,'--SEIDecodedPictureHash=1'];f=path/(stem+'.yuv')
 if recon:cmd+=['--OutputBitDepth=10','-o',f]
 usage=run(cmd,path,stem,core)
 text=(path/(stem+'.log')).read_text(errors='replace')
 if z in full_names:
  assert f"ER1 control model={full_names[z]} "in text and f'identity=0x{mid(z,g,t):04X}'in text
 elif z in ['Current','off','fallback']:assert 'ER1 model='not in text
 else:assert f"ER1 model=ER1 sampling=unified mode={g*10+t} identity=0x{mid(z,g,t):04X}"in text
 dig=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)
 assert dig==cases[k]['md5']and len(dig)==int(cat[k]['frames'])
 saved=''
 if recon:
  saved=sha(f)
  prior=next(q for q in rows(s1/'tables/decoded.csv')if q['case']==k and q['method']=='Current')
  assert prior['recon']==saved and prior['stream']==cat[k]['source']
  f.unlink()
 row=dict(**val,verified=len(dig),**usage,recon=saved,log=sha(path/(stem+'.log')))
 put(stamp,row);return row
def check_fixed():
 points=idx(read('r1_points'),'case','method')
 allrows=[]
 for g in (3,2,1):
  while not(root/f'G{g}/ready.json').is_file():time.sleep(4)
  def worker(ix):
   out=[]
   for z in ['R1','R0','H']:
    for t in [0,7,1,6,4,2,5,3]:
     for k in list(cat)[ix::2]:
      th=points[k,name(z,g,t)]
      rec=t in (0,7)and ((k=='LB_BQMall_s64_f32_q32'and ix==list(cat).index(k)%2)or k=='RA_Johnny_s64_n33_q32')
      out.append(measure(root/'checks'/k,g,k,z,g,t,(2,8)[ix],'fixed',th['digest'],rec))
      if len(out)%48==0:log('verified',g,ix,len(out),z,t)
   return out
  with cf.ThreadPoolExecutor(2)as pool:v=sum(pool.map(worker,[0,1]),[])
  write(tables/f'verification_G{g}.csv',v);allrows+=v
  log('done',g,len(v))
 write(tables/'verified.csv',allrows)
if __name__=='__main__':check_fixed()
