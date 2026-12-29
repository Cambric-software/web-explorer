window.addEventListener('error',e=>{console.warn('[WebExplorer] Recovered from error:',e.message)});
window.addEventListener('unhandledrejection',e=>{console.warn('[WebExplorer] Handled unhandled rejection:',e.reason)});
const $=s=>document.querySelector(s),C=ExplorerCore;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const memStore={};const store={get:(k,d)=>{try{const v=localStorage.getItem('we_'+k);return v!==null?JSON.parse(v):(memStore[k]??d)}catch{return memStore[k]??d}},set:(k,v)=>{try{memStore[k]=v;localStorage.setItem('we_'+k,JSON.stringify(v))}catch{memStore[k]=v}}};
const defaults={hideDisliked:true,pictures:true,shortcuts:true,motion:false,language:'',excluded:[]};
let SITES=[],ALL=[],STATS={},categories=[],favs=store.get('favs',[]),votes=store.get('votes',{}),lists=store.get('lists',[]),settings={...defaults,...store.get('settings',{})},history=store.get('history',[]),seen=new Set(),current=null,browseCat='',pageSize=24,pendingUrl='',noticeTimer;
function notice(t){$('#notice').textContent=t;$('#notice').hidden=false;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('#notice').hidden=true,4000)}
function dom(u){try{return new URL(u).hostname.replace(/^www\./,'')}catch{return ''}}
function date(d){if(!d)return 'Unknown';const v=new Date(d);return Number.isNaN(v.getTime())?'Unknown':v.toLocaleDateString()}
function archive(s){const y=window.WARP&&Number(s.first_seen)<=window.WARP?window.WARP:(s.first_seen||'0');return 'https://web.archive.org/web/'+y+'/'+s.url}
function card(s){const u=C.safeUrl(s.url);if(!u)return '';const dead=s.status==='dead',f=favs.includes(s.url),v=votes[s.url]||0;
return `<article class="site" data-url="${esc(s.url)}">${settings.pictures?`<div class="thumb"><img src="${esc(s.screenshot||"screenshots/"+s.screenshot_file)}" alt="Screenshot of ${esc(s.title)}" loading="lazy" referrerpolicy="no-referrer" data-tier="1" data-url="${esc(s.url)}" data-title="${esc(s.title)}" data-cat="${esc(s.category||'indie')}" data-vibes="${esc((s.vibes||[]).join(' · '))}"><div class="fallback">${esc(dom(s.url))} · Preview unavailable</div></div>`:''}<div class="site-body"><div class="badges"><span class="tag">${esc(s.category)}</span>${(s.vibes||[]).filter(v=>v.toLowerCase()!==String(s.category).toLowerCase()).map(v=>`<span class="vibe">${esc(v)}</span>`).join('')}${(s.tech||[]).slice(0,3).map(t=>`<span class="tech">${esc(t)}</span>`).join('')}${s.feed_url?`<a class="feed-badge" href="${esc(s.feed_url)}" target="_blank" rel="noopener noreferrer" title="Subscribe via RSS / Atom feed (${esc(s.last_tended?'Last tended '+s.last_tended:'Active feed')})">📡 ${esc(s.last_tended?'Tended '+s.last_tended.slice(0,7):'RSS')}</a>`:''}</div><h3>${esc(s.title)}</h3><div class="dom">${esc(dom(s.url))}</div><p>${esc(s.description)||'No description available.'}</p><div class="meta"><span title="Earliest recorded Internet Archive snapshot; not a confirmed launch date">${s.first_seen?'First archived '+esc(s.first_seen):'Archive year unknown'}</span><span>Checked ${date(s.checked)}</span>${s.last_tended?`<span><i class="fresh-dot"></i>Tended ${esc(s.last_tended)}</span>`:''}<span>${esc(s.lang==='?'?'Unknown language':s.lang)}</span></div><div class="acts">${dead?'':`<a class="visit" href="${esc(u)}" target="_blank" rel="noopener noreferrer">Visit ↗</a>`}<button data-act="stumble" data-u="${esc(s.url)}" title="Preview here in the Stumble Bar" aria-label="Preview here">▣</button><a class="btn" href="${esc(archive(s))}" target="_blank" rel="noopener noreferrer" title="First archived copy" aria-label="First archived copy">◷</a>${dead?'':`<button data-act="up" data-u="${esc(s.url)}" class="${v===1?'on':''}" aria-label="Like" title="Like (+1)" aria-pressed="${v===1}">👍</button><button data-act="gem" data-u="${esc(s.url)}" class="${v===3?'on':''}" aria-label="Hidden gem" title="Hidden gem (+3)" aria-pressed="${v===3}">♥</button><button data-act="down" data-u="${esc(s.url)}" class="${v===-1?'on':''}" aria-label="Dislike" title="Dislike (−1)" aria-pressed="${v===-1}">👎</button><button data-act="fav" data-u="${esc(s.url)}" class="${f?'on':''}" aria-label="${f?'Remove favorite':'Save favorite'}" title="Favorite (+5)" aria-pressed="${f}">${f?'★':'☆'}</button><button data-act="list" data-u="${esc(s.url)}" aria-label="Add to list" title="Add to list">＋</button>`}</div></div></article>`}

