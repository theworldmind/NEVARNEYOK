// Kaynak yoklaması: robots.txt ve izin veriliyorsa seans sayfasının yapısı. Kendini NeVarNeYokBot diye tanıtır.
import { chromium } from "playwright"; import fs from "node:fs"; fs.mkdirSync("out", { recursive: true });
const UA = "Mozilla/5.0 (compatible; NeVarNeYokBot/1.0; +https://nevarneyok.net.tr)", H = { "user-agent": UA };
for (const h of ["www.biletiva.com", "biletinbu.com", "www.paribucineverse.com", "www.cinemapink.com", "www.cinetime.com.tr", "www.avsarsinema.com.tr"]) {
  let t; try { const r = await fetch("https://" + h + "/robots.txt", { headers: H, signal: AbortSignal.timeout(20000) }); t = r.status + "\n" + (await r.text()).slice(0, 3000); } catch (e) { t = "HATA " + (e.cause?.code || e); }
  fs.writeFileSync("out/robots-" + h + ".txt", t); console.log(h, t.slice(0, 400)); }
const izin = (h, p) => { const t = fs.readFileSync("out/robots-" + h + ".txt", "utf8"); if (/^HATA/.test(t)) return false; if (!/^200/.test(t)) return /^404/.test(t); let u = false; for (const l of t.split("\n")) { const m = l.match(/^\s*(user-agent|disallow)\s*:\s*(\S*)/i); if (!m) continue; if (/agent/i.test(m[1])) u = m[2] == "*" || /nevarneyok/i.test(m[2]); else if (u && m[2] && p.startsWith(m[2].replace(/\*.*$/, ""))) return false; } return true; };
const b = await chromium.launch(), c = await b.newContext({ userAgent: UA, locale: "tr-TR" });
for (const [ad, u] of [["biletiva", "https://www.biletiva.com/seats/ARCADIUM_SINEMALARI/395461"], ["biletinbu", "https://biletinbu.com/tr/seans-secimi/aile-arasinda-2"], ["paribu", "https://www.paribucineverse.com/"]]) {
  const x = new URL(u); if (!izin(x.host, x.pathname)) { fs.writeFileSync("out/" + ad + ".txt", "robots izin vermiyor ya da okunamadı"); continue; }
  const p = await c.newPage(), L = []; p.on("response", async (r) => { const ct = r.headers()["content-type"] || ""; if (/json/.test(ct)) L.push(r.request().method() + " " + r.url() + "\n" + (await r.text().catch(() => "")).slice(0, 1500)); });
  try { const r = await p.goto(u, { timeout: 40000, waitUntil: "domcontentloaded" }); await p.waitForTimeout(7000); fs.writeFileSync("out/" + ad + ".txt", r.status() + " " + p.url() + "\n" + (await p.innerText("body")).slice(0, 5000) + "\n=====\n" + L.join("\n---\n")); fs.writeFileSync("out/" + ad + ".html", (await p.content()).slice(0, 300000)); await p.screenshot({ path: "out/" + ad + ".jpg", type: "jpeg", quality: 60 }); } catch (e) { fs.writeFileSync("out/" + ad + ".txt", "HATA " + e.message.slice(0, 300)); }
  await p.close(); }
await b.close();
