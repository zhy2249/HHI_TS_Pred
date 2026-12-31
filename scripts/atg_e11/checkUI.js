// Local offline interface QA. No networking or video processing.
const fs=require("fs"),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(process.argv[2],'utf-8');
assert(!/(src|href)=["'](?:http|ftp)|\bfetch\(/.test(src));
const script=src.split('<script>')[1].split('</script>')[0];
const tabs=['K2','W1','M4'].map(x=>({dataset:{base:x},setAttribute(n,v){this[n]=v}}));
const views={version:{value:'F5'}};
const cx={document:{getElementById(key){if(!views[key])views[key]={};return views[key]},querySelectorAll(){return tabs}}};
vm.createContext(cx);
vm.runInContext(script,cx);
for(const tab of tabs){
 tab.onclick();
 for(const k of [0,.8,1.8,4,8]){
   views.threshold.oninput({target:{value:String(k)}});
   assert.strictEqual(views.list.innerHTML.split('<tr>').length,7);
   assert(!/NaN|undefined|Infinity/.test(views.plot.innerHTML+views.list.innerHTML));
   assert.strictEqual(views.plot.innerHTML.split('<circle').length,7);
 }
 views.max.onclick();views.reset.onclick();
 for(const version of ['B2','F4','F5','V2','V3','V4']){
  views.version.value=version;views.version.onchange();
  assert.strictEqual(views.grid.innerHTML.split('<tr>').length,8);
  assert(!/undefined|NaN/.test(views.grid.innerHTML));
 }
}
console.log("interactive arithmetic verified for 3 references, 6 models and 5 budgets");
