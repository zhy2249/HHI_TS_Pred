from eight import *
def src(n):
 s=(src7/n).read_text().replace('from seven import *','from eight import *')
 s=s.replace('wk=w7;dist=r7;srcdir=src7;take=tab7;export=save7','wk=work8;dist=pub8;srcdir=lab8;take=tab8;export=save8;tb=tb8')
 return s
def sub(s,*items):
 for a,b in items:
  assert a in s,a
  s=s.replace(a,b)
 return s
codes="codes={65535:'Current',567:'567',0xd687:'Edge4',0xd658:'Proj1',0xd688:'Proj4'}"
def generate():
 z=sub(src('replay7.cpp'),('fusion7.hpp','compact8.hpp'),('0xd687','0xd688'),('0xd685','0xd687'),('0xd646','0xd658'),('node5::Node<false,2> anchor','edge7::Fusion<2,0,true,false,true> anchor'),('edge7::Fusion<2,0,true,false,true> wide','path8::Reader8<true> wide'),('d6::Forecast<true> light','path8::Reader8<false> light'),('anchor.strength=3;anchor.load(path+"/path5/work");','anchor.load(path,2048);'),('wide.load(path,2048);','wide.load(path);'))
 put(lab8/'replay8.cpp',z)
 z=src('charge7.py');z=z[:z.index('codes=')]+codes+'\n'+z[z.index('source='):]
 z=sub(z,("path6/tables/bvi_bits","path7/tables/bvi_bits"),("('Current','567','C8','Fold16')","('Current','567','Edge4')"),("replay7","replay8"),("out[3]","out[2]"),("vsFold16","vsEdge4"),("beatFold16","beatEdge4"),("def step(i):","check8={(r['i'],r['label']):r for r in take('match_check')}\ndef step(i):"),("  bits=len(enc)*8","  if label.startswith('Proj'):assert x['digest']==check8[i,label]['digest']and abs(float(x['nominal'])-float(check8[i,label]['cost']))<.0001\n  bits=len(enc)*8"))
 put(lab8/'charge8.py',z)
if __name__=='__main__':generate()

def native():
 z=src('decoder7.cpp')
 z=sub(z,('fusion7.hpp','compact8.hpp'),('using Device=edge7::Fusion<2,0,true,false,true>;\nstatic unique_ptr<Device> m8;','using Large=path8::Reader8<true>;\nusing Light=path8::Reader8<false>;\nstatic unique_ptr<Large> m8;\nstatic unique_ptr<Light> m4;'),('0xd687','0xd688'),('D6-07','D6-08'),('if(id!=0xd688)','if(id!=0xd688&&id!=0xd658)'),('m8=make_unique<Device>();m8->load(".",2048,P4_CHECK,P8_CHECK);','if(id==0xd688){m8=make_unique<Large>();m8->load(".",P4_CHECK,P8_CHECK,Q4_CHECK);}\n else{m4=make_unique<Light>();m4->load(".",P4_CHECK,P8_CHECK,Q1_CHECK);}'),('fresh=true;m8->edge7::Body::begin(q);','fresh=true;if(m8)m8->edge7::EngineBody8::begin(q);else m4->edge7::EngineBody8::begin(q);'),('fresh=false;m8->reset();','fresh=false;if(m8)m8->reset();else m4->reset();'),('if(fresh){m8->edge.begin<0>(pending,m8->map);fresh=false;}\n return m8->query(curr,s);','if(m8){if(fresh){m8->edge.begin<0>(pending,m8->map);fresh=false;}return m8->query(curr,s);}\n if(fresh){m4->edge.begin<0>(pending,m4->map);fresh=false;}\n return m4->query(curr,s);'),(' m8->commit(y);',' if(m8)m8->commit(y);else m4->commit(y);'))
 put(lab8/'decoder8.cpp',z)
 z=src('build7.py')
 z=sub(z,[('D6-07','D6-08')][0],(",'uiCode!=0xD687' ",",'uiCode!=0xD688&&uiCode!=0xD658' ") if ",'uiCode!=0xD687' "in z else (",'uiCode!=0xD687')",",'uiCode!=0xD688&&uiCode!=0xD658')"),("""', '"Edge4"'""" if False else """,'\"Edge4\"'""", """,'stage2::current==0xD688?"Proj4":"Proj1"'"""),('Stage7VLC','Stage8VLC'),('decoder7.cpp','decoder8.cpp'),("'-I'+str(root/'path6/lab')","'-I'+str(root/'path7/lab'),'-I'+str(root/'path6/lab')"),("else wk/'Edge4.int'","else root/'path7/work/Edge4.int'"),("]+['-c',srcdir/","]+['-DQ'+m+'_CHECK='+stamp(wk/('Proj'+m+'.dat'))for m in ('1','4')]+['-c',srcdir/"),('Read07','Read08'))
 put(lab8/'build8.py',z)
