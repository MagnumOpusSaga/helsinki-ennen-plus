/* Paikallinen Finna-aineisto: sivu ei kysy kuvia Finnan rajapinnasta. Kaikki Finnan hakukutsut vastataan data/records.json:sta ja data/t/*.webp-pikkukuvista. */
(function(){
const _f=window.fetch.bind(window);let DB=null,P=null;
function load(){return P||(P=_f('data/records.json?v=20270102d').then(r=>r.ok?r.json():[]).catch(()=>[]).then(a=>{DB=a;for(const r of DB){r._y=parseInt(r.y,10)||0;r._w=((r.t||'')+' '+(r.a||'')+' '+(r.s||[]).join(' ')).toLowerCase()}return DB}))}
function rec(r){return{id:r.id,title:r.t,year:r.y,geoLocations:(r.la!=null&&r.lo!=null)?['POINT ('+r.lo+' '+r.la+')']:[],images:['LOCAL:data/t/'+r.f],imageRights:{copyright:r.c||''},nonPresenterAuthors:r.a?r.a.split('; ').map(n=>({name:n})):[],buildings:r.b?r.b.split(' / ').map(n=>({translated:n,value:n})):[],subjects:(r.s||[]).map(x=>[x]),formats:[{translated:'Kuva'}],_seeded:r.g?1:0,_prec:r.g===2?'otsikosta':(r.g?'p':undefined)}}
function ans(o){return new Response(JSON.stringify(o),{status:200,headers:{'content-type':'application/json'}})}
async function search(u,inp,init){const db=await load();const q=u.searchParams;
 let lk=(q.get('lookfor')||'').replace(/"/g,' ').toLowerCase().trim();const words=lk?lk.split(/\s+/).map(w=>w.length>=6?w.slice(0,-2):w):[];
 let a=-1e9,z=1e9,env=null,bld=null;
 for(const f of q.getAll('filter[]')){let m;
  if(m=/^search_daterange_mv:"\[(\d+) TO (\d+)\]"/.exec(f)){a=+m[1];z=+m[2]}
  else if(m=/ENVELOPE\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)/.exec(f)){env=m.slice(1).map(Number)}
  else if(/^building:"0\/HKM\//.test(f)){bld='kaupunginmuseo'}}
 const out=[];for(const r of db){
  if(r._y&&(r._y<a||r._y>z))continue;
  if(env&&!(r.lo>=env[0]&&r.lo<=env[1]&&r.la<=env[2]&&r.la>=env[3]))continue;
  if(bld&&!((r.b||'').toLowerCase().includes(bld)))continue;
  if(words.length&&!words.every(w=>r._w.includes(w)))continue;
  out.push(r)}
 if(!out.length&&!(window.__noLive)&&!(!env&&/"/.test(q.get('lookfor')||''))){try{const r=await _f(inp,init);if(r.ok)return r}catch(e){}}
 const lim=Math.min(+q.get('limit')||20,100),pg=+q.get('page')||1;
 return ans({resultCount:out.length,records:out.slice((pg-1)*lim,pg*lim).map(rec),status:'OK'})}
async function record(u){const db=await load();const ids=u.searchParams.getAll('id[]').concat(u.searchParams.getAll('id'));const set=new Set(ids);
 return ans({resultCount:0,records:db.filter(r=>set.has(r.id)).map(rec),status:'OK'})}
window.fetch=function(inp,init){try{const s=typeof inp==='string'?inp:(inp&&inp.url)||'';
 if(/^https:\/\/api\.finna\.fi\/v1\/search/.test(s))return search(new URL(s),inp,init);
 if(/^https:\/\/api\.finna\.fi\/v1\/record/.test(s))return record(new URL(s));}catch(e){}
 return _f(inp,init)};
})();
