from metrics import *
def build():
 codes=['B8','H16','L4','D8','S4','LiteOnly']
 overall=[x for x in get('overall')if x['scope'] in ['audit','build','pooled']and x['model']in codes]
 p0=[{k:r[k]for k in ['model','split','cfg','seq','start','qp','gain','base','total','host_share']}for r in get('points')if r['model']in codes]
 a=json.dumps(dict(overall=overall,contrast=get('contrast'),edges=get('edges'),points=p0),ensure_ascii=False,separators=(',',':'))
 code=r'''<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SIR-D4 · 567 跨任务预测</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f6;color:#173746;font-family:system-ui,"Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}
header{background:#123343;color:white;padding:24px max(18px,calc(50vw - 570px))}header h1{font-size:25px;margin:7px 0 13px}header small{color:#8edecf}p{line-height:1.7;font-size:14px;margin:8px 0}
main{margin:18px auto;padding:0 14px;max-width:1170px}nav{display:flex;flex-wrap:wrap;gap:12px;padding:12px 0;align-items:center}
select{font:inherit;border-radius:7px;border:1px solid #c1d0d5;padding:8px 10px;background:white;color:inherit}
.card,section{padding:17px;background:white;border:1px solid #d7e0e2;border-radius:12px;min-width:0}section{margin:15px 0}
.card strong{display:block;color:#006859;font-size:26px}.card small,.note{color:#486673;font-size:13px}
.row{display:grid;gap:12px;grid-template-columns:repeat(4,1fr)}.pair{display:grid;grid-template-columns:5fr 6fr;gap:14px}h2{font-size:17px;margin:0 0 10px}
.flex{display:flex;align-items:center;gap:9px;margin:8px 0;font-size:13px}.fill{background:#edf3f6;height:14px;flex:1;overflow:hidden;border-radius:3px}.fill b{display:block;height:100%;background:#078578}.flex span{min-width:89px}.flex em{font-style:normal;min-width:74px;text-align:right}table{width:100%;border-spacing:3px;text-align:right;font-size:13px}th{font-weight:600}th,td{padding:5px}td:first-child,th:first-child{text-align:left}#heat td{padding:0}#heat button{display:block;border:0;border-radius:3px;width:100%;color:#102f3e;cursor:pointer;font:inherit;padding:8px 2px}#heat th{text-align:center}#heat{font-size:12px}#tip{background:#f4f7f8;padding:10px;min-height:66px}.scroll{overflow-x:auto}#cases tr:nth-child(odd){background:#f4f8fa}footer{margin:18px 0;font-size:13px;color:#486673}
@media(max-width:870px){.row{grid-template-columns:repeat(2,1fr)}.pair{display:block}.card{padding:12px}.card strong{font-size:21px}}
</style>
<header><small>SIR–D4　 /　567　 •　固定轨迹离线分析</small><h1>一份预测误差，哪些任务能再用？</h1><p>增量为 567 费用减去候选费用，按原重训练 Current 的整点比特归一。正值代表节省。未测实际 BD-rate 或解码时间。</p></header>
<main><nav>
<label>样本 <select id="set"><option value="audit">冻结留出 · 5 片名</option><option value="build">开发轮换 · 4 片名</option><option value="pooled">全部折外 · 多模型</option></select></label>
<label>配置 <select id="cfg"><option>LB</option><option>RA</option></select></label>
<label>读出 <select id="model"><option>B8</option><option>H16</option><option>L4</option><option>D8</option><option>S4</option><option value="LiteOnly">P4</option></select></label>
</nav>
<div id="cards" class="row"></div><section><h2>相同读取次数下的共享检验</h2><p id="ctr"></p></section>
<div class="pair"><section><h2 id="title1"></h2><p class="note">按接收事件计费，同一配置下的九个方向可以相加。</p><div id="bars"></div><p id="rest"></p></section>
<section><h2>固定 B8 · 跨方向的单独作用</h2><p class="note">行给出提供方，列给出接收方。移除指定来源后的费用变化，以千分之一个百分点为单位。正值为有用，负值为反向。各格不可直接相加。</p><div class="scroll"><table id="heat"></table></div><p id="tip"></p></section></div>
<section><h2>逐点名义增量</h2><div class="scroll"><table id="cases"></table></div></section>
<footer>LB_HIGH 32 帧 · RA_HIGH 33 帧 · 四个 QP 等权。留出集两种配置各 12 点，合计 5 个不同片名。原始资料来自已观察过的窗口。</footer></main>
<script>
const D=DATA_HERE,$=k=>document.getElementById(k),ns=Array.from({length:9},(_,j)=>'N0'+(j+1)),names=['块划分','合并','跳过','末位置','系数幅值','分量残差','预测与运动','变换量化控制','残差与系数'],pct=(v)=>Number(v).toFixed(4)+'%';
function paint(){
const set=$('set').value,cfg=$('cfg').value,m=$('model').value;
const r=D.overall.find(v=>v.scope===set&&v.cfg===cfg&&v.model===m)
$('cards').innerHTML=[['567 原有名义节省',pct(r.base)],['额外名义节省',pct(r.gain)],['合计名义节省',pct(r.total)],['改善点数',r.wins+' / '+r.n]].map(([k,v])=>'<div class="card"><small>'+k+'</small><strong>'+v+'</strong></div>').join('')
const ctr=D.contrast.find(v=>v.cfg===cfg&&v.split===set);
$('ctr').innerText=ctr?'独立模型节省 '+pct(ctr.within)+'，共享模型节省 '+pct(ctr.cross)+'，净增量 '+Number(ctr.net).toFixed(5)+' 个百分点。两者在 '+ctr.better+' / '+ctr.n+' 点上由共享胜出。此处是单独的配平对照。':'请分别选择冻结留出或开发轮换查看相同读取数对照。'
$('title1').innerText=(m==='LiteOnly'?'P4':m)+' · 九个方向的额外贡献';
$('bars').innerHTML=ns.map((s,i)=>'<div class="flex"><span>'+s+' '+names[i]+'</span><div class="fill"><b style="width:'+100*Math.abs(r[s])/Math.max(...ns.map(k=>Math.abs(r[k])))+'%;background:'+(r[s]>=0?'#078578':'#c56f3e')+'"></b></div><em>'+pct(r[s])+'</em></div>').join('')
$('rest').innerText='N04、N05、N09.5 合计贡献 '+pct(r.triangle)+'，其他任务合计贡献 '+pct(r.rest)+'。';
const a=D.edges.filter(z=>z.cfg===cfg&&z.split===set),max=Math.max(...a.map(x=>Math.abs(x.drop))),hot=a.slice().sort((x,y)=>Number(y.drop)-Number(x.drop))[0]
function tip(x){$('tip').innerText=x.source+' '+names[ns.indexOf(x.source)]+' → '+x.reader+' '+names[ns.indexOf(x.reader)]+'　关闭后名义费用改变 '+(+x.drop).toFixed(6)+' 个百分点，改变 '+Number(x.changed).toLocaleString()+' 个概率行。'}
$('heat').innerHTML='<tr><th>↓ →</th>'+ns.map(s=>'<th>'+s+'</th>').join('')+'</tr>'+ns.map(s=>'<tr><th>'+s+'</th>'+ns.map(t=>{let x=a.find(y=>y.source===s&&y.reader===t);if(!x)return '<td style="text-align:center">—</td>';let hue=x.drop>=0?166:26;return '<td><button data-i="'+a.indexOf(x)+'" style="background:hsl('+hue+',57%,'+(97-Math.abs(x.drop)/max*37)+'%)">'+(x.drop*1000).toFixed(1)+'</button></td>'}).join('')+'</tr>').join('')
document.querySelectorAll('[data-i]').forEach(b=>{b.onfocus=b.onclick=b.onmouseover=()=>tip(a[+b.dataset.i])});tip(hot)
const items=D.points.filter(q=>q.model===m&&q.cfg===cfg&&(set==='pooled'||q.split===set)).sort((l,r)=>l.seq.localeCompare(r.seq)||l.start-r.start||l.qp-r.qp)
$('cases').innerHTML='<tr><th>片名</th><th>起点</th><th>QP</th><th>567</th><th>新增</th><th>合计</th><th>新增 / 旧567整点比特</th></tr>'+items.map(x=>'<tr><td>'+x.seq+'</td><td>'+x.start+'</td><td>'+x.qp+'</td><td>'+pct(x.base)+'</td><td>'+pct(x.gain)+'</td><td>'+pct(x.total)+'</td><td>'+pct(x.host_share)+'</td></tr>').join('')
}
document.querySelectorAll('select').forEach(x=>x.onchange=paint);paint()
</script></html>'''
 write(release/'SIR-D4.html',code.replace('DATA_HERE',a))
if __name__=='__main__':build()
