// Node 18+ : node analyse.cjs  (hors ligne) ou node analyse.cjs --source (réextraction en ligne)
const fs=require('node:fs');process.chdir(__dirname)
function analyze(q,data,d,interpolate=true){
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length,med=a=>{a=[...a].sort((a,b)=>a-b);return (a[Math.floor(a.length/2)]+a[Math.floor((a.length-1)/2)])/2},diff=(a,b,k)=>med(b.map(x=>x[k]))-med(a.map(x=>x[k]))
let rows=[],results=[]
for(let [b,j,f,c] of q){
let r=data[f].trim().split('\n').slice(1).map(l=>l.split(',').map(Number)),v0=r[0][0],T0=r[0][2]
r=r.filter(x=>Math.abs(x[1]+2)<.05)
function at(v){let i=r.findIndex(x=>x[0]<=v);if(i<1)return null;let a=r[i-1],z=r[i];if(!interpolate)return z;return a.map((x,k)=>x+(z[k]-x)*(a[0]-v)/(a[0]-z[0]))}
for(let [h,m,l] of [[3.8,3.6,3.4],[3.85,3.65,3.45],[3.75,3.55,3.35],[3.8,3.65,3.5],[3.8,3.55,3.3]]){
let a=at(h),y=at(m),z=at(l);if(!a||!y||!z)continue
let t=z[5]-a[5],frac=(y[5]-a[5])/t
rows.push({b,j:j+1,f,c,h,m,l,v0,T0,T:a[2],I:a[1],t,frac,heat:z[2]-a[2],thermal:(y[2]-a[2])/(z[2]-a[2]),midHeat:y[2]-a[2],n:r.length})}}
for(let [b,v] of Object.entries(d)){
let caps=v.map(x=>x[1]);results.push([b,'capacities',caps.length,med(caps.slice(0,20)),med(caps.slice(-20))])
for(let m of [3.6,3.65,3.55])for(let h of [3.8,3.85,3.75]){
let rr=rows.filter(x=>x.b==b&&x.h==h&&x.m==m);if(!rr.length)continue
let a=rr.filter(x=>x.j<=v.length/3),z=rr.filter(x=>x.j>2*v.length/3)
results.push([b,h,m,rr.length,a.length,z.length,...['T','t','frac','heat','thermal','midHeat'].map(k=>diff(a,z,k))])
}}
return {rows,results}}
function compare(rows,d){
const med=a=>{a=[...a].sort((a,b)=>a-b);return (a[Math.floor(a.length/2)]+a[Math.floor((a.length-1)/2)])/2}
let out=[]
for(let b in d)for(let [h,m] of [[3.8,3.6],[3.8,3.65],[3.8,3.55],[3.85,3.65],[3.75,3.55]]){
let r=rows.filter(x=>x.b==b&&x.h==h&&x.m==m),n=d[b].length,a=r.filter(x=>x.j<=n/3),z=r.filter(x=>x.j>2*n/3)
for(let tol of [0,.5,1,2,-1]){
let pairs=a.flatMap(x=>z.map(y=>[x,y,Math.abs(y.T-x.T)])).filter(([x,y,e])=>tol<0?Math.abs(x.v0-y.v0)<=.01&&Math.abs(x.T0-y.T0)<=.5:e<=tol&&Math.abs(x.I-y.I)<=.02).sort((x,y)=>x[2]-y[2])
let seen=new Set(),p=[]
for(let [x,y] of pairs)if(!seen.has(x)&&!seen.has(y)){seen.add(x);seen.add(y);p.push([x,y])}
let diff=k=>tol?med(p.map(([x,y])=>y[k]-x[k])):med(z.map(x=>x[k]))-med(a.map(x=>x[k]))
out.push({b,h,m,tol,N:tol?p.length:a.length,early:med(a.map(x=>x.t)),late:med(z.map(x=>x.t)),...Object.fromEntries(['T','t','frac','heat','thermal','midHeat'].map(k=>[k,diff(k)])),pairs:p.map(([x,y])=>x.j+'-'+y.j).join('|')})}}
return out}
function csv(file,arr){fs.writeFileSync(file,[Object.keys(arr[0]).join(','),...arr.map(r=>Object.values(r).join(','))].join('\n'))}
async function run(){
const d=JSON.parse(fs.readFileSync('cycles.json','utf8')),q=JSON.parse(fs.readFileSync('selection.json','utf8'))
let rows
if(process.argv.includes('--complet')){
const full=Object.entries(d).flatMap(([b,v])=>v.map(([f,c],j)=>[b,j,f,c]))
const data={}
for(const [,,f] of full)data[f]=fs.readFileSync(require('node:path').join(process.env.NASA_DATA,f),'utf8')
const all=analyze(full,data,d).rows
csv('complet.csv',compare(all,d))
csv('hors_selection.csv',compare(all.filter(r=>!q.some(x=>x[2]===r.f)),d))
csv('controle_636.csv',full.map(([b,j,f])=>({b,j:j+1,f,windows:all.filter(r=>r.f===f).length})))
console.log(full.length,all.length)
return
}
if(process.argv.includes('--source') || process.env.NASA_DATA){
let data={}
for(let [,,f] of q){
if(process.env.NASA_DATA){data[f]=fs.readFileSync(require('node:path').join(process.env.NASA_DATA,f),'utf8');continue}
let res=await fetch('https://raw.githubusercontent.com/asbaragli10/telemetry-nasa-rul/568ceeb90f481cfdf2de8a7f569d6920808bd97d/archive/cleaned_dataset/data/'+f)
if(!res.ok)throw Error(f); data[f]=await res.text()}
rows=analyze(q,data,d).rows
csv('reextraction.csv',rows)
let alt=analyze(q,data,d,false)
csv('sans_interpolation.csv',compare(alt.rows,d))
const saved=JSON.parse(fs.readFileSync('mesures.json','utf8'))
for(const [i,r] of rows.entries())for(const [k,v] of Object.entries(r)){
 if(typeof v==='number'? !Number.isFinite(v)||Math.abs(v-saved[i][k])>1e-8 : v!==saved[i][k])throw Error(r.f+' '+k)
}
}else rows=JSON.parse(fs.readFileSync('mesures.json','utf8'))
if(rows.length!==640||new Set(rows.map(r=>r.f)).size!==128) throw Error('Effectif incorrect')
csv('mesures.csv',rows)
for(let [name,r] of [['ensemble',rows],['A',rows.slice(0,320)],['B',rows.slice(320)]]) csv(name+'.csv',compare(r,d))
csv('capacites.csv',Object.entries(d).flatMap(([b,v])=>v.map(([f,c],i)=>({b,j:i+1,f,c}))))
console.log(rows.length,'mesures')
}
run().catch(e=>{console.error(e);process.exitCode=1})