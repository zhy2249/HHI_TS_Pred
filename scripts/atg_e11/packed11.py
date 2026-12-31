"""Build a standalone byte-addressed projection from an audited Front model."""
from tree11 import *
from prune11 import fixed
def code(tag,name):
    d=R/'Front'/name;seed=R/'versions/T1/HHI'
    base=R/'versions/T1'
    info=json.loads((base/'identity.json').read_text())
    assert sha(seed/'E11-SHA256SUMS')==info['pack']
    # Keep the complete verified observation and CABAC implementation unchanged.
    for row in (seed/'E11-SHA256SUMS').read_text().splitlines():
        h,s=row.split('  ',1)
        if not s.startswith('source/')or s.endswith('E11Engine.cpp'):continue
        assert sha(W/s)==h,s
    _,sig=load(tag,'Front',name)
    k=int(name[1:]);record=next(x for x in rows(R/'Front/resources.csv')if int(x['kib'])==k)
    image=d/'decision.rom';data=image.read_bytes()
    assert sha(image)==record['sha'] and len(data)==int(record['size'])
    assert data[:1362]==(R3/'resource/E2.family').read_bytes()
    head=struct.unpack('<21I20iHI',data[1362:fixed]);assert head[-2]==sig
    tail=data[fixed:]
    assert len(tail)==head[20]
    body=intro(tag,sig)
    body+='static constexpr uint32_t offsets[]={'+','.join(map(str,head[:21]))+'};\n'
    body+='static constexpr int bias[]={'+','.join(map(str,head[21:41]))+'};\n'
    body+='alignas(64) static constexpr uint8_t stream[]={\n'+''.join('  '+','.join(map(str,tail[j:j+24]))+',\n'for j in range(0,len(tail),24))+'};\n'
    ref=(seed/common/'E11Engine.cpp').read_text()
    body+=ref[ref.index('unsigned State::request'):ref.index('   int sum=0;')]
    body+=r'''
   int sum=bias[g];
   // A root stores the number of internal nodes. Internal nodes and leaves are
   // individually preorder-numbered. Advancing past m splits skips m+1 leaves.
   for(unsigned base=offsets[g];base<offsets[g+1];){
      const unsigned n=stream[base++];
      const uint8_t* b=stream+base;
      unsigned i=0,j=0;
      for(;;){
         const uint8_t* p=b+4*i;
         const unsigned w=p[0]+(unsigned(p[1])<<8)+(unsigned(p[2])<<16)+(unsigned(p[3])<<24);
         const unsigned m=(w>>25)&31u;
         const unsigned right=f[w&511u]>((w>>9)&65535u);
         i+=1+right*m;
         j+=right*(1+m);
         if((w>>(30+right))&1u){
            const uint8_t* leaf=b+4*n+2*j;
            const int v=leaf[0]+256*int(leaf[1]);
            sum+=v>=32768?v-65536:v;
            break;
         }
      }
      base+=6*n+2;
   }
'''
    body+=ref[ref.index('   const int value=(sum+8)>>4;'):]
    put(common/'E11Engine.cpp',body)
    meta=dict(tag=tag,phase='Front',model=name,sps=sig,design='preorder',trees=int(record['trees']),bytes=len(data),nodes=int(record['splits']),rom=sha(image))
    write(R/tag/'version.json',json.dumps(meta,indent=1));shutil.copyfile(d/'shape.csv',R/tag/'shape.csv')
def project(name,tag):
    if (R/tag/'decoded.csv').exists():return
    if not (R/'versions'/tag/'identity.json').exists():
        code(tag,name);sync();build(tag)
    assemble(tag,'Front',name)
if __name__=='__main__':
    while not (R/'Front/extra/means.csv').is_file():time.sleep(4)
    # Core hardware budget and the smallest predeclared size crossing 1.15% on development.
    # T1 remains a separately frozen high-precision comparison. Record all results.
    project('p8','P1')
    dev=rows(R/'Front/dev/means.csv')
    good=[int(v['method'][1:])for v in dev if v['category']=='CE'and float(v[BD[-1]])<=-1.15]
    chosen=min([n for n in good if n>8]or [64])
    project('p'+str(chosen),'P2')

