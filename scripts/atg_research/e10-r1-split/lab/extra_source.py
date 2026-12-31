from tally import *
plus=root/'plus';extra=plus/'HHI'
def create():
 q=spec(211,'X7','后验交叉',each([3,3,3,3,2,3]),'仅 N5 沿用 W1，N1～4 和 N6 用联合表')
 assert q['route'] not in {x['route']for x in allm} and q['sps']=='0xC8D3'
 write(tables/'x7_mode.csv',[q])
 put(plus/'plan.md','''# X7 后验复核

主窗和补窗已观察，冻结上述 210 版。N5 单项在四个配置窗口都有利，N4 在两个 LB 片组损失，故只做一次 N5-B 替代，其他仍采用 C 六项。直接比较 Current、C 六项、X3、X5。两组样本均作为开发观察，不能用于宣称独立泛化。无训练，未更改旧路由。
''')
 f=(lab/'host.py').read_text()
 for a,b in [('base=E/','proj=root/"plus"/"HHI";base=E/'),("a=get('base_models')+get('cross_models')","a=get('base_models')+get('cross_models')+get('x7_mode')"),('len(a)==210','len(a)==211'),('MODE 201','MODE 211'),('MODE>210','MODE>211'),('unsigned limit=210;','unsigned limit=211;')]:f=replace(f,a,b)
 ns={'__name__':'fd2_optional_extension'}
 exec(compile(f,'fd2_optional_extension','exec'),ns);ns['install']()
 left=[k.relative_to(proj)for k in (proj/'source').rglob('*')if k.is_file()and sha(k)!=sha(extra/k.relative_to(proj))]
 assert sorted(s.name for s in left)==['CommonDef.h','TypeDef.h']
 assert rows(extra/'FD2-modes.csv')[:210]==rows(proj/'FD2-modes.csv')
 write(tables/'x7_changes.csv',[dict(path=str(v),before=sha(proj/v),after=sha(extra/v)) for v in left+[Path('FD2-modes.csv')]])
 print('extension',q,flush=True)
if __name__=='__main__':create()
