from seven import *
def src(file):
 return (srcdir/file).read_text().replace("from six import *","from seven import *\nwk=w7;dist=r7;srcdir=src7;take=tab7;export=save7;tb=db")
def edit(z,items):
 for a,b in items:
  assert a in z,a
  z=z.replace(a,b)
 return z
codes="codes={65535:'Current',567:'567',0xd685:'C8',0xd646:'Fold16',0xd687:'Edge4'}"
def record():
 z=edit(src('replay6.cpp'),[("trim.hpp","fusion7.hpp"),("d6::Forecast<false> wide","edge7::Fusion<2,0,true,false,true> wide"),("wide.load(path)","wide.load(path,2048)"),("0xd686","0xd687"),("0xd687,0xd646","0xd646,0xd687")])
 put(src7/'replay7.cpp',z)
 z=src('charge6.py')
 z=z[:z.index('codes=')]+codes+"\n"+z[z.index("source="):]
 z=z[:z.index("reference=")]+z[z.index("known="):]
 z=edit(z,[("path5/tables/bvi_bits","path6/tables/bvi_bits"),("  if label in ids:assert x['digest']==reference[(i,)+ids[label]],label\n",""),("replay6","replay7"),("('Current','567','C8')","('Current','567','C8','Fold16')"),('vsC8','vsFold16'),('beatC8','beatFold16'),('out[2]','out[3]'),("ThreadPoolExecutor(1)","ThreadPoolExecutor(2)")])
 put(src7/'charge7.py',z)
if __name__=='__main__':record()

def native():
 z=src('decoder6.cpp').replace('trim.hpp','fusion7.hpp').replace('static bool light;','')
 z=z[:z.index('static unique_ptr')]+'''using Device=edge7::Fusion<2,0,true,false,true>;
static unique_ptr<Device> m8;
static node5::Position pending{};
static bool fresh=false;
'''+z[z.index('static Event'):]
 z=z[:z.index(' if(id==0xd686)')]+''' if(id!=0xd687)throw runtime_error("not a D6-07 stream");
 m8=make_unique<Device>();m8->load(".",2048,P4_CHECK,P8_CHECK);
 current=id;started=true;
}
void supply(const node5::Position&q){
 pending.x=q.x;pending.y=q.y;pending.w=q.w;pending.h=q.h;pending.channel=q.channel;
 fresh=true;m8->edge7::Body::begin(q);
}
void reset(){
 if(!started)throw runtime_error("missing D6-07 SPS");
 fresh=false;m8->reset();'''+z[z.index('curr={};previous={}'): ]
 z=edit(z,[('return light?m4->query(curr,s):m8->query(curr,s);','if(fresh){m8->edge.begin<0>(pending,m8->map);fresh=false;}\n return m8->query(curr,s);'),('if(light)m4->commit(y);\n else m8->commit(y);','m8->commit(y);')])
 put(src7/'decoder7.cpp',z)
 z=src('build6.py')
 a=z.index(" for a,b in");b=z.index(" put(wk/'Stage",a)
 z=z[:a]+''' for a,b in [('D6-02','D6-07'),('uiCode!=0xD638&&uiCode!=0xD634','uiCode!=0xD687'),('stage2::current==0xD638?"Flux8":"Mix4"','"Edge4"')]:
  assert a in v;v=v.replace(a,b)
'''+z[b:]
 z=edit(z,[('Stage6VLC','Stage7VLC'),("decoder6.cpp","decoder7.cpp"),("Read06","Read07"),("'-I'+str(root/'path5/lab')","'-I'+str(root/'path6/lab'),'-I'+str(root/'path5/lab')"),("wk/'Fold16.bin' if k=='4' else root/'path5/work/H2_8.dat'","root/'path6/work/Fold16.bin' if k=='4' else wk/'Edge4.int'")])
 put(src7/'build7.py',z)
if __name__=='__main__':native()

def ctc():
 z=src('ctc6.py')
 z=z[:z.index('codes=')]+codes+'\n'+z[z.index('frozen='):]
 z=edit(z,[("frozen=['Drift16','Fold16']","frozen=['Edge4']"),("'C8']+frozen","'C8','Fold16']+frozen"),("'Drift16':wk/'Read06','Fold16':wk/'Read06'","'Fold16':root/'path6/work/Read06','Edge4':wk/'Read07'"),("else prior/'work/ctc'","else root/'path6/work/ctc'/x['cid'].zfill(3)if l=='Fold16'else prior/'work/ctc'"),('Drift16','Edge4'),("path5/tables/ctc.csv","path6/tables/ctc.csv"),("path5/release/matrix5.json","path6/release/matrix6.json"),('labels[:5]','labels[:6]'),('replay6','replay7'),("dist/'matrix6.json'","dist/'matrix7.json'"),("assert len(out)==2","assert len(out)==1"),(sha(dist/'frozen.json'),sha(r7/'frozen.json'))])
 put(src7/'ctc7.py',z)
 z=edit(src('proof6.py'),[("from ctc6","from ctc7"),('Drift16','Edge4'),("added_readers=2","added_readers=1"),('D6-06','D6-07'),("('567','Edge4'","('567','Edge4'"),("('C8','Fold16'","('C8','Edge4'"),("('A4','Fold16'","('A4','Edge4'"),("('Fold16','P128','expected unique SIR-D6-04 identity')","('Fold16','Edge4','expected unique SIR-D6-07 identity'),('Edge4','Fold16','expected unique SIR-D6-06 identity')")])
 put(src7/'proof7.py',z)
 put(src7/'rd7.py',src('rd6.py').replace('Drift16','Edge4'))
 put(src7/'time7.py',src('time6.py').replace('ctc6','ctc7').replace("Drift16","Edge4").replace("tick('C8')","tick('Fold16')").replace('vsC8','vsFold16'))
 put(src7/'noise7.py',src('noise6.py').replace("['Drift16','Fold16']","['Edge4']").replace("('Drift16','Fold16')","('Edge4',)").replace("'C8'","'Fold16'").replace("'P128','Fold16']","'P128','C8','Fold16']"))