if __name__=='__main__':native()

def native_verify():
 s=src('ctc7.py')
 s=s[:s.index('codes=')]+codes+'\n'+s[s.index('frozen='):]
 s=sub(s,("frozen=['Edge4'];labels=['Current','567','A4','P128','C8','Fold16']","frozen=['Proj1','Proj4'];labels=['Current','567','A4','Fold16','Edge4']"),("'Edge4':wk/'Read07'","'Edge4':root/'path7/work/Read07','Proj4':wk/'Read08','Proj1':wk/'Read08'"),("identities['P128']='0xD684'","identities['P128']='0xD684';identities['C8']='0xD685';identities['Fold16']='0xD646'"),("else root/'path4/work/ctc'","else root/'path7/work/ctc'/x['cid'].zfill(3)if l=='Edge4'else root/'path4/work/ctc'"),("path6/tables/ctc","path7/tables/ctc"),("path6/release/matrix6","path7/release/matrix7"),(sha(r7/'frozen.json'),sha(pub8/'frozen.json')),("dist/'matrix7.json'","dist/'matrix8.json'"),("replay7","replay8"),("labels[:6]","labels[:5]"),("assert len(out)==1","assert len(out)==2"),("if mode in ('Edge4'","if mode in ('Proj1','Proj4','Edge4'"))
 s=s.replace("assert len(index)==308","assert all(float(v['vsEdge4'])>0 for v in take('bvi_charges') if v['label']in frozen)\n assert len(index)==308")
 put(lab8/'ctc8.py',s)
 z=src('proof7.py').replace('from ctc7','from ctc8')
 z=sub(z,("added_readers=1,Edge4=res['Edge4']['stream'],Fold16=res['Fold16']['stream']","added_readers=2,Proj1=res['Proj1']['stream'],Proj4=res['Proj4']['stream']"),("('C8','Edge4','Fold16')","('Edge4','Proj1','Proj4')"),('c8_exact=1','edge4_exact=1'))
 a=z.index(' for name,reader,pattern');b=z.index('  u=file0(',a)
 z=z[:a]+''' for name,reader,pattern in [('Current','Proj1','expected D6-08 signal')]+[(k,'Proj4','expected unique SIR-D6-08 identity') for k in ['567','A4','Edge4','C8','Fold16','P128','Unknown']]+[('Proj1','567','model mismatch'),('Proj4','Edge4','expected unique SIR-D6-07 identity')]:
'''+z[b:]
 put(lab8/'proof8.py',z)
 z=src('rd7.py').replace("'P128','C8','Edge4','Fold16'","'Fold16','Edge4','Proj1','Proj4'").replace("['A4','P128','C8']","['A4','Fold16','Edge4']").replace("[('Edge4','Fold16')]","[('Proj4','Proj1')]")
 put(lab8/'rd8.py',z)
 z=src('time7.py').replace('ctc7','ctc8').replace("'C8','Fold16','Edge4'","'Edge4','Proj1','Proj4'").replace("tick('Fold16')","tick('Edge4')").replace("vsFold16","vsEdge4").replace("if not (db/","if not (tb8/")
 put(lab8/'time8.py',z)
 z=src('noise7.py').replace("['Edge4']","['Proj1','Proj4']").replace("('Edge4',)","('Proj1','Proj4')").replace("'Fold16'","'Edge4'").replace("'P128','C8','Edge4'","'Fold16','Edge4'")
 put(lab8/'noise8.py',z)
if __name__=='__main__':native_verify()

def tests():
 s=(src7/'verify7.py').read_text()
 z=s[s.index('def bvi():'):s.index("if __name__")]
 z=z.replace('rd7.','rd8.').replace('path6/tables','path7/tables').replace('matrix7.json','matrix8.json').replace("['Current','567','C8','Fold16']","['Current','567','Edge4']").replace("'vsFold16','Fold16'","'vsEdge4','Edge4'").replace("vsFold16","vsEdge4").replace("v['label'] =='Edge4'","v['label'] in ('Proj1','Proj4')").replace("take('negative'))==9","take('negative'))==10")
 put(lab8/'verify8.py',(lab8/'guard8.py').read_text()+'\n'+z+"\nif __name__=='__main__':controls();exact();check_new();bvi();ctc();timing();context_charge.calc(False);factors8.metrics(False);measure8.compute(False);audit8.judge(False);audit8.intervention(False)\n")
if __name__=='__main__':tests()

