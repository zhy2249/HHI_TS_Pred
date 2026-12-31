from six import *
last=root/'path5/lab'
def source(name):return (last/name).read_text().replace("from five import","from six import").replace("from ctc5 import","from ctc6 import")
def apply(z,names):
 for a,b in names:
  assert a in z,a
  z=z.replace(a,b)
 return z
def save6(f,s):
 put(srcdir/f,s)
def engine():
 z=apply(source("build5.py"),[("D6-05","D6-06"),('0xD685','0xD686'),('0xD645','0xD646'),('"C8"','"Drift16"'),('"C4"','"Fold16"'),('Stage5VLC','Stage6VLC'),('Read05','Read06'),("decoder5.cpp","decoder6.cpp"),("'-I'+str(root/'path4/lab')","'-I'+str(root/'path5/lab'),'-I'+str(root/'path4/lab')"),("stamp(wk/('H2_'+k+'.dat'))","stamp(wk/'Fold16.bin' if k=='4' else root/'path5/work/H2_8.dat')")])
 save6("build6.py",z)
 edits=[("intgate.hpp","trim.hpp"),("0xd685","0xd686"),("0xd645","0xd646"),("node5::Node<false,2>","d6::Forecast<false>"),("node5::Node<true,2>","d6::Forecast<true>")]
 z=apply(source("decoder5.cpp"),edits+[("D6-05","D6-06"),("m4->strength=3;",""),("m8->strength=3;",""),('"path5/work"','"."')])
 save6("decoder6.cpp",z)
 z=apply(source("replay5.cpp"),edits+[("0xd684","0xd685"),("a4x::Walker<false> anchor","node5::Node<false,2> anchor"),('anchor.load(path+"/path3/work");wide.strength=3;light.strength=3;', 'anchor.strength=3;anchor.load(path+"/path5/work");'),('wide.load(path+"/path5/work");light.load(path+"/path5/work");','wide.load(path);light.load(path);'),('if(code==0xd686)wide.begin','if(code==0xd685)anchor.begin(pos[now]);\n   if(code==0xd686)wide.begin')])
 save6("replay6.cpp",z)
codes="codes={65535:'Current',567:'567',0xd685:'C8',0xd686:'Drift16',0xd646:'Fold16'}"
def charge():
 z=source("charge5.py")
 z=z[:z.index('codes=')]+codes+"\nids={'Drift16':('Drift16',),'Fold16':('Fold16',)}\n"+z[z.index("source="):]
 z=apply(z,[("r['width']","r['label']"),("r['identity']","r['digest']"),('match_check','verify_check'),("path4/tables/bvi_bits","path5/tables/bvi_bits"),("wk/'nodes'","root/'path5/work/nodes'"),("P128","C8"),("replay5","replay6")])
 save6("charge6.py",z)
if __name__=='__main__':engine();charge()

def translate(s):
 return s.replace('C8','Drift16').replace('C4','Fold16').replace('L128','C8')
