// Smoke check: every route opens a view, every nav link has a route, every script exists and parses.
const test=require('node:test'),assert=require('node:assert'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.join(__dirname,'..','docs');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const app=fs.readFileSync(path.join(root,'app.js'),'utf8');
const routes=[...app.match(/const valid=\[([^\]]+)\]/)[1].matchAll(/'([^']+)'/g)].map(m=>m[1]);
test('every route has a view section',()=>{for(const r of routes)assert.ok(html.includes(`id="v-${r}"`),`missing view v-${r}`)});
test('every hash link points to a route',()=>{const links=[...html.matchAll(/href="(?:index\.html)?#([a-z0-9-]+)"/g)].map(m=>m[1]);for(const l of new Set(links))assert.ok(routes.includes(l),`link #${l} has no route`)});
test('every script index.html loads exists and parses',()=>{const srcs=[...html.matchAll(/<script src="([^"]+)"/g)].map(m=>m[1]);assert.ok(srcs.length>=6);for(const s of srcs){const f=path.join(root,s);assert.ok(fs.existsSync(f),`missing script ${s}`);new vm.Script(fs.readFileSync(f,'utf8'),{filename:s})}});
test('service worker lists the same scripts and has a fresh cache name',()=>{const sw=fs.readFileSync(path.join(root,'sw.js'),'utf8');const srcs=[...html.matchAll(/<script src="([^"]+)"/g)].map(m=>m[1]);for(const s of srcs)assert.ok(sw.includes(`./${s}`),`sw.js misses ${s}`);assert.match(sw,/website-explorer-v\d+/)});
test('unreviewed sites are hidden from visitors',()=>{assert.ok(app.includes("s.review==='verified'"));assert.ok(!app.includes("ALL=d.sites.filter(s=>C.safeUrl(s.url)&&s.review!=='flagged')"));});
