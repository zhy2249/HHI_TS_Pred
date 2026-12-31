from unify import *
def make():
 old=(p/'N1-N6-inventory/lab/template.html').read_text()
 styles=old.split('<style>')[1].split('</style>')[0]
 db=dict(all=combined('register'),six=combined('all_six'),current=combined('overview'),branch=combined('branch'),detail=combined('results'),pairs={})
 for q in combined('direct'):
  db['pairs'].setdefault(q['id'],{}).setdefault(q['base'],{})[q['cfg']]=[round(float(q[k]),7)for k in ('bd_611_pct','BQMall','Johnny')]+[int(q['wins'])]
 txt=r'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>N1–N6 · 消融查询</title><style>__STYLES__
.wrap{max-width:1570px}.panel{min-width:0}.six{display:grid;grid-template-columns:repeat(6,1fr);gap:9px;margin:0 0 16px}.six button{text-align:left;border-top:3px solid #07746a;line-height:1.6}.six b,.six strong{display:block}.six strong{font-size:16px;color:#006a65}.six small{display:block;font-size:12px}.six button[aria-pressed=true] *{color:white}.view{grid-template-columns:minmax(0,1.5fr) minmax(362px,1fr)}.scroll{max-height:59vh}.hint{font-size:13px;color:#536c7c;margin-bottom:13px}td:nth-child(2),th:nth-child(2){text-align:left}.mini{font-size:13px;white-space:normal;overflow-wrap:anywhere;max-width:195px}.detail table td,.detail table th{padding:7px}.btn{font-weight:bold;color:#066a63}.reaction{padding:8px 0;display:flex;gap:7px;flex-wrap:wrap}.reaction button{font-size:13px;min-height:31px;padding:4px 8px}.scroll td{padding:8px}.over{font-size:13px}.line{display:flex;justify-content:space-between;flex-wrap:wrap}
@media(max-width:1160px){.six{grid-template-columns:repeat(3,1fr)}.view{grid-template-columns:1fr}}@media(max-width:640px){.six{grid-template-columns:repeat(2,1fr)}}
</style></head><body>
<header><div class="wrap top"><div><div class="suptitle">HHI  /  NL1 + NL4   ·   2026-12-27</div><h1>六族查表消融</h1><p>重训练 Current 为基线。LB 与 RA 分开判断，原组三只开启对应语法。</p></div><div class="stats"><span><b>358</b>新增版本</span><span><b>685</b>全部记录</span><span><b>5,728</b>新增四点输入</span></div></div></header>
<main class="wrap"><div class="line"><h3>各族达标的查表总版</h3><span class="muted">数字依次为 LB / RA 的 6∶1∶1 BD-rate，负值节码</span></div><div class="six" id="cards"></div>
<div class="hint">N1 沿用历史。N4-全03 为新非时域版，旧 N4-全01 的 LB 对组三回退 0.0378%。卡片可跳至对应版本。两片短窗用于研发，不可相加推算六族合开收益。</div>
<div class="view"><section class="panel"><div class="controls"><select id="range" aria-label="范围" onchange="resetView()"><option value="new">本轮 358 版</option><option value="all">全部 685 版</option><option value="syntax">语法开关</option><option value="input">来源投影</option></select>
<select id="family" aria-label="任务" onchange="draw()"><option value="">全部任务</option></select><select id="kind" aria-label="类型" onchange="draw()"><option value="">全部类型</option><option value="全">全开</option><option value="单">单开</option><option value="合">部分联合</option><option value="减">删项</option><option value="对">对照</option></select>
<input type="search" id="query" placeholder="搜编号、输入、语法或模式码" aria-label="搜索" oninput="draw()"></div><div class="between"><b id="count"></b><span class="muted">点击编号查看直接增量和代码开关</span></div>
<div id="box" class="scroll"><table><thead><tr><th>编号</th><th>作用范围</th><th>LB BD</th><th>RA BD</th><th>LB 解码</th><th>RA 解码</th></tr></thead><tbody id="rows"></tbody></table></div>
<div class="between"><span id="pages"></span><div class="controls"><button onclick="page(-1)" id="prev">上一页</button><button onclick="page(1)" id="next">下一页</button></div></div><p class="muted">计时为实际程序相对 Current 的 CPU 比。空白表示未做整窗计时。NL1、NL4 在不同批次各自与重训练 Current 及组三测量。</p></section>
<aside id="detail" class="panel detail"></aside></div>
<details class="panel"><summary>如何解读这些实验</summary><p>主窗 BQMall、Johnny 两片等权。LB_HIGH 各从 64 起 32 帧。RA_HIGH 分别从 256 和 64 起 33 帧。Johnny 的 RA 是附加条件。QP 22、27、32、37。固定原始 RDO 和重建。主窗曾用于模型开发。</p><p>语法开关保留原表，选定语法以外使用 Current。来源消融保留表的地址结构，用 BVI-DVC 重新估计可用条件对应的表值。来源增量只说明固定模型结构下的作用。总版对删项版为负数表示加入该项有利。</p><p>本轮新增候选均有真实整数重放、逆解和两配置各三帧的前缀原生解码。计时范围另含原生整窗解码。原生复编码为五个总版的裁剪短窗。历史结果保持原测量范围。未启动全帧测试。</p></details>
</main>
<script type="application/json" id="content">__DATA__</script><script>
const $=k=>document.getElementById(k),d=JSON.parse($('content').textContent),by=Object.fromEntries(d.all.map(x=>[x.id,x])),extra=Object.fromEntries(d.current.map(x=>[x.id,x])),heads=d.six.filter(x=>x.cfg==='LB').map(x=>x.id),sx=Object.fromEntries(d.six.map(x=>[x.id+x.cfg,x]));
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),p=(x,t=false)=>x==null||x===''?'—':'<span class="'+(t?'':+x<0?'good':+x>0?'bad':'')+'">'+(+x>0&&!t?'+':'')+Number(x).toFixed(t?2:4)+'%</span>';
const titles=['','编码树划分','块跳过','残差标志','末非零位置','系数幅值','合并语法'];
let sel='N6-全01',list=[],current=0;
function jump(v){$('range').value=extra[v]?'new':'all';$('family').value=v.slice(0,2);$('kind').value='';$('query').value='';sel=v;draw()}
function resetView(){$('family').value='';$('kind').value='';$('query').value='';draw()}
function draw(){
 const q=$('query').value.toLowerCase().trim(),fa=$('family').value,ty=$('kind').value,r=$('range').value||'new';
 list=d.all.filter(x=>(r==='all'||extra[x.id]&&(r==='new'||x.part.includes(r==='syntax'?'语法':'来源')))&&(!fa||x.id.startsWith(fa))&&(!ty||x.id[3]===ty)&&[x.id,x.series,x.model,x.enabled,x.switch,x.key,x.SPS].join(' ').toLowerCase().includes(q));
 let i=list.findIndex(x=>x.id===sel);if(i<0){i=0;sel=list[0]?.id||''}current=Math.floor(i/36);render()
}
function page(dir){current+=dir;sel=list[36*current].id;render()}
function choose(id){sel=id;const y=$('box').scrollTop;render();$('box').scrollTop=y}
function render(){
 $('cards').innerHTML=heads.map(k=>'<button aria-pressed="'+(k===sel)+'" onclick="jump(\''+k+'\')"><b>'+k+' · '+titles[+k[1]]+'</b><strong>'+Number(by[k].LB).toFixed(4)+'% / '+Number(by[k].RA).toFixed(4)+'%</strong><small>'+esc(by[k].series)+' · '+esc(by[k].model)+'</small></button>').join('');
 $('count').textContent=list.length+' 条记录';$('pages').textContent=list.length?(current+1)+' / '+Math.ceil(list.length/36):'没有匹配记录';$('prev').disabled=!current;$('next').disabled=(current+1)*36>=list.length;$('box').scrollTop=0;
 $('rows').innerHTML=list.slice(36*current,36*(current+1)).map(x=>'<tr class="'+(sel===x.id?'chosen':'')+'"><td><button onclick="choose(\''+x.id+'\')">'+x.id+'</button><small>'+esc(x.series)+' · '+esc(x.part)+'</small></td><td class="mini">'+esc(x.model)+'<small>'+esc(x.enabled)+'</small></td><td>'+p(x.LB)+'</td><td>'+p(x.RA)+'</td><td>'+p(x.LB_CPU,true)+'</td><td>'+p(x.RA_CPU,true)+'</td></tr>').join('');
 if(!sel){$('detail').textContent='可选择全部 685 版查看历史编号。';return}
 const x=by[sel],r=d.pairs[sel]||{},a=extra[sel],tag='G3-'+sel.slice(0,2),s=Object.keys(r);
 let t='<span class="tag">'+x.id+'</span><h2>'+titles[+sel[1]]+' · '+esc(x.model)+'</h2><p>'+esc(x.enabled)+'</p><div class="reaction">'+(x.full===sel?'':('<button onclick="jump(\''+x.full+'\')">对应完全版 '+x.full+'</button>'))+'</div>';
 if(s.length)t+='<div class="compare"><h3>直接比较</h3><select id="ref" onchange="contrast()">'+s.map(k=>'<option value="'+esc(k)+'">'+esc(k)+' '+esc(by[k]?.model||'')+'</option>').join('')+'</select><div id="cmp"></div></div>';
 else if(sx[sel+'LB'])t+='<p>直接对同族组三　'+p(sx[sel+'LB'].vs_g3)+' / '+p(sx[sel+'RA'].vs_g3)+'</p>';
 else t+='<p class="muted">历史登记。原轮直接对照见上轮清单。</p>';
 const v=[['类型',x.role+' · '+x.part],['模式码',x.switch],['宏',x.macro],['身份',x.SPS],['版本键',x.key],['模型',x.model_B?x.model_B+' B':'—'],['查表',a?a.tables+' 张，单次最多 '+a.max_tables+' 张':''],['覆盖',a?'参考像素 '+a.pixels+'，标签图 '+a.labels+'，运动 '+a.motion:''],['说明',x.notes]];
 $('detail').innerHTML=t+'<dl class="desc">'+v.filter(z=>z[1]).map(z=>'<dt>'+esc(z[0])+'</dt><dd>'+esc(z[1])+'</dd>').join('')+'</dl>';
 if(s.length){$('ref').value=x.full===sel?tag:'Current';contrast()}
}
function contrast(){
 const id=$('ref').value,cmp=d.pairs[sel][id];
 $('cmp').innerHTML='<table><thead><tr><th>对 '+esc(id)+'</th><th>LB</th><th>RA</th></tr></thead><tbody>'+['两片等权','BQMall','Johnny','胜点'].map((v,i)=>'<tr><td>'+v+'</td>'+['LB','RA'].map(c=>'<td>'+(i===3?cmp[c][i]+'/8':p(cmp[c][i]))+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
}
$('family').innerHTML+=titles.slice(1).map((q,i)=>'<option value="N'+(i+1)+'">N'+(i+1)+' '+q+'</option>').join('');draw()
</script></body></html>'''
 (folder/'N1-N6.html').write_text(txt.replace('__STYLES__',styles).replace('__DATA__',json.dumps(db,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')))
if __name__=='__main__':make()