def examine():
 z=source('ctc5.py')
 z=z[:z.index('codes=')]+codes+'\n'+translate(z[z.index("frozen="):])
 # Read the original stored positions and maps only.
 z=apply(z,[('import node5','prior=root/"path5"'),('path4/tables/ctc','path5/tables/ctc'),("'C8':root/'path4/work/Read04'","'C8':prior/'work/Read05'"),("wk/'Read05'","wk/'Read06'"),("identities['C8']='0xD644'","identities['P128']='0xD684'"),("if l in ('P128','C8')else origin(x)","if l=='P128'else prior/'work/ctc'/x['cid'].zfill(3) if l=='C8' else origin(x)"),("ecacb093fd82300d51c2fe5f0281de50d1aac2928c9f2015a07a9fe554e9b281",sha(dist/'frozen.json')),("path4/release/matrix4","path5/release/matrix5"),("node_reader=sha(node5.exe),alignment=sha(wk/'order')","node_reader=old['node_reader'],alignment=old['alignment'],nodes=sha(prior/'tables/match.csv')"),("replay5","replay6"),("dist/'matrix5","dist/'matrix6"),("""leaf=w/'node';node5.get(cid,leaf,x,src,truth,d5/'work'/(x['case']+'.rich'))
 sync(leaf/'read.log')""","""leaf=prior/'work/ctc'/cid.zfill(3)/'node'
 q=next(u for u in read(prior/'tables/match.csv')if u['cid']==cid)
 assert q['case']==x['case'] and q['node']==sha(leaf/'node.data')and q['nodeLog']==sha(leaf/'read.log')""")])
 save6('ctc6.py',z)
 z=translate(source('proof5.py')).replace('D6-05','D6-06')
 z=apply(z,[("cap=w/'node'","cap=prior/'work/ctc'/cid.zfill(3)/'node'"),("p128_exact=1","c8_exact=1"),("('P128','Drift16','Fold16')","('C8','Drift16','Fold16')")])
 save6('proof6.py',z)
 save6('rd6.py',translate(source('rd5.py')))
 save6('time6.py',source('time5.py').replace('P128','C8').replace("'C8','C4','C8'","'C8','Fold16','Drift16'"))
 z=source('noise5.py').replace("'C8','C4'","'Drift16','Fold16'").replace("'P128'","'C8'").replace("'C8','L128'","'P128','C8'")
 save6('noise6.py',z)
if __name__=='__main__':examine()

def costs():
 z=source('credit5.cpp')
 a=z.index('   a4x::Walker');b=z.index('   double ordered',a)
 z=z[:a]+'''   Node<false,2> prev;d6::Forecast<false> big;d6::Forecast<true> small;
   prev.strength=3;prev.load(root+"/path5/work");big.load(root);small.load(root);
'''+z[b:]
 z=apply(z,[("intgate.hpp","trim.hpp"),("prev.reset();","prev.reset();"),("big.begin(p);","prev.begin(p);big.begin(p);"),("path5/tables","path6/tables"),("P128,rangeP128,C8,rangeC8,C4,rangeC4","C8,rangeC8,Drift16,rangeDrift16,Fold16,rangeFold16,fold_pre,fold_write,clamped,hit,abs_movement"),("unsigned n=0,changed=0;","unsigned n=0,changed=0,fold_write=0,clamped=0,hit=0,abs_movement=0;long double no_mean=0;"),
 ("    repeat+=big.hist.ongoing;",'''    repeat+=big.hist.ongoing;
    auto prior=e.role==37?0:big.sum[e.c];'''),("active+=!big.word.pass();",'''assert(big.row==q[2]);
    b.no_mean+=price[small.row][y];
    b.fold_write+=!small.word.pass()&&!(small.word.kind==1&&e.y&&s.val[12]!=7);
    if(e.role!=37){
     b.hit+=abs(big.sum[e.c])==32767;
     int d=min(q[2],511-q[2]);
     b.abs_movement+=abs(q[2]-q[3]);
     b.clamped+=abs(fix3::roundi(prior,9+max(0,7-len(d))))>min(24,(d+3)/4);
    }
    active+=!big.word.pass();'''),("}cost<<'\\n';","}cost<<','<<b.no_mean<<','<<b.fold_write<<','<<b.clamped<<','<<b.hit<<','<<b.abs_movement<<'\\n';")])
 save6('credit6.cpp',z)
 z=source('credit5.py').replace("'C8'","'Drift16'").replace("'P128'","'C8'").replace("'C4'","'Fold16'")
 z=apply(z,[("integer=pay('C8','Drift16','range')","integer=pay('C8','Drift16','range'),fold_only=pay('C8','fold_pre'),joint=pay('C8','Fold16')-pay('C8','Drift16')-pay('C8','fold_pre'),fold_integer=pay('C8','Fold16','range')"),("'later','integer')","'later','integer','fold_only','joint','fold_integer')"),("'later','integer']","'later','integer','fold_only','joint','fold_integer']"),("v['difference']=",'''v['fold_actual']=100*(int(before['bits'])-int(ctr[cid,'Fold16']['bits']))/den
  v['difference']='''),("+'","+'") if False else ("+['actual','order'","+['actual','fold_actual','order'"),("traffic.append(dict(**a,events=",'''ct=lambda k:sum(int(v[k])for v in table)
  assert ct('fold_write')==count('active')-count('repeat')
  traffic.append(dict(**a,fold_writes=ct('fold_write'),clamps=ct('clamped'),saturation=ct('hit'),steps=ct('abs_movement'),changed=ct('changed'),events=''')])
 save6('credit6.py',z)
