import {$,el,select,link,data,download} from './ui.mjs';
import {search,citation,collection} from './model.mjs';
let trails,records,issues,found=[],pins=[],limit=20;
const uniq=xs=>[...new Set(xs.filter(Boolean))].sort();
function recordCard(r,pinned){
 const card=el('article',undefined,'record');card.append(el('span',r.kind+(r.id?' #'+r.id:''),'pill'),el('h3',r.title),el('p','Published '+r.published+(r.findingDate?' · Findings dated '+r.findingDate:''),'small'));
 const a=issues[r.id];if(a){for(const [topic,outcome,details] of a.issues){const d=el('details'),h=el('summary',topic+' · '+outcome);d.append(h,el('p',details));card.append(d);}}
 const controls=el('div',undefined,'head');const b=el('button',pinned?'Remove from reading list':pins.includes(r)?'In reading list':'Add to reading list');b.disabled=!pinned&&pins.includes(r);
 b.onclick=()=>{pins=pinned?pins.filter(x=>x!==r):[...pins,r];render();};
 controls.append(link('Open original document ↗',r.url),b);card.append(controls);return card;
}
function render(){
 const trail=trails.find(t=>t.slug===$('trail').value);
 const params=new URLSearchParams();
 for(const id of ['trail','query','period','kind','outcome'])if($(id).value)params.set(id==='query'?'q':id,$(id).value);
 const query=params.get('q');params.delete('q');
 history.replaceState(null,'',location.pathname+(params.size?'?'+params:'')+(query?'#'+new URLSearchParams({q:query}):''));
 $('heading').textContent=trail?.title||'Published records';
 $('context').textContent=trail?.question||'Search the full catalogue or choose a collection above.';
 $('guide').replaceChildren();
 if(trail)$('guide').append(trail.note+' ',link('Open reading guide','./cases/'+trail.slug+'/'));
 found=search(collection(records,trail),issues,{q:$('query').value,kind:$('kind').value,year:$('period').value,outcome:$('outcome').value});
 $('add').hidden=!trail||!found.some(r=>!pins.includes(r));
 $('rows').replaceChildren(...found.slice(0,limit).map(r=>recordCard(r,false)));
 $('count').textContent=found.length+' matching published records. '+(found.length?'Open a document or save it to your reading list.':'Try a broader title, another year or all outcomes.');
 $('more').hidden=limit>=found.length;$('compare').hidden=!pins.length;
 $('pins').replaceChildren(...pins.map(r=>recordCard(r,true)));
}
async function start(){
 const [index,notes,sets]=await Promise.all(['index','issues','trails'].map(k=>data('./data/'+k+'.json')));trails=sets;records=index.records;issues=notes;
 $('edition').textContent=index.count+' published records · '+index.earliest+' to '+index.latest+' · Retrieved '+index.retrieved;
 select('kind',[['','All documents'],...uniq(records.map(r=>r.kind)).map(v=>[v,v])]);
 select('period',[['','All years'],...uniq(records.map(r=>r.published.slice(0,4))).reverse().map(v=>[v,v])]);
 select('outcome',[['','All records'],...uniq(Object.values(issues).flatMap(a=>a.issues.map(i=>i[1]))).map(v=>[v,v])]);
 select('trail',[['','Full catalogue'],...trails.map(t=>[t.slug,t.title])]);
 const params=new URLSearchParams(location.search);
 $('query').value=new URLSearchParams(location.hash.slice(1)).get('q')||params.get('q')||'';
 for(const id of ['trail','period','kind','outcome'])if([...$(id).options].some(o=>o.value===params.get(id)))$(id).value=params.get(id);
 const jump=()=>{$('results').focus();$('results').scrollIntoView()};
 function choose(slug){
   $('trail').value=slug;
   for(const id of ['query','period','kind','outcome'])$(id).value='';
   limit=20;render();jump();
 }
 document.querySelectorAll('[data-trail]').forEach(a=>a.onclick=e=>{
   if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
   e.preventDefault();choose(a.dataset.trail);
 });
 $('clear').onclick=()=>choose('');
 $('add').onclick=()=>{pins=[...new Set([...pins,...found])];render();$('compare').scrollIntoView()};
 $('trail').onchange=()=>choose($('trail').value);
 if($('trail').value)requestAnimationFrame(jump);
 for(const id of ['query','kind','period','outcome'])$(id).addEventListener('input',()=>{limit=20;render();});
 $('more').onclick=()=>{limit+=20;render();};$('export').onclick=()=>download('privacy-citations.txt',pins.map(citation).join('\n\n'),'text/plain;charset=utf-8');render();
}
start().catch(()=>{$('edition').textContent='Could not read this edition. Reload or open the OPC source below.';});