if __name__=='__main__':ctc()

def check():
 z=(srcdir/'verify6.py').read_text()
 z=z[z.index('def bvi():'):z.index("if __name__")]
 z=z.replace('path5/tables','path6/tables').replace('matrix6','matrix7').replace('vsC8','vsFold16').replace("('vsFold16','C8')","('vsFold16','Fold16')").replace("['Current','567','C8']","['Current','567','C8','Fold16']").replace("in ('Drift16','Fold16')","=='Edge4'").replace('rd6.','rd7.').replace("take('negative'))==8","take('negative'))==9")
 z=z[:z.index(' out={(')]+z[z.index(' for i,vs'):];z=z[:z.index("  assert d['Drift16']")]+z[z.index("  for r in vs:"):]
 put(src7/'verify7.py',(src7/'sanity7.py').read_text()+'\n'+z+"\nif __name__=='__main__':guard();test_select();bvi();ctc();costs7.perform();timing()\n")
 z=src('book6.py').replace('style6','style7')
 z=z[:z.index(" page('BVI两项")].replace("{'Fold16':0,'Drift16':1","{'Fold16':1,'Edge4':0").replace("vsC8","vsFold16").replace("对C8","对Fold16").replace("胜C8","胜Fold16")
 z+="""
 page('单源检验','九种来源及共享维数','开发集各项单开，分母取原 BVI 文件码量。增量为正表示节省。','来源 模型 配置 点数 覆盖 名义增量 二阶估算 胜点','source model cfg #n %cover %gain %ideal #win',take('roll7'))
 page('两侧共享','左、上边界的互补和重叠','同一量化秩的左右对照，add 为共用读出，both 分别读出。交互用后者扣掉两个单项。','信息 维数 配置 左 上 合用共读 合用分读 交互 分读胜点 点数','type #k cfg %west %north %add %both %interaction #win #n',take('jointq'))
 page('读出接入','开发集真实预测行的名义费用','one 为冻结版，count 是使用计数归一的输出修正，raw 为未按证据量归一。','模式 配置 点数 名义增量 胜点 最差点 最好点 改行比例 旁路转入','model cfg #n %gain #win %worst %best %touch %transfer',take('rollfusion'))
 page('实际增量','名义费用、载荷和文件长度','全部增量相对 Fold16，按各自 Current 比特归一。总量为对 Current 的同点节省百分比。','样本 配置 点数 片源 名义 首帧名义 后续名义 载荷 文件 总量','sample cfg #n #clips %nominal %initial %later %payload %actual %total',take('value'))
 page('分支','按 N01 至 N09 和旁路归因','以各自 Current 总比特作分母，节省相对 Fold16。各语法路径均保持完整。','样本 配置 分支 片数 名义增量 首帧 后续','sample cfg unit #clips %saved %initial %follow',take('transfer'))
 page('诊断','实际调用次数','read 为每次节点内任务首次读出次数。terms 为产生节点摘要所含的任务项。','样本 配置 片名 QP 事件 改行 任务读出 有效节点 写回节点 摘要项 边界写槽 旁路转入增减','sample cfg seq #qp #events #changed #read #nodes #published #terms #slots #extra',take('traffic'))
 page('留一片源','每次删去一个片源重新平均','CTC 为直接 BD-rate，BVI 为相对指定方案的文件差额除以原始文件比特。负值有利。','来源 配置 参考 片源数 均值 留一最低 留一最高 获益片源','sample cfg ref #clips %avg %min_loo %max_loo #win',take('stability'))
 page('存储','冻结模型与计算对象的字节数','net 含新增表与继承的校准、路由常数，不含 567。front 是运行时单独分配的上边界。','方案 原权值文件 校准 路由 本轮新表 紧凑小计 原历史 漂移状态 对象 上边界','label #fixed #cal #route #added #net #history #drift #object #front',take('memory7'))
"""
 a=src('book6.py')
 z+=a[a.index(" page('逐点码量差'"):]
 put(src7/'book7.py',z)
 put(src7/'style7.py',src('style6.py').replace("D6-06","D6-07").replace("from six import r0 as root","from seven import base7 as root"))
if __name__=='__main__':check()