if __name__=='__main__':costs()

def reports():
 z=source('verify5.py')
 z=z[z.index('def credit()'):z.index("if __name__")].replace('rd5.','rd6.').replace('matrix5','matrix6').replace('path4/tables','path5/tables')
 z=z.replace("'C8'","'Drift16'").replace("'C4'","'Fold16'").replace("P128","C8")
 z=apply(z,[("z['width']","z['label']"),("z['identity']","z['digest']"),("match_check","verify_check"),("out[i,'8']","out[i,'Drift16']"),("out[i,'4']","out[i,'Fold16']")])
 save6('verify6.py',(srcdir/'checks6.py').read_text()+'\n'+z+"\nif __name__=='__main__':guard();geometry();bvi();ctc();timing();credit()\n")
 z=source('book5.py')
 q=z[:z.index(" page('",z.index("take('bvi_bits')"))].replace("import style5","import style6").replace("{'C8':0,'C4':1,'P128':2,'L128':3","{'Fold16':0,'Drift16':1,'C8':2,'P128':3").replace("P128","C8").replace("'C8':2,'C8':3","'C8':2,'P128':3")
 extra=""" page('BVI两项分解','按片源等权的名义费用节省','相对 C8。路径项含配套重训和入口分档，交互已扣除单项。正值有利。','用途 配置 片数 点数 漂移修正 路径重构 两者合用 交互 写回减少 隐式起点 七级逃逸','part cfg #clips #n %drift %fold %full %joint %write_cut %implicit %escape',take('ab_roll'))
 page('模型对照','拟合与开发样本的独立对照','J1 至 J4 是重训对照。direct 使用完整状态，pass 不做均值约束。增量均相对 C8。','集合 配置 版本 点数 片数 名义节省 改行占比 状态峰值 胜点 最差点 最佳点','part cfg variant #n #clips %gain %change #peak #wins %worst %best',take('variants'))
 page('延迟写回','新增差值状态的延迟模拟','每个事件均推进队列。同一上下文已有未提交写入时算一次冲突。未对该对照计时。','集合 配置 点数 片数 延迟事件数 名义节省 冲突比例','part cfg #n #clips #delay %gain %conflict',take('queue_roll'))
 page('分支','按 N01 至 N09 和旁路归因','以实测 Current 总比特作分母。漂移和路径的贡献相对 C8，正值为节省。','分支 配置 567对Current C8对567 漂移修正 路径重构 合用 交互 漂移区间 合用区间','unit cfg %base %prev %gain %fold_only %light %joint %integer %fold_integer',take('credit_units'))
 page('语法归因','分任务的名义与区间费用变化','沿用整条真实历史，不能视为独立启用的收益。正值表示节省。','分支 编号 任务 配置 567对Current C8对567 漂移修正 路径重构 合用 交互 合用区间','unit key title cfg %base %prev %gain %fold_only %light %joint %fold_integer',take('credit_tasks'))
 page('留一片源','逐一移除一个片源并复算','CTC 为直接 BD-rate，BVI 为文件码量差除以原始文件比特。负值有利。','来源 配置 方案 参考 片源数 均值 留一最低 留一最高 获益片源','sample cfg label ref #clips %avg %min_loo %max_loo #win',take('stability'))
 page('存储','模型、历史与实际布局的字节数','net 不含 567。对象已含模型与运行缓存和对齐，不与其它列相加。','方案 权值文件 节点已含 校准 路由 严格小计 原历史 新状态 入口字节 节点缓冲 系数缓存 对象','label #fixed #static_node #cal #route #net #history #drift #entry #nodebuf #cache #object',take('memory'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
"""
 save6("book6.py",q+extra+z[z.index(" page('核验'"):])
 save6("style6.py",source("style5.py").replace('D6-05','D6-06'))
if __name__=='__main__':reports()
