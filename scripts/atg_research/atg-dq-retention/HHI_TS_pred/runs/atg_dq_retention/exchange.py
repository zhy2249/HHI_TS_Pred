from hold import *
def generate():
 s=(R/'Twin.h').read_text()
 s=s[:s.index('    if(j>0')] + r'''    // Triple read as high, middle, low. All three sites are disjoint across triples.
    if(j>0&&j<L&&j%3==1&&value(j+1)+value(j-1)==1){
       const bool high=value(j+1)!=0;
       // If the companion would be a DC-only MTS/NST, omit that pair.
       if(!(j==1&&j+1==L&&v==0&&tu.mtsIdx[COMP_Y]!=MtsType::DCT2_DCT2)){
          const int a=state>>1,mid=state&1;
          const int i=high?j+1:j-1,l=high?j-1:j+1;
          auto &src=buff.buf[scan[i].idx];auto &dst=buff.buf[scan[l].idx];
          const int s0=src>=0?1:-1;
          int left=center(2-a),right=center(2-(a^(v&1)));
          int old=high?left:right,bed=high?right:left;
          ret::require(std::abs(src)==old&&dst==0,57);
          ++hits[high?0:1];
          if(mode!=5)dst=(mode==2||mode==4?-1:1)*s0*((bed+8)/16);
          if(mode==1||mode==2||mode==5){
             src=s0*std::max(1,old-(old+8)/16);
             if(v){
                auto &y=buff.buf[scan[j].idx];const int x0=center(2*v-mid),x1=center(2*v-1+mid);
                int h=(std::abs(x1-x0)+8)/16*(x1<x0?-1:1);
                ret::require(std::abs(y)==x0||std::abs(y)>=32767,58);
                y=(y>=0?1:-1)*std::clamp(x0+h,1,32767);
             }
          }
       }
    }
''' +s[s.index('    state=((state&1)'):]
 (R/'Exchange.h').write_text(s)
 (R/'MeasureExchange.h').write_text((R/'MeasureTwin.h').read_text().replace('"Twin.h"','"Exchange.h"'))
def change(n,s):
 return mutate(n,s).replace('"Twin.h"','"Exchange.h"').replace('"MeasureTwin.h"','"MeasureExchange.h"')
def launch(k):
 q=R/'control2'/k;q.mkdir(exist_ok=True,parents=True)
 base=R/'validation'/k
 o=jsonfile(base/'lock.json')
 app=R/'Exchange';cmd=[str(app)]+o['cmd'][1:]
 if not(q/'region.bin').exists():(q/'region.bin').symlink_to(R/'anchors'/k/'region.bin')
 lock=dict(case=k,app=sha(app),cmd=cmd,current=cat[k]['sha256'],modes=['transfer_plus','transfer_minus','new_plus','new_minus','observed_only'])
 out=q/'lock.json'
 if out.exists():assert jsonfile(out)==lock
 else:out.write_text(json.dumps(lock,indent=1))
 if not(q/'trial.bin').exists():
    with open(q/'enc.log','wb')as f:subprocess.run(cmd,cwd=q,check=True,stdout=f,stderr=subprocess.STDOUT)
 for a in ['trial.bin','rec.yuv','paths.csv','visits.csv']:assert sha(q/a)==sha(base/a),a
 lock.update(hash=sha(q/'trial.bin'),recon=sha(q/'rec.yuv'),table=sha(q/'paths.csv'),visits=sha(q/'visits.csv'),twins=sha(q/'twins.csv'))
 (q/'receipt.json').write_text(json.dumps(lock,indent=2));print(k,'matched',flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:
    generate()
    with ThreadPoolExecutor(4)as pool:
        a=[pool.submit(make,n,m,change,'Exchange')for n,m in [('TrQuant','Common'),('DepQuant','Common'),('IntraSearch','Encoder'),('InterSearch','Encoder')]]
        for z in a:z.result()
    cwd=build/'source/App/EncoderApp';q=shlex.split((cwd/'CMakeFiles/EncoderApp.dir/link.txt').read_text());q[q.index('-o')+1]=str(R/'Exchange')
    q[q.index('-o'):q.index('-o')]=[str(R/('Exchange_'+n+'.o'))for n in ('TrQuant','DepQuant','IntraSearch','InterSearch')]
    subprocess.run(q,cwd=cwd,check=True)
 if 'go'in sys.argv:
    with ThreadPoolExecutor(2)as pool:list(pool.map(launch,hold))
