from nine import *
def src(k):
 return (lab8/k).read_text().replace('from eight import *','from nine import *').replace('wk=work8;dist=pub8;srcdir=lab8;take=tab8;export=save8;tb=tb8','wk=work9;dist=pub9;srcdir=lab9;take=tab9;export=save9;tb=tb9')
def sub(z,*args):
 for k,v in args:
  assert k in z,k
  z=z.replace(k,v)
 return z
def codes(z):
 return sub(z,('0xd688','0xd689'),('0xd658','0xd659'),('0xd687','0xd688'))
def labels(z):return z.replace('Proj4','Flow8').replace('Proj1','Flow4').replace('Edge4','Proj4')
def build():
 s=codes(src('replay8.cpp'))
 s=sub(s,('compact8.hpp','flat9.hpp'),('edge7::Fusion<2,0,true,false,true> anchor','path8::Reader8<true> anchor'),('path8::Reader8<true> wide','edge7::Flat9<false,false> wide'),('path8::Reader8<false> light','edge7::Flat9<true,false> light'),('anchor.load(path,2048);','anchor.load(path);'),('wide.load(path);light.load(path);','wide.boot(path);light.boot(path);'))
 put(lab9/'replay9.cpp',s)
 z=labels(codes(src('charge8.py')))
 z=sub(z,('replay8','replay9'),("path7/tables/bvi_bits","path8/tables/bvi_bits"),("take('match_check')","take('verified_check')"),("startswith('Proj')","startswith('Flow')"))
 put(lab9/'charge9.py',z)
 z=src('decoder8.cpp').replace('0xd688','0xd689').replace('0xd658','0xd659')
 z=sub(z,('compact8.hpp','flat9.hpp'),('path8::Reader8<true>','edge7::Flat9<false,false>'),('path8::Reader8<false>','edge7::Flat9<true,false>'),('D6-08','D6-09'),('->load(".",P4_CHECK,P8_CHECK,Q4_CHECK)','->boot(".",Y8_CHECK,P8_CHECK,Q4_CHECK)'),('->load(".",P4_CHECK,P8_CHECK,Q1_CHECK)','->boot(".",Y4_CHECK,P8_CHECK,Q4_CHECK)'),('->edge7::EngineBody8::begin(q)','->edge7::DirectEngine<false,false>::begin(q)'))
 z=z.replace('m4->edge7::DirectEngine<false,false>','m4->edge7::DirectEngine<true,false>')
 put(lab9/'decoder9.cpp',z)
 z=src('build8.py');z=sub(z,('D6-08','D6-09'),('0xD688','0xD689'),('0xD658','0xD659'),('"Proj4":"Proj1"','"Flow8":"Flow4"'),('Stage8VLC','Stage9VLC'),('Read08','Read09'),("'-I'+str(root/'path7/lab')","'-I'+str(root/'path8/lab'),'-I'+str(root/'path7/lab')"))
 b=z.index("+['-DP'+");e=z.index("+['-c',srcdir/'decoder8.cpp'",b)
 z=z[:b]+'''+['-DP8_CHECK='+stamp(root/'path7/work/Edge4.int'),'-DQ4_CHECK='+stamp(root/'path8/work/Proj4.dat'),'-DY4_CHECK='+stamp(wk/'F40.dat'),'-DY8_CHECK='+stamp(wk/'F80.dat')]'''+z[e:].replace('decoder8.cpp','decoder9.cpp')
 put(lab9/'build9.py',z)
if __name__=='__main__':build()

def verify_native():
 z=src('ctc8.py');a=z.index('codes=');b=z.index('decoders=')
 z=z[:a]+labels(codes(z[a:b])).replace("'Fold16','Proj4'","'Edge4','Proj4'")+z[b:]
 z=sub(z,("'Proj4':wk/'Read08','Proj1':wk/'Read08'","'Proj4':root/'path8/work/Read08','Flow8':wk/'Read09','Flow4':wk/'Read09'"),("identities['P128']='0xD684'","identities['P128']='0xD684';identities['Edge4']='0xD687'"),("else root/'path7/work/ctc'","else root/'path8/work/ctc'/x['cid'].zfill(3)if l=='Proj4'else root/'path7/work/ctc'"),("path7/tables/ctc.csv","path8/tables/ctc.csv"),('path7/release/matrix7.json','path8/release/matrix8.json'),('vsEdge4','vsProj4'),(sha(pub8/'frozen.json'),sha(pub9/'frozen.json')),('replay8','replay9'),("dist/'matrix8.json'","dist/'matrix9.json'"),("if mode in ('Proj1','Proj4'","if mode in ('Flow4','Flow8','Proj4'"))
 put(lab9/'ctc9.py',z)
 z=labels(src('proof8.py')).replace('ctc8','ctc9').replace('edge4_exact','proj4_exact').replace('D6-08','D6-09').replace('D6-07','D6-08').replace("'A4','Proj4','C8'","'A4','Proj4','Edge4','C8'")
 put(lab9/'proof9.py',z)
 put(lab9/'rd9.py',labels(src('rd8.py')).replace('Fold16','Edge4'))
 put(lab9/'time9.py',labels(src('time8.py')).replace('ctc8','ctc9').replace("tb8/","tb9/"))
 put(lab9/'noise9.py',labels(src('noise8.py')).replace('Fold16','Edge4'))
if __name__=='__main__':verify_native()

