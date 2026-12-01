// Offline support. Pages and data: network first, cached copy when there's no signal.
// Images, fonts and audio: cached copy first.
const V='we-out-here-v4';
const CORE=["./", "index.html", "data/site.json", "lineup-2026.csv", "img/hero-900.webp", "img/hero.webp", "img/paper.webp", "img/mixes-900.webp", "img/stories-900.webp", "img/icon-192.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const put=(req,res)=>{if(res&&res.ok&&(res.type==='basic'||res.type==='cors'))caches.open(V).then(c=>c.put(req,res.clone()));return res};
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  const fresh=r.mode==='navigate'||/\.(json|html)$/.test(u.pathname)||u.pathname.endsWith('/');
  const fontish=/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  if(u.origin!==location.origin&&!fontish)return;
  const rg=r.headers.get('range');
  if(rg){e.respondWith(caches.match(r.url).then(async m=>{if(!m)return fetch(r);const b=await m.blob();const [,s,en]=/bytes=(\d*)-(\d*)/.exec(rg)||[];const start=+s||0,end=en?Math.min(+en,b.size-1):b.size-1;
    return new Response(b.slice(start,end+1),{status:206,headers:{'Content-Type':m.headers.get('Content-Type')||'audio/mpeg','Content-Range':`bytes ${start}-${end}/${b.size}`,'Content-Length':String(end-start+1),'Accept-Ranges':'bytes'}})}));return}
  if(fresh&&!fontish){e.respondWith(fetch(r).then(res=>put(r,res)).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('./'))));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>put(r,res))))});
self.addEventListener('message',e=>{const d=e.data||{};if(d.type==='cacheAudio'&&Array.isArray(d.urls))caches.open(V).then(c=>Promise.all(d.urls.map(u=>c.match(u).then(m=>m||c.add(u).catch(()=>{})))))});