// ---- Multi-Tier Screenshot Fallback Engine
function generateRetroCardSvg(title, domain, category, vibes) {
  const palettes = {
    games: ['#ff007a', '#7928ca', '#120726'],
    play: ['#ff007a', '#7928ca', '#120726'],
    toys: ['#00dfd8', '#0070f3', '#051329'],
    retro: ['#f5a623', '#d0021b', '#1f1003'],
    weird: ['#f5a623', '#d0021b', '#1f1003'],
    art: ['#7928ca', '#00dfd8', '#0f0c1b'],
    creative: ['#7928ca', '#00dfd8', '#0f0c1b'],
    reading: ['#10b981', '#059669', '#061a12'],
    tools: ['#3b82f6', '#1d4ed8', '#0a1128'],
    community: ['#ec4899', '#8b5cf6', '#1a0826']
  };
  const [c1, c2, bg] = palettes[(category || '').toLowerCase()] || ['#6366f1', '#a855f7', '#090d16'];
  const cleanTitle = (title || 'Indie Web Portal').replace(/[<>&"]/g, '').slice(0, 32);
  const cleanDom = (domain || '').replace(/[<>&"]/g, '').slice(0, 36);
  const cleanVibes = (vibes || 'authentic web artifact').replace(/[<>&"]/g, '').slice(0, 42);
  const cleanCat = (category || 'discovery').replace(/[<>&"]/g, '').slice(0, 20).toUpperCase();

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${bg}"/>
      <stop offset="100%" stop-color="#05070a"/>
    </linearGradient>
    <linearGradient id="glow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="${c1}"/>
      <stop offset="100%" stop-color="${c2}"/>
    </linearGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
    </pattern>
    <pattern id="lines" width="100%" height="4" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="100%" y2="0" stroke="rgba(0,0,0,0.3)" stroke-width="2"/>
    </pattern>
  </defs>
  <rect width="800" height="500" fill="url(#bg)"/>
  <rect width="800" height="500" fill="url(#grid)"/>
  <rect width="800" height="500" fill="url(#lines)"/>
  <rect x="24" y="24" width="752" height="452" rx="10" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="1.5"/>
  <path d="M 24 34 Q 24 24 34 24 L 766 24 Q 776 24 776 34 L 776 66 L 24 66 Z" fill="rgba(255,255,255,0.08)"/>
  <line x1="24" y1="66" x2="776" y2="66" stroke="rgba(255,255,255,0.15)" stroke-width="1.5"/>
  <circle cx="50" cy="45" r="5" fill="#ef4444"/>
  <circle cx="68" cy="45" r="5" fill="#f59e0b"/>
  <circle cx="86" cy="45" r="5" fill="#10b981"/>
  <text x="110" y="50" fill="rgba(255,255,255,0.7)" font-family="'Space Grotesk',monospace" font-size="13" font-weight="600">⚡ ${cleanDom}</text>
  <text x="750" y="50" text-anchor="end" fill="rgba(255,255,255,0.4)" font-family="monospace" font-size="11">[INDIE ARCHIVE]</text>
  <g transform="translate(400, 240)">
    <rect x="-170" y="-120" width="340" height="28" rx="14" fill="rgba(255,255,255,0.1)" stroke="${c1}" stroke-width="1"/>
    <text x="0" y="-101" text-anchor="middle" fill="${c1}" font-family="'Space Grotesk',sans-serif" font-size="11" font-weight="700" letter-spacing="3">${cleanCat}</text>
    <text x="0" y="-20" text-anchor="middle" fill="url(#glow)" font-family="'Space Grotesk',sans-serif" font-size="30" font-weight="700">${cleanTitle}</text>
    <text x="0" y="25" text-anchor="middle" fill="rgba(255,255,255,0.75)" font-family="'DM Sans',sans-serif" font-size="14" letter-spacing="1">${cleanVibes}</text>
    <rect x="-130" y="70" width="260" height="26" rx="4" fill="rgba(0,0,0,0.45)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <text x="0" y="87" text-anchor="middle" fill="rgba(255,255,255,0.5)" font-family="monospace" font-size="10" letter-spacing="1.5">AUTHENTIC WEB ARTIFACT █</text>
  </g>
</svg>`;
  return 'data:image/svg+xml;utf8,' + encodeURIComponent(svg);
}

function handleImageFallback(img) {
  const thumb = img.closest('.thumb') || img.closest('.sb-blocked-card') || img.parentElement;
  const cardEl = img.closest('.site');
  const url = img.dataset.url || cardEl?.dataset.url || '';
  const title = img.dataset.title || cardEl?.querySelector('h3')?.textContent || '';
  const cat = img.dataset.cat || cardEl?.querySelector('.tag')?.textContent || 'indie';
  const vibes = img.dataset.vibes || '';
  const tier = parseInt(img.dataset.tier || '1', 10);

  // Tier 2: OpenGraph image
  if (tier === 1) {
    const og = img.dataset.og;
    if (og && og.startsWith('http') && og !== img.src) {
      img.dataset.tier = '2';
      img.src = og;
      return;
    }
  }

  // Tier 3: Live edge proxy
  if (tier <= 2) {
    if (url && !img.src.includes('wordpress.com/mshots') && !img.src.includes('wp.com/mshots')) {
      img.dataset.tier = '3';
      img.src = `https://s0.wp.com/mshots/v1/${encodeURIComponent(url)}?w=720`;
      return;
    }
  }

  // Tier 4: Generative Indie Retro SVG Card
  img.dataset.tier = '4';
  img.src = generateRetroCardSvg(title || img.dataset.title, dom(url), cat || img.dataset.cat, vibes || img.dataset.vibes);
  if (thumb) {
    thumb.classList.remove('failed');
    thumb.classList.add('loaded', 'is-fallback');
  }
}

document.addEventListener('load', e => {
  if (e.target instanceof HTMLImageElement) {
    const thumb = e.target.closest('.thumb') || e.target.closest('.sb-blocked-card');
    if (thumb) thumb.classList.add('loaded');
  }
}, true);

document.addEventListener('error', e => {
  if (e.target instanceof HTMLImageElement && (e.target.dataset.url || e.target.closest('.thumb') || e.target.id === 'sb-blocked-img')) {
    handleImageFallback(e.target);
  } else if (e.target instanceof HTMLImageElement) {
    e.target.closest('.thumb')?.classList.add('failed');
  }
}, true);

function filters(extra={}){return {...extra,excluded:settings.excluded,hideDisliked:settings.hideDisliked,votes,lang:extra.lang??settings.language,warp:window.WARP||0}}
function updateRank(){const n=new Set(history).size,r=C.rank(n);$('#rank-name').textContent=r.name;$('#rank-count').textContent=r.next?`${n} explored · ${r.next-n} to next rank`:`${n} explored`;$('#rank-progress').value=r.progress}
// ---- Taste engine: 16-number site fingerprints matched against a long-term and a session taste profile (private, stays in this browser).
const REC=(()=>{const N=16,mid=()=>Array(N).fill(0.5);let long=store.get('taste_long',mid()),sess=mid(),recent=[],shownAt=0,last=null;
 const cos=(a,b)=>{let d=0,x=0,y=0;for(let i=0;i<N;i++){d+=a[i]*b[i];x+=a[i]*a[i];y+=b[i]*b[i]}return d/(Math.sqrt(x*y)||1)};
 const vec=s=>Array.isArray(s.vector)&&s.vector.length===N?s.vector:mid();
 function learn(s,w){if(!s)return;const v=vec(s),step=(r,base)=>r.map((x,i)=>Math.max(0,Math.min(1,x+base*w*(v[i]-x))));long=step(long,0.08);sess=step(sess,0.25);store.set('taste_long',long)}
 const MOODS={play:[1,2,3,6],tools:[0,6,15],slow:[4,5,13],odd:[8,9,10]};let mood=store.get('mood','');
 function setMood(m){mood=MOODS[m]?m:'';store.set('mood',mood);return mood}
 function moodFit(v){const d=MOODS[mood];if(!d)return 0;let t=0;for(const i of d)t+=v[i];return t/d.length}
 function neighbors(s,pool,k=5){const v=vec(s);return pool.filter(x=>x.url!==s.url&&x.status!=='dead').map(x=>[cos(v,vec(x)),x]).sort((a,b)=>b[0]-a[0]).slice(0,k).map(([sim,x])=>({sim,site:x}))}
 function score(s){const v=vec(s),base=0.35*cos(long,v)+0.65*cos(sess,v),align=mood?0.4*base+0.6*(moodFit(v)*1.6):base,q=(s.locked||s.review==='verified')?1.25:1,streak=recent.filter(c=>c===s.category).length,fatigue=streak>=2?0.55:(streak===1?0.85:1),g=votes[s.url]||0;return align*q*fatigue*(g<0?0.2:1)}
 function pick(pool){const now=Date.now();if(last&&shownAt){const secs=(now-shownAt)/1000;if(secs<4)learn(last,-0.4);else if(secs>25)learn(last,0.5)}let c;
  if(Math.random()<0.15)c=pool[Math.floor(Math.random()*pool.length)];else{const ranked=pool.map(s=>[score(s)+Math.random()*0.05,s]).sort((a,b)=>b[0]-a[0]).slice(0,5);c=ranked[Math.floor(Math.random()*ranked.length)][1]}
  recent=[c.category,...recent].slice(0,4);last=c;shownAt=now;return c}
 return {pick,learn,score,neighbors,setMood,get mood(){return mood},getLong(){return long.slice()},setLong(v){if(Array.isArray(v)&&v.length===N){long=v.map(x=>Math.max(0,Math.min(1,+x||0)));store.set('taste_long',long)}}}})();
function explore(){let pool=SITES.filter(s=>C.matches(s,filters({category:$('#cat').value,decade:$('#era').value}))&&!seen.has(s.url));if(!pool.length){seen.clear();pool=SITES.filter(s=>C.matches(s,filters({category:$('#cat').value,decade:$('#era').value})))}if(!pool.length){$('#card').innerHTML='<p class="muted">No websites match these filters.</p>';return}current=REC.pick(pool);seen.add(current.url);history=[current.url,...history.filter(u=>u!==current.url)];store.set('history',history);$('#card').innerHTML=card(current);renderOrbit();updateRank()}
function browse(){let r=SITES.filter(s=>C.matches(s,filters({q:$('#q').value,category:browseCat,lang:$('#lang').value,decade:$('#browse-era').value,vibe:$('#vibe').value,tech:$('#tech').value,feed:$('#feed-filter').value,freshness:$('#freshness-filter').value})));const sort=$('#sort').value;r.sort(sort==='title'?(a,b)=>a.title.localeCompare(b.title):sort==='old'?(a,b)=>(Number(a.first_seen)||9999)-(Number(b.first_seen)||9999):(a,b)=>(b.added||'').localeCompare(a.added||'')||a.title.localeCompare(b.title));$('#list').innerHTML=r.slice(0,pageSize).map(card).join('')||'<p class="muted">Nothing found.</p>';$('#results').textContent=`${r.length} websites`;$('#more').hidden=r.length<=pageSize}
function renderFavs(){$('#favs').innerHTML=ALL.filter(s=>favs.includes(s.url)).map(card).join('')||'<p class="muted">No favorites yet.</p>';$('#export-favs').disabled=!favs.length}
function listHtml(l){const sites=ALL.filter(s=>l.urls.includes(s.url));return `<section class="collection"><div class="collection-head"><h3>${esc(l.name)} <span class="muted">(${sites.length})</span></h3><button data-list-act="share" data-id="${esc(l.id)}" title="Copy shareable link">⧉ Share</button><button data-list-act="export" data-id="${esc(l.id)}">↓ Bookmarks</button><button data-list-act="rename" data-id="${esc(l.id)}" aria-label="Rename list" title="Rename list">✎</button><button data-list-act="delete" data-id="${esc(l.id)}" aria-label="Delete list" title="Delete list">×</button></div><div class="grid">${sites.map(s=>card(s).replace('</article>',`<button data-list-act="remove" data-id="${esc(l.id)}" data-u="${esc(s.url)}">− Remove from list</button></article>`)).join('')||'<p class="muted">No websites in this list.</p>'}</div></section>`}
function renderLists(){const el=$('#collections');if(el)el.innerHTML=lists.map(listHtml).join('')||'<p class="muted">No lists yet.</p>'}
function renderStats(){const cats={};SITES.forEach(s=>cats[s.category]=(cats[s.category]||0)+1);$('#statbox').innerHTML=`<div class="stats"><div><b>${SITES.length}</b>websites</div><div><b>${SITES.filter(s=>s.review==='verified').length}</b>verified</div><div><b>${STATS.found_last_run||0}</b>found last run</div><div><b>${STATS.runs||0}</b>discovery runs</div><div><b>${categories.length}</b>categories</div><div><b>${new Set(history).size}</b>sites you explored</div><div><b>${SITES.filter(s=>s.first_seen).length}</b>archive years known</div></div><p class="muted">Last run: ${STATS.last_run?new Date(STATS.last_run).toLocaleString():'Not yet'}</p>`;$('#category-links').innerHTML=categories.map(c=>`<a class="btn" href="categories/${encodeURIComponent(c.toLowerCase())}/index.html">${esc(c)} · ${cats[c]}</a>`).join('')}
function renderSettings(){$('#setting-disliked').checked=settings.hideDisliked;$('#setting-pictures').checked=settings.pictures;$('#setting-shortcuts').checked=settings.shortcuts;$('#setting-motion').checked=settings.motion;$('#setting-language').value=settings.language;$('#excluded').innerHTML=categories.map(c=>`<label class="check"><input type="checkbox" value="${esc(c)}" ${settings.excluded.includes(c)?'checked':''}>${esc(c)}</label>`).join('');document.body.classList.toggle('no-motion',settings.motion)}
function refresh(){if(current)$('#card').innerHTML=card(current);const s=C.daily(SITES,C.localDate());$('#daily').innerHTML=s?card(s):'';updateRank();route()}
function route(){const valid=['explore','browse','mystery','journeys','galaxy','fame','passport','favorites','collections','stats','settings'];const raw=location.hash.slice(1);const v=valid.includes(raw)?raw:'explore';document.querySelectorAll('.view').forEach(x=>x.hidden=x.id!=='v-'+v);document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+v));const more=$('.nav-more');if(more){more.open=false;more.classList.toggle('on',!!more.querySelector('a.on'))}if(v==='browse')browse();if(v==='favorites')renderFavs();if(v==='collections')renderLists();if(v==='stats')renderStats();if(v==='settings')renderSettings();}
function addList(name){const l={id:crypto.randomUUID(),name:name.trim().slice(0,60),urls:[]};lists.push(l);store.set('lists',lists);return l}
async function copy(t){try{await navigator.clipboard.writeText(t);notice('Copied.')}catch{window.prompt('Copy this link:',t)}}
function download(name,text,type){const a=document.createElement('a'),url=URL.createObjectURL(new Blob([text],{type}));a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
function bookmarks(name,urls){const rows=urls.map(u=>ALL.find(s=>s.url===u)).filter(Boolean);download(name.replace(/[^a-z0-9]/gi,'-')+'.html',`<!DOCTYPE NETSCAPE-Bookmark-file-1><meta charset="utf-8"><title>${esc(name)}</title><h1>${esc(name)}</h1><dl><p>${rows.map(s=>`<dt><a href="${esc(C.safeUrl(s.url))}">${esc(s.title)}</a>`).join('\n')}</dl><p>`,'text/html')}
function encode(data){const b=new TextEncoder().encode(JSON.stringify(data));return btoa(Array.from(b,c=>String.fromCharCode(c)).join(''))}
function decode(v){if(v.length>100000)throw Error();return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(v),c=>c.charCodeAt(0))))}
function validLists(arr){if(!Array.isArray(arr)||arr.length>200)throw Error();return arr.map(l=>{if(typeof l.name!=='string'||!Array.isArray(l.urls)||l.urls.length>3000)throw Error();return {id:crypto.randomUUID(),name:l.name.slice(0,60),urls:[...new Set(l.urls.filter(u=>typeof u==='string'&&C.safeUrl(u)))]}})}
document.addEventListener('click',e=>{const close=e.target.closest('[data-close]');if(close){close.closest('dialog').close();return}const b=e.target.closest('[data-act]');if(b){const u=b.dataset.u,a=b.dataset.act;if(a==='stumble'){stumble(ALL.find(x=>x.url===u));return}if(a==='list'){pendingUrl=u;$('#list-choice').innerHTML=lists.map(l=>`<option value="${esc(l.id)}">${esc(l.name)}</option>`).join('');$('#list-choice').required=false;$('#quick-list').value='';$('#list-dialog').showModal();return}const site=ALL.find(x=>x.url===u);if(a==='fav'){const on=!favs.includes(u);favs=on?[...favs,u]:favs.filter(x=>x!==u);store.set('favs',favs);if(on)REC.learn(site,1.5)}else{const n={up:1,gem:3,down:-1}[a];votes[u]=votes[u]===n?0:n;store.set('votes',votes);if(votes[u])REC.learn(site,{1:0.6,3:1.2,'-1':-1}[votes[u]])}refresh();return}const lbtn=e.target.closest('[data-list-act]');if(!lbtn)return;const l=lists.find(x=>x.id===lbtn.dataset.id);if(!l)return;const a=lbtn.dataset.listAct;if(a==='share'){const base=new URL(location.href);base.search='';base.hash='collections';base.searchParams.set('collection',encode({name:l.name,urls:l.urls}));if(base.href.length>7000){notice('This list is too large for a share link. Export your data instead.');return}copy(base.href);return}if(a==='export'){bookmarks(l.name,l.urls);return}if(a==='delete'){if(!confirm(`Delete "${l.name}"?`))return;lists=lists.filter(x=>x.id!==l.id)}if(a==='rename'){const n=prompt('List name',l.name);if(n?.trim())l.name=n.trim().slice(0,60)}if(a==='remove')l.urls=l.urls.filter(u=>u!==lbtn.dataset.u);store.set('lists',lists);renderLists()});
const newList=$('#new-list');if(newList)newList.onsubmit=e=>{e.preventDefault();const name=$('#list-name').value.trim();if(!name)return;addList(name);$('#list-name').value='';renderLists()};
$('#add-list').onsubmit=e=>{e.preventDefault();const name=$('#quick-list').value.trim();const l=name?addList(name):lists.find(x=>x.id===$('#list-choice').value);if(!l){notice('Enter a list name.');return}if(!l.urls.includes(pendingUrl))l.urls.push(pendingUrl);store.set('lists',lists);$('#list-dialog').close();notice('Added to '+l.name);renderLists()};
$('#settings-form').onsubmit=e=>{e.preventDefault();settings={hideDisliked:$('#setting-disliked').checked,pictures:$('#setting-pictures').checked,shortcuts:$('#setting-shortcuts').checked,motion:$('#setting-motion').checked,language:$('#setting-language').value,excluded:[...document.querySelectorAll('#excluded input:checked')].map(x=>x.value)};store.set('settings',settings);seen.clear();refresh();notice('Settings saved.')};
$('#backup').onclick=()=>download('website-explorer-data.json',JSON.stringify({version:1,favs,votes,lists,settings,history,theme:(store.get('lounge',{})||{}).theme||'original',chill:(store.get('lounge',{})||{}).chill===true,ambient:(store.get('lounge',{})||{}).sound||'rain',warp:store.get('warp',2026),badges:store.get('badges',{})},null,2),'application/json');
$('#import-data').onchange=async e=>{const f=e.target.files?.[0];if(!f)return;try{if(f.size>2000000)throw Error();const d=JSON.parse(await f.text());if(d.version!==1||!Array.isArray(d.favs)||!Array.isArray(d.history)||!d.votes||typeof d.votes!=='object')throw Error();const nextLists=validLists(d.lists||[]);const nextFavs=d.favs.filter(u=>typeof u==='string'&&C.safeUrl(u));const nextVotes=Object.fromEntries(Object.entries(d.votes).filter(([u,v])=>C.safeUrl(u)&&[-1,0,1,3].includes(v)));const nextHistory=d.history.filter(u=>typeof u==='string'&&C.safeUrl(u));const ds=d.settings||{};const nextSettings={...defaults,...Object.fromEntries(['hideDisliked','pictures','shortcuts','motion'].filter(k=>typeof ds[k]==='boolean').map(k=>[k,ds[k]])),language:typeof ds.language==='string'?ds.language:'',excluded:Array.isArray(ds.excluded)?ds.excluded.filter(c=>categories.includes(c)):[]};const curLounge=store.get('lounge',{})||{};const nextLounge={...curLounge};if(['original','index','terminal'].includes(d.theme))nextLounge.theme=d.theme;if(typeof d.chill==='boolean')nextLounge.chill=d.chill;if(['rain','drift'].includes(d.ambient))nextLounge.sound=d.ambient;const nextWarp=Number.isFinite(d.warp)?Math.max(1994,Math.min(2026,d.warp)):store.get('warp',2026);const nextBadges=d.badges&&typeof d.badges==='object'?d.badges:store.get('badges',{});if(!confirm('Replace browser data with this backup?'))return;favs=nextFavs;votes=nextVotes;lists=nextLists;history=nextHistory;settings=nextSettings;for(const [k,v]of Object.entries({favs,votes,lists,history,settings,lounge:nextLounge,warp:nextWarp,badges:nextBadges}))store.set(k,v);refresh();notice('Data imported.')}catch{notice('This is not a valid Web Explorer backup.')}finally{e.target.value=''}};
$('#reset').onclick=()=>{if(!confirm('Delete favorites, votes, lists, history and settings from this browser?'))return;for(const k of ['favs','votes','lists','history','settings','badges','sound','trails_done','mystery','lounge','taste_long','theme','chill','ambient','warp','journeys','busters','mood','sent','explorer_id'])localStorage.removeItem('we_'+k);location.reload()};
$('#export-favs').onclick=()=>bookmarks('Web Explorer Favorites',favs);$('#go').onclick=explore;$('#cat').onchange=$('#era').onchange=()=>seen.clear();$('#q').oninput=()=>{pageSize=24;browse()};for(const id of ['lang','browse-era','sort','feed-filter','freshness-filter'])$('#'+id).onchange=()=>{pageSize=24;browse()};$('#chips').onclick=e=>{const b=e.target.closest('[data-c]');if(!b)return;browseCat=b.dataset.c;$('#chips .on')?.classList.remove('on');b.classList.add('on');pageSize=24;browse()};$('#more').onclick=()=>{pageSize+=24;browse()};window.onhashchange=route;
document.addEventListener('click',e=>{const more=$('.nav-more');if(more&&more.open&&(!e.target.closest('.nav-more')||e.target.closest('.nav-more a')))more.open=false});
document.addEventListener('keydown',e=>{if(!settings.shortcuts||e.ctrlKey||e.metaKey||e.altKey||e.repeat||e.target.closest('input,textarea,select,[contenteditable]')||document.querySelector('dialog[open]'))return;if(['e','E','ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();location.hash='explore';explore()}if(e.key==='/'){e.preventDefault();location.hash='browse';route();$('#q').focus()}if(e.key==='?'){$('#help-dialog').showModal()}});

function renderOrbit(){let o=$('#orbit');if(!o){o=document.createElement('section');o.id='orbit';o.setAttribute('aria-label','Similar websites');$('#card').after(o)}if(!current){o.innerHTML='';return}const n=REC.neighbors(current,SITES,5);o.innerHTML=n.length?`<h3 class="orbit-h">🪐 Kinship Orbit — websites with shared DNA</h3><div class="orbit-list">${n.map(({sim,site})=>`<button class="orbit-item" data-orbit="${esc(site.url)}" title="${esc(site.description||'')}"><b>${esc(site.title)}</b><span>${esc(site.category)} · ${Math.round(sim*100)}% match</span></button>`).join('')}</div>`:''}
function showSite(s){if(!s)return;current=s;seen.add(s.url);history=[s.url,...history.filter(u=>u!==s.url)];store.set('history',history);$('#card').innerHTML=card(s);renderOrbit();updateRank()}
function moodBar(){if($('#moods'))return;const m=document.createElement('div');m.id='moods';m.setAttribute('role','group');m.setAttribute('aria-label','Mood presets');m.innerHTML=[['','✨ Unfiltered'],['play','🕹️ Interactive Toys'],['tools','🧰 Handcrafted Utilities'],['slow','☕ Digital Gardens'],['odd','🌀 Quiet Anomalies']].map(([k,l])=>`<button type="button" data-mood="${k}" class="${REC.mood===k?'on':''}" aria-pressed="${REC.mood===k}">${l}</button>`).join('');$('#go').before(m);m.onclick=e=>{const b=e.target.closest('[data-mood]');if(!b)return;const v=REC.setMood(b.dataset.mood);for(const x of m.querySelectorAll('button')){const on=x.dataset.mood===v;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)}seen.clear();explore()}}
document.addEventListener('click',e=>{const b=e.target.closest('[data-orbit]');if(!b)return;const s=SITES.find(x=>x.url===b.dataset.orbit);if(current)REC.learn(current,0.3);showSite(s);$('#card').scrollIntoView({behavior:'smooth',block:'start'})});
document.addEventListener('keydown',e=>{if(!settings.shortcuts||e.ctrlKey||e.metaKey||e.altKey||e.repeat||e.target.closest('input,textarea,select,[contenteditable]')||(e.key===' '&&e.target.closest('button,a'))||document.querySelector('dialog[open]')||!$('#stumble').hidden||!current||location.hash.replace('#','')&&location.hash!=='#explore')return;const k=e.key.toLowerCase(),click=a=>$(`#card [data-act="${a}"]`)?.click();if(e.key===' '){e.preventDefault();explore()}else if(k==='l')click('up');else if(k==='g')click('gem');else if(k==='d')click('down');else if(k==='b')click('fav');else if(k==='o'){const a=$('#card a.visit');if(a)window.open(a.href,'_blank','noopener')}else if(k==='m'){const n=REC.neighbors(current,SITES,1)[0];if(n){REC.learn(current,0.3);showSite(n.site)}}});
async function start(){try{let d=null,s={};try{const r=await fetch('data/sites.json?t='+Date.now());if(r.ok)d=await r.json()}catch{}if(!d||!d.sites)throw Error('Catalog offline');try{const r=await fetch('data/stats.json');if(r.ok)s=await r.json()}catch{}ALL=d.sites.filter(s=>C.safeUrl(s.url)&&s.review==='verified');SITES=ALL.filter(s=>s.status!=='dead');STATS=s;categories=[...new Set(SITES.map(s=>s.category))].sort();$('#cat').innerHTML+=categories.map(c=>`<option>${esc(c)}</option>`).join('');$('#chips').innerHTML='<button class="on" data-c="">All</button>'+categories.map(c=>`<button data-c="${esc(c)}">${esc(c)}</button>`).join('');const langs=[...new Set(SITES.map(s=>s.lang))].sort();for(const id of ['lang','setting-language'])$('#'+id).innerHTML+=langs.map(l=>`<option value="${esc(l)}">${esc(l==='?'?'Unknown':l)}</option>`).join('');$('#lang').value=settings.language;const params=new URLSearchParams(location.search);const shared=params.get('collection');if(shared){try{const [l]=validLists([decode(shared)]);if(confirm(`Save shared list "${l.name}" (${l.urls.length} websites)?`)){const same=lists.find(x=>x.name===l.name&&x.urls.length===l.urls.length&&x.urls.every(u=>l.urls.includes(u)));if(!same){lists.push(l);store.set('lists',lists)}location.hash='collections';notice(same?`You already have the list "${l.name}".`:`Saved the list "${l.name}".`)}}catch{notice('This shared list is invalid.')}const clean=new URL(location.href);clean.searchParams.delete('collection');window.history.replaceState(null,'',clean.href)}const cat=params.get('category');if(categories.includes(cat)){browseCat=cat;location.hash='browse';for(const b of document.querySelectorAll('[data-c]'))b.classList.toggle('on',b.dataset.c===cat)}$('#embed-code').value='<iframe src="https://cambric-software.github.io/web-explorer/embed.html" title="Web Explorer — Site of the day" width="100%" height="440" loading="lazy"></iframe>';$('#copy-embed').onclick=()=>copy($('#embed-code').value);$('#badge-code').value='<a href="https://cambric-software.github.io/web-explorer/" target="_blank" rel="noopener"><img src="https://cambric-software.github.io/web-explorer/badge.png" alt="Featured on Web Explorer" width="240" height="60"></a>';$('#copy-badge').onclick=()=>copy($('#badge-code').value);renderSettings();moodBar();refresh();if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{})}catch{$('#card').innerHTML='<p class="muted">The archive catalog could not be reached right now. Please refresh your browser to re-connect.</p>';$('#go').disabled=true}}
// ---- Stumble Bar: preview the discovered website inline, with Next / Gem / Save controls.
let frameWatchdog=0;
const knownBusters=new Set(store.get('busters',[]));
function markBuster(url){try{const h=new URL(url).hostname;knownBusters.add(h);store.set('busters',[...knownBusters])}catch{}}
function isBuster(url){try{return knownBusters.has(new URL(url).hostname)}catch{return false}}
function canEmbed(s){return s&&s.embed!==false&&String(s.url).startsWith('https:')&&!isBuster(s.url)}

function showBlockedPortal(s,u){
  clearTimeout(frameWatchdog);
  $('#sb-blocked').hidden=false;
  $('#sb-frame').hidden=true;
  $('#sb-frame').src='about:blank';
  const t=$('#sb-blocked-title'),d=$('#sb-blocked-desc'),img=$('#sb-blocked-img');
  if(t)t.textContent=s.title||'Authentic Web Portal';
  if(d)d.textContent=s.description||'This website restricts in-page frames (X-Frame-Options / CSP). Launch it in a full tab for complete canvas, audio and navigation.';
  $('#sb-blocked-open').href=u;
  if(img){
    img.hidden = false;
    img.dataset.url = s.url;
    img.dataset.title = s.title;
    img.dataset.cat = s.category;
    img.dataset.vibes = (s.vibes || []).slice(0, 3).join(' · ');
    if (s.og_image) img.dataset.og = s.og_image;
    img.dataset.tier = '1';
    img.src = s.screenshot || (s.screenshot_file ? 'screenshots/' + s.screenshot_file : '');
    if (!img.src) handleImageFallback(img);
  }
}

function stumble(s){if(!s)return;current=s;const box=$('#stumble'),u=C.safeUrl(s.url);if(!u)return;
 clearTimeout(frameWatchdog);
 box.hidden=false;document.body.classList.add('stumbling');
 $('#sb-title').textContent=s.title;
 $('#sb-dom').textContent=dom(s.url)+' · '+s.category;
 $('#sb-open').href=u;
 
 const ok=canEmbed(s);
 if(!ok){
   showBlockedPortal(s,u);
 } else {
   $('#sb-blocked').hidden=true;
   $('#sb-frame').hidden=false;
   $('#sb-frame').src=u;
   frameWatchdog=setTimeout(()=>{
     try{
       const f=$('#sb-frame');
       if(f&&!box.hidden&&f.contentDocument===null&&isBuster(s.url))showBlockedPortal(s,u);
     }catch{}
   },2500);
 }
 paintStumble();
}

function paintStumble(){if(!current)return;const v=votes[current.url]||0,f=favs.includes(current.url);$('#sb-gem').classList.toggle('on',v===3);$('#sb-gem').setAttribute('aria-pressed',v===3);$('#sb-save').classList.toggle('on',f);$('#sb-save').textContent=f?'★ Saved':'☆ Save';$('#sb-save').setAttribute('aria-pressed',f);const sbFeed=$('#sb-feed');if(sbFeed){if(current.feed_url){sbFeed.hidden=false;sbFeed.href=current.feed_url;sbFeed.title=current.last_tended?`Subscribe via RSS (Tended ${current.last_tended})`:'Subscribe via RSS'}else{sbFeed.hidden=true}}}
function closeStumble(){clearTimeout(frameWatchdog);$('#stumble').hidden=true;$('#sb-frame').src='about:blank';document.body.classList.remove('stumbling');if(current)$('#card').innerHTML=card(current)}
$('#sb-next').onclick=()=>{explore();stumble(current)};
$('#sb-gem').onclick=()=>{const u=current.url;votes[u]=votes[u]===3?0:3;if(votes[u])REC.learn(current,1.2);store.set('votes',votes);paintStumble()};
$('#sb-save').onclick=()=>{const u=current.url;favs=favs.includes(u)?favs.filter(x=>x!==u):[...favs,u];store.set('favs',favs);paintStumble()};
$('#sb-close').onclick=closeStumble;
$('#stumble-go').onclick=()=>{explore();if(current)stumble(current)};
const bustBtn=$('#sb-bust');
if(bustBtn){bustBtn.onclick=()=>{if(!current)return;markBuster(current.url);showBlockedPortal(current,C.safeUrl(current.url))}}
const blockedNext=$('#sb-blocked-next');
if(blockedNext)blockedNext.onclick=$('#sb-next').onclick;
document.addEventListener('keydown',e=>{if($('#stumble').hidden)return;if(e.key==='Escape')closeStumble();if(e.key==='n'||e.key==='N')$('#sb-next').click()});
start();
for(const src of ['mystery.js','journeys.js','lounge.js']){const script=document.createElement('script');script.src=src;script.async=false;document.body.append(script)}

/* Cloud buffer: anonymous one-click votes + website suggestions (no account needed) */
(()=>{const SB='https://wcqoaxkbyeavqjbyxdsg.supabase.co/rest/v1',KEY='sb_publishable_b8P_yVnvFC2ewzVo_GaYrw_BbYIkR3C';
let id=localStorage.getItem('we_explorer_id');if(!id){id=Date.now().toString(36)+'-'+(crypto.randomUUID?crypto.randomUUID():Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2));try{localStorage.setItem('we_explorer_id',id)}catch{}}
const H={apikey:KEY,'Content-Type':'application/json'};
const send=(table,row,extra='',prefer='return=minimal')=>fetch(SB+'/'+table+extra,{method:'POST',headers:{...H,Prefer:prefer},body:JSON.stringify(row)});
let last={...store.get('votes',{})};const orig=store.set;
store.set=(k,v)=>{orig(k,v);if(k!=='votes')return;for(const u of new Set([...Object.keys(last),...Object.keys(v)])){const n=v[u]||0;if(n!==(last[u]||0))send('pending_votes',{explorer_id:id,site_url:u,vote:n},'?on_conflict=explorer_id,site_url','resolution=merge-duplicates,return=minimal').catch(()=>{})}last={...v}};
const dlg=document.getElementById('submit-dialog'),form=document.getElementById('submit-form');
document.querySelectorAll('[data-open-submit]').forEach(b=>b.addEventListener('click',()=>dlg.showModal()));
dlg.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>dlg.close()));
form.addEventListener('submit',async e=>{e.preventDefault();let u=document.getElementById('submit-url').value.trim();if(!/^https?:\/\//i.test(u))u='https://'+u;
try{new URL(u)}catch{notice('That does not look like a website address.');return}
const sent=store.get('sent',[]).filter(t=>Date.now()-t<3600e3);if(sent.length>=5){notice('Thanks! You can suggest 5 websites per hour.');return}
try{const r=await send('pending_submissions',{explorer_id:id,submitted_url:u.slice(0,300),title_hint:document.getElementById('submit-note').value.trim().slice(0,120)||null});if(!r.ok)throw 0;
sent.push(Date.now());orig('sent',sent);form.reset();dlg.close();notice('Thanks! The discovery robot will check it within the hour.')}catch{notice('Could not send right now — please try again later.')}});
})();
