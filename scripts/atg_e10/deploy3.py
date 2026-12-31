from export_bound import *
def deploy():
    export('U3',1)
    h=(U/'Mode.h').read_text()
    h=h.replace('inline bool uses(unsigned m,unsigned){return m!=0;}','''// Structural mode has no access to reference samples, motion or error pulses.
inline bool uses(unsigned m,unsigned bits){
  constexpr unsigned structural=P|H|S|F|K|R;
  return m!=0 && (m!=4 || (bits&structural)!=0);
}''')
    write(U/'Mode.h',h)
    src=(A/'E10/State.h').read_text().replace('if(uses(mode,H|A))memory.observe(c,r,y);','''if(mode==4){
      memory.last=uint16_t(r);memory.history=(memory.history<<16)|(2+2*c+y);++memory.tick;
    }else if(mode) memory.observe(c,r,y);''')
    write(U/'State.h',src)
    for g in range(20):
        for cut,_ in readmatrix('U3','syntax',g):
            assert all(not(112<=k<128 or 176<=k<250 or k>=282)for k,v in cut)
    # All per-packet tests in syntax are explicitly checked to obey this read restriction.
    # A branch in Node.h avoids sampleBase and projectScale in that profile.
    write(U/'Profiles.md','''# E10 U3

实验主开关在上一级 TypeDef.h。JVET_BJUT_ATG_E10 为 0 时不编码实验语法，正整数为默认档。没有外部权重依赖。运行时变量 HHI_ATG_E10 只能选择当前构建支持的档。清除其它 HHI_ATG_E* 设置。实验解码器读取 SPS 第 7 号扩展位及随后的 16 位标识。无标识自动按 Current 解码。独立原版程序不支持实验码流。

|档|名称|标识|读取参考像素|额外误差累计|
|---|---|---|---|---|
|0|Current|无|无额外读取|无|
|1|deep|0x6d01|是|是|
|2|budget|0x6d02|是|是|
|3|light|0x6d03|是|是|
|4|syntax|0x6d04|否|否|

均固定原始概率更新。常规位在组内从 48 重新开始，六个二值条件同时确定一个三整数映射。各映射依次更新本次事件的状态，最后仅请求一次 9 位概率行。配置限已经核验的 LB_HIGH，单层、单 tile、单 slice、WPP 关闭、固定 QP。实验标识不能与 A0 或 U2 交叉使用。''')
    sync()
if __name__=='__main__':deploy()