def sheet():
 s=src('book7.py').replace('style7','style8')
 z=s[:s.index(" page('单源")].replace("{'Fold16':1,'Edge4':0,'C8':2,'P128':3","{'Proj4':0,'Proj1':1,'Edge4':2,'Fold16':3").replace("vsFold16","vsEdge4").replace("对Fold16","对Edge4").replace("胜Fold16","胜Edge4").replace("beatFold16","beatEdge4")
 z+="""
 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))
 page('内存','全部固定参数、动态计数器和边界存储','单位 B。567 基数 22235 为同格式估算。对象大小含模型及对齐，数组动态分配另计。','方案 基数 继承权值 校准 边界参数 新路由 紧凑总量 路径状态 其余历史 上边界 对象 其中路由对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra #selector_obj',take('memory'))
 page('费用归因','相对 Edge4 的新增节省','正值为节省的百分点。CTC 分母为去除 SEI 的 Current，BVI 为原文件总长。whole 为对 Current 同点码量。','数据 方案 配置 片数 点数 名义 首帧名义 后续名义 载荷 文件 对Current 获益点 持平点','sample label cfg #clips #n %gain %first %later %payload %file %whole #win #ties',take('fee_total'))
 page('逐片费用','新增收益在时间上的分布','first 和 later 计名义增量，file 计真实文件差额。均对 Edge4。','数据 配置 片源 方案 名义 首帧 后续 载荷 文件 对Current','sample cfg seq label %gain %first %later %payload %file %whole',take('fee_clips'))
 page('分支','按实际发生位置归因','保留完整反馈历史。收费位置不能直接解释为独立使能收益。','数据 配置 方案 任务 增量 首帧贡献','sample cfg label unit %gain %initial',take('task_gain'))
 page('调用','每点路径状态开销','读与写分别计。axis 为单项差异，mix 为交互差异。','数据 配置 片名 QP 方案 事件 路径 读 写 单项 交互 限幅边界 均读','sample cfg seq #qp label #n #paths #read #write #axis #mix #sat ~avg',take('traffic'))
 page('独立消融','BVI 留出样本的同资源消融','正数为名义节省。固定权值屏蔽与相同预算重新选择是两种不同对照。','方案 配置 片源 点数 单项 纯交互 合用 协同 加入交互 对普通重选 对单项重选','label cfg #clips #n %single %cycle %both %interaction %addcycle %over_cell %over_haar',take('ablate_summary'))
 page('消融明细','冻结后 35 流的对照结果','单项和纯交互各自相对于同时关闭两类投影的版本。','配置 片源 QP 方案 单项 纯交互 合用 协同 加入交互 对普通重选 对单项重选','cfg seq #qp label %single %cycle %both %interaction %addcycle %over_cell %over_haar',take('ablate_points'))
 page('定额分配','开发集同资源试算','span 44 为普通地址，48 加单项对比，52 加交互。增量对 Edge4。','编号 预算 访问上限 模型空间 配置 名义增量 平均读 投影读 交互读 胜点 对普通重选','id #bytes #cap #span cfg %gain ~visits ~ratio ~joint #win %extra',take('fit_summary'))
 page('正交分解','开发集固定路径的差异投影','比较静态和在线、正交和简单正负号。费用按真实概率行计算，尚未写出码流。','方式 配置 增量 二次估计 系数贡献 胜点 最差点 最好点','op cfg %gain %quad %coef #wins %low %high',take('contrast_roll'))
 page('原上下文','Edge4 上下文更新八点筛查','每配置四片源，每片一个 QP。正值是相对 Edge4 的名义节省，未计入正式候选。','方案 配置 点数 对基础行 对567行 完整收益 基础变化率 最终变化率 胜点','mode cfg #n %raw %prior %gain %ulevel %flip #win',take('ctx_roll'))
 page('替代性','原慢窗与独立差值状态的重叠','前四列作用对同时关闭的参考。替代量为仅慢窗相对 Edge4。','片源 配置 QP 差值 慢窗 合用 交互 新增 替代','seq cfg #qp %offset %slow %both %interaction %extra %substitute',take('ctx_overlap'))
 page('旧模型对照','相同 44 短窗的名义节省','D4 只复用同窗口的历史预测费用。这里均按 Current 比特归一，不是 BD-rate。','方案 配置 点数 567 A4 D4 Edge4 本次候选','label cfg #n %567 %A4 %D4 %Edge4 %candidate',take('capacity8'))
 page('稳定性','每次去掉一片后重新计算均值','直接计算各参考的四点 BD-rate，再按片名等权进行留一分析。','方案 配置 参考 片数 均值 最低值 最高值 获益片数','label cfg ref #n %avg %lo %hi #win',take('stability'))
"""
 z+=s[s.index(" page('逐点码量差'"):]
 put(lab8/'book8.py',z)
 put(lab8/'style8.py',src('style7.py').replace('from seven import base7 as root','from eight import home as root').replace('D6-07','D6-08'))
if __name__=='__main__':sheet()
