// Hangi kaynak kalan yeri herkese açık sayfasında veriyor: robots'a uyarak birkaç sayfa okunur, ham örnek yazılır.
import fs from 'node:fs';const U=JSON.parse(fs.readFileSync('scraper/harita-yer-url.json','utf8')),O='/tmp/y/';fs.mkdirSync(O,{recursive:true});
const H={'user-agent':'Mozilla/5.0 (compatible; NeVarNeYokBot/1.0; +https://nevarneyok.net.tr)'};const w=(ms)=>new Promise(r=>setTimeout(r,ms));
const g=async(u)=>{try{const r=await fetch(u,{headers:H,signal:AbortSignal.timeout(20000)});return{s:r.status,t:await r.text()}}catch(e){return{s:0,t:String(e)}}};
const D={};for(const[k,L]of Object.entries(U)){const kok=new URL(L[0]).origin;D[k]={robots:(await g(kok+'/robots.txt')).t.slice(0,1500),n:[]};const adet=k=='Bilkent Bilet'?60:3;
  for(const u of L.slice(0,adet)){const r=await g(u);await w(1200);const t=r.t.replace(/<style[\s\S]*?<\/style>/g,'');if(k=='Bilkent Bilet'){let b=null;try{const s=JSON.parse((t.match(/seats:\s*(\[[\s\S]*?\])\s*,\s*\n/)||[])[1]||'[]'),a=s.filter(x=>x.hidden!=='Y'&&x.closed!=='Y');b=[a.filter(x=>x.unavailable==='N').length,a.length]}catch{}D[k].n.push([u,r.s,b,(t.match(/<title>([^<]*)/)||[])[1]])}
    else D[k].n.push([u,r.s,[...t.matchAll(/.{60}(kalan|kapasite|stok|stock|remaining|quota|kontenjan|availab|boş koltuk|tükenmek|son \d+ bilet|capacity).{90}/gi)].slice(0,14).map(m=>m[0])])}}
{const r=await g('https://bugece.co/api/list?page=1&pageSize=3&indices=events&city=ankara');D.bugeceApi=[r.s,r.t.slice(0,6000)]}
{const r=await g('https://apimain.operabale.gov.tr/v1/web/temsil/program/listele?sehir=&sahne=&grup=&tur=&page=1&limit=3');D.dobApi=[r.s,r.t.slice(0,6000)]}
fs.writeFileSync(O+'yer.json',JSON.stringify(D,null,1));console.log(JSON.stringify(D).slice(0,3000));