def measure():
 z=src('charge_sites.cpp')
 z=sub(z,('compact8.hpp','flat9.hpp'),('Reader8<wide> p;p.load(root);edge7::Fusion<2,0,true,false,true> old;old.load(root,2048);','edge7::Flat9<!wide,false> p;p.boot(root);Reader8<true> old;old.load(root);'),('f.start[k]','old.filter.start[k]'),('f.addr[base+j]','old.filter.addr[base+j]'),('wide?"Proj4":"Proj1"','wide?"Flow8":"Flow4"'),('path8/tables/','path9/tables/'))
 put(lab9/'sites9.cpp',z)
 z=src('measure8.py').replace('from compress8 import methods','tab8=tab9;save8=save9').replace('Edge4','Proj4')
 put(lab9/'measure9.py',z)
if __name__=='__main__':measure()

def reports():
 s=src('verify8.py')
 z=s[s.index('def bvi():'):s.index('if __name__')]
 z=labels(z).replace('rd8.','rd9.').replace("path7/tables","path8/tables").replace("matrix8.json","matrix9.json").replace("take('negative'))==10","take('negative'))==11")
 put(lab9/'verify9.py',(lab9/'guard9.py').read_text()+'\n'+z+"\nif __name__=='__main__':guards();mathchecks();bvi();ctc();timing();impact9.investigate(False);audit9.calc(False);measure9.compute(False)\n")
 s=src('book8.py').replace('style8','style9')
 z=s[:s.index(" page('内存")].replace("order={'Proj4':0,'Proj1':1,'Edge4':2,'Fold16':3","order={'Flow8':0,'Flow4':1,'Proj4':2,'Edge4':3").replace('vsEdge4','vsProj4').replace('对Edge4','对Proj4').replace('胜Edge4','胜Proj4').replace('beatEdge4','beatProj4')
 z+="""
 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('费用来源','相对 Proj4 的名义、载荷和文件节省','正数表示节省，分母为 Current 总比特。CTC 不含 SEI，BVI 包含 SEI。whole 直接与 Current 比较。','范围 版本 配置 片数 点数 名义 首帧 后续 载荷 文件 对Current 胜点 平点','sample label cfg #clips #n %gain %first %later %payload %file %whole #win #ties',take('fee_total'))
 page('分支','增量收费位置','沿用完整状态历史，只是增量出现的位置。正数为相对 Proj4 的节省。','范围 配置 版本 分支 增量 首帧','sample cfg label unit %gain %initial',take('task_gain'))
 page('测量负担','访问和活跃路径','公共 567 成本未扣除，表中记录的是附加路径机制的逻辑访问。','样本 配置 片源 QP 方案 事件 路径 读取 写入 差量 交互 饱和 每事件读','sample cfg seq #qp label #n #paths #read #write #axis #mix #sat ~avg',take('traffic'))
 page('后续影响','各坐标一次写入对未来的影响','曲率加权的线性化导数平方和。immediate 为下一完整路径的占比，不能视为码率节省。','样本 坐标 下一路径 折扣未来 全部未来 本坐标占比 一步占比 活跃更新入口','part #coord ~read1 ~read075 ~readall %fraction %immediate #coverage',take('depth'))
 page('压紧对照','同初始化池的简化前后','数值距离、仅下一次与完整后续的读出对照。正数是开发集名义节省，均相对 Proj4。','版本 配置 点数 节省 结构 系数 旁路 行变化 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('matched_score'))
 page('反馈比较','六种更新方式','T16_结构号_轮次_反馈倍率。倍率 128 表示使用训练方案，0 表示冻结参数后关掉新增写入。','版本 配置 点数 名义增量 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('final_score'))
 page('读出比较','读出与后继更新的联合模型','D16_编号_轮次_方式。128 为正常，0 为关闭写回，−1 为关闭条件读出。','版本 配置 点数 名义增量 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('project_score'))
 page('写入压紧','相同 D6 网络的不同写入表示','D6exact 作为未压紧参照。shift 为只量化偏置，数值为相对 Proj4 的名义节省。','版本 配置 点数 节省 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('joint9_score'))
 page('候选选择','压紧后直接读取的原型','F80P4 和 F40P4 分别为 Flow8 和 Flow4。按开发源平均相对 Proj4 的名义节省。','版本 配置 点数 节省 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('packed_score'))
 page('留出消融','35 个历史复核流的名义对照','先用相同权值关闭两个用途，再分别对照重新训练和压紧。正值为对应增量节省。','配置 输入 片源 仅读 仅写 联合 交互 对单写重训 压紧影响 对普通压紧 对Proj4','cfg #n #clips %read %write %both %joint %vs_independent %compressed %vs_ordinary %vsProj4',take('effects'))
 page('逐流消融','Flow8 的效果归因','对单写重训采用双方压紧前的权值。压紧只改变写入值。','配置 片源 QP 仅读 仅写 联合 交互 对单写重训 压紧影响 对普通压紧 对Proj4','cfg seq #qp %read %write %both %joint %vs_independent %compressed %vs_ordinary %vsProj4',take('isolated'))
 page('高容量对照','相同窗口的 567、A4 与 D4 名义费用','D4 沿用历史同窗口记录。均为名义节省，未混入 BD-rate。','方案 配置 片数 点数 567 A4 D4 Proj4 候选','label cfg #clips #n %567 %A4 %D4 %Proj4 %candidate',take('capacity8'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
"""
 z+=s[s.index(" page('逐点码量差'"):]
 put(lab9/'book9.py',z)
 put(lab9/'style9.py',src('style8.py').replace('from eight import home as root','from nine import r9 as root').replace('D6-08','D6-09'))
if __name__=='__main__':reports()
