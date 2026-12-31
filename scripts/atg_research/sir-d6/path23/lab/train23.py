from sparse23 import *
designs=['shared','cheap','eight','variable']
def start23():
 w=[];labels=[]
 for tag in designs:
  axes=np.fromfile(work23/(tag+'.u8'),'u1').reshape(47,-1)
  s=np.fromfile(work23/(tag+'.state'),'<f4').reshape(2,-1)
  for id in [0,1]:
   ctrl=s[id,:-384].reshape(47,3,32)
   vals=np.zeros((47,3,16))
   keys=np.full((47,16),255,'u1')
   for t,row in enumerate(axes):
    for j,k in enumerate(row):
     a,b=divmod(int(k),32)
     if not any(row[:j]%32==b):vals[t,0,j]=ctrl[t,0,b]
     vals[t,a+1,j]=ctrl[t,a+1,b];keys[t,j]=k
   w.append(np.r_[vals.flatten(),s[id,-384:]])
   labels.append(keys)
 for name,a in [('sparse.f32',np.array(w,'<f4')),('routing.keys',np.array(labels,'u1'))]:
  with (work23/name).open('wb')as f:f.write(a.tobytes());f.flush();os.fsync(f.fileno())
def grad():
 s=(lab23/'grad23.cpp').read_text()
 s=s.replace('uint16_t mask[47];','uint8_t mask[47][16];').replace('start.f32','sparse.f32').replace('masks.u16','routing.keys').replace('m.seekg(94*id);m.read((char*)mask,94);','m.seekg(sizeof(mask)*id);m.read((char*)mask,sizeof mask);')
 s=s.replace('if((mode==2&&a==0)||(mode==3&&a==2)){', '''int slot=w.mask[t][j];bool dup=false;
   for(int i=0;i<j;i++)dup|=(w.mask[t][i]&31)==(slot&31);
   if(slot==255||(a==0&&dup)||(a&&slot/32!=a-1)){''')
 s=s.replace('auto base="gradient_"','auto base="pulse_"')
 s=s.replace('src[j].assign(data.data[u.offset+j],w.mask[g]);','''{
     auto&a=data.data[u.offset+j];auto&b=src[j];b.id=a.id;b.raw=a.raw;b.target=a.target;b.fine=a.fine;
     for(int k=0;k<16;k++)b.f[k]=w.mask[g][k]==255?0:a.f[w.mask[g][k]&31];
    }''')
 s=s.replace('train(s,id/10,id%10,stoi(argv[1]))','train(s,id,id%2,stoi(argv[1]))')
 put(lab23/'pulse23.cpp',s)
if __name__=='__main__':start23();grad()
