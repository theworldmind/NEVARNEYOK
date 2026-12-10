// Kampüs · Hukuk (kullanıcı isteği, 09.12.2026: "şu an sadece hukuk fakülteleri; kendi harita kısmı olsun; etkinliğin yeri, saati… ilk şeyimiz HUKUK").
// Her hukuk fakültesinin kendi sitesindeki etkinlik/duyuru sayfalarından yaklaşan etkinlikleri (seminer, konferans, panel, söyleşi,
// sempozyum, kurgusal duruşma…) bulur; detay sayfasından yalnızca olguları alır: ad, gün, saat, yer, çevrim içi mi, afiş adresi, bağlantı.
// Duyuru metni saklanmaz (hukuki kurallar: yalnızca olgular). robots.txt'e ve Crawl-delay'e uyulur (fetchText), bot koruması aşılmaz.
// Çıktı: data/kampus/hukuk.json  {guncel, fak: {id: {ad, kisa, il, site, lat, lng, n}}, e: [etkinlik…]}
//        data/kampus/onbellek.json (detay sayfası sonuçları: aynı duyuru her gün yeniden okunmaz), data/kampus/yer.json (fakülte konumları)
import { fetchText, BOT } from "./lib/net.mjs";
import { FAK, SEED } from "./lib/hukuk-fak.mjs";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const DIR = join(ROOT, "data/kampus");
const rj = async (f, d) => { try { return JSON.parse(await readFile(join(DIR, f), "utf8")); } catch { return d; } };
const log = (...a) => console.log(...a);
const T0 = Date.now(), BUDGET = (+process.env.DK || 40) * 60e3;
const TZ = "Europe/Istanbul";
const todayS = new Intl.DateTimeFormat("sv-SE", { timeZone: TZ }).format(new Date());
const addD = (s, n) => { const d = new Date(s + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const LO = addD(todayS, -45), HI = addD(todayS, 150);

/* ---------- metin yardımcıları ---------- */
const ENT = { amp: "&", nbsp: " ", quot: '"', apos: "'", lt: "<", gt: ">", rsquo: "’", lsquo: "‘", ldquo: "“", rdquo: "”", ndash: "–", mdash: "—", hellip: "…", ccedil: "ç", Ccedil: "Ç", ouml: "ö", Ouml: "Ö", uuml: "ü", Uuml: "Ü" };
const dec = (s) => String(s || "").replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16))).replace(/&([a-z]+);/gi, (m, n) => ENT[n] ?? m);
const strip = (h) => dec(String(h || "").replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<noscript[\s\S]*?<\/noscript>/gi, " ").replace(/<br\s*\/?>|<\/(p|div|li|h\d|tr|td)>/gi, "\n").replace(/<[^>]+>/g, " ")).replace(/[ \t\u00a0]+/g, " ").replace(/\s*\n\s*/g, "\n").trim();
const low = (s) => String(s || "").toLocaleLowerCase("tr");
const abs = (h, base) => { try { const u = new URL(dec(h).trim(), base); u.hash = ""; return u.href; } catch { return null; } };
const meta = (h, p) => { const m = h.match(new RegExp(`<meta[^>]+(?:property|name)=["']${p}["'][^>]*>`, "i")); return m ? dec((m[0].match(/content=["']([^"']*)["']/i) || [])[1] || "") : ""; };

/* ---------- etkinlik mi? ---------- */
const EVW = /klini[ğk]|oturum|semin[eé]r|konferans|panel|s[öo]yle[şs]i|sempozyum|kongre|[çc]al[ıi][şs]tay|yuvarlak masa|webinar|web semineri|konu[şs]ma|konuk|kurgusal duru[şs]ma|moot|zirve|forum|at[öo]lye|tart[ıi][şs]ma|anma|a[çc][ıi]k ders|[şs]enli[ğg]|kariyer g[üu]n|imza g[üu]n|film g[öo]sterim|davet|etkinli[ğk]|bulu[şs]ma|sohbet|sertifika program|okuma grubu|m[üu]nazara|yar[ıi][şs]ma|lecture|talk|symposium|conference|workshop|seminar|event/i;
const NOT = /s[ıi]nav|final|b[üu]t[üu]nleme|vize |mazeret|ders program|ders kay[ıi]t|kay[ıi]t yenile|harç|har[çc] |burs|ihale|sonu[çc]lar[ıi]|yerle[şs]tirme|kontenjan|yatay ge[çc]i[şs]|dikey ge[çc]i[şs]|y[öo]netmeli[kğ]|y[öo]nerge|se[çc]im takvim|vefat|taziye|ba[şs]sa[ğg]l[ıi][ğg][ıi]|tebrik|kutlar[ıi]z|kutlama mesaj|ilan[ıi]?$|kadro|personel|akademik takvim|mezuniyet t[öo]reni|diploma|staj ba[şs]vuru|anket|obs |[öo][ğg]renci i[şs]leri|hizmet al[ıi]m|ziyaret etti|ziyaret ger[çc]ekle|tamamland[ıi]|d[üu]zenlendi|ger[çc]ekle[şs]tirildi|yap[ıi]ld[ıi]|sona erdi|tamamlad[ıi]|kat[ıi]ld[ıi]|ödül|birincili[ğk]|derece elde|ba[şs]ar[ıi]|ile imzaland|protokol imzala|ger[çc]ekle[şs]tirilmi[şs]tir|d[üu]zenledi\b|yap[ıi]lm[ıi][şs]t[ıi]r|sundu\b|se[çc]ildi|[öo]ne [çc][ıi]k|idari izin|lise|aday [öo][ğg]renci|tercih|^(fak[üu]ltemiz (?:[öo][ğg]retim|dekan|ara[şs]t[ıi]rma|[öo][ğg]renci)|dekan[ıi]m[ıi]z|[öo][ğg]rencilerimiz|[öo][ğg]retim [üu]yemiz|akademisyen(?:ler)?imiz)|^(t[üu]m|b[üu]t[üu]n|daha fazla|devam[ıi])\b|^(etkinlikler|sempozyumlar|seminerler|konferanslar|duyurular|haberler|events)$/i;
// hukukla ilgili mi (fakülte sayfasının kenarındaki üniversite geneli etkinlikleri elemek için; bağlantı adresinde hukuk/law geçiyorsa gerekmez)
const LAW = /hukuk|tahkim|dava|yarg[ıi]|anayasa|ceza|mahkeme|avukat|baro|h[âa]kim|savc[ıi]|kanun|mevzuat|s[öo]zle[şs]me|uyu[şs]mazl[ıi]k|insan haklar|medeni|bor[çc]lar|icra|iflas|vergi|ki[şs]isel veri|kvkk|arabulucu|noter|adalet|kurgusal|moot|telif|fikri m[üu]lkiyet|rekabet|t[üu]ketici|sosyal g[üu]venlik|aihm|demokrasi|hukuk[çc]u|law|legal|justice|court|rights|arbitration|constitution|ma[ğg]dur|su[çc]|vatanda[şs]l[ıi]k|m[üu]nazara/i;
const cleanT = (t) => String(t || "").replace(/^\s*\d{1,2}[./ ](?:\d{1,2}|[a-zçğıöşü]+)[./ ]\d{4}\s*[-–|:]?\s*/i, "").replace(/\s*(devam[ıi]n[ıi] oku|detayl[ıi] bilgi|devam[ıi]|read more|daha fazla)\s*[›»>…]*\s*$/i, "").replace(/\s+/g, " ").trim();
const GEN = /^(?:etkinlik\S*|ge[çc]mi[şs]|g[üu]ncel|t[üu]m|duyuru\S*|haber\S*|konferans\S*|kongre\S*|sempozyum\S*|semin[eé]r\S*|panel\S*|s[öo]yle[şs]i\S*|[çc]al[ıi][şs]tay\S*|ve|ile|[\/,&|·-]|fak[üu]lte\S*|hukuk|events?|news|ak[ıi][şs]|takvim\S*)$/i;
const isEv = (t) => { t = cleanT(t); const tl = low(t); if (/category archives|program bilgileri|k[üu]lt[üu]r merkezi$|mesaj[ıi]|idari izin|ders(?:i)? kapsam/.test(tl)) return false; if (/[<>=;{}]|url\(|%[0-9a-f]{2}|rel=|class=|menu-item/i.test(t)) return false; const W = t.split(" ");
  return t.length >= 12 && t.length <= 200 && W.length >= 3 && W.length <= 22 && W.filter((w) => !GEN.test(w)).length >= 2 && EVW.test(tl) && !NOT.test(tl); };
const TUR = [[/kurgusal duru[şs]ma|moot/i, "Kurgusal duruşma"], [/sempozyum|symposium/i, "Sempozyum"], [/kongre/i, "Kongre"], [/konferans|conference|lecture/i, "Konferans"], [/panel/i, "Panel"], [/s[öo]yle[şs]i|sohbet|talk/i, "Söyleşi"], [/[çc]al[ıi][şs]tay|workshop|at[öo]lye/i, "Çalıştay"], [/yuvarlak masa|tart[ıi][şs]ma/i, "Yuvarlak masa"], [/semin[eé]r|webinar|seminar/i, "Seminer"], [/a[çc][ıi]k ders|e[ğg]itim|sertifika/i, "Eğitim"], [/m[üu]nazara|yar[ıi][şs]ma/i, "Yarışma"], [/kariyer|tan[ıi]t[ıi]m g[üu]n/i, "Kariyer"], [/film|g[öo]sterim/i, "Gösterim"], [/anma/i, "Anma"], [/[şs]enlik|festival/i, "Şenlik"]];
const turOf = (t) => (TUR.find(([r]) => r.test(t)) || [0, "Etkinlik"])[1];

/* ---------- tarih, saat, yer ---------- */
const MON = "ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik";
const MI = { ocak: 1, şubat: 2, subat: 2, mart: 3, nisan: 4, mayıs: 5, mayis: 5, haziran: 6, temmuz: 7, ağustos: 8, agustos: 8, eylül: 9, eylul: 9, ekim: 10, kasım: 11, kasim: 11, aralık: 12, aralik: 12 };
const EN = { january: 1, february: 2, march: 3, april: 4, may: 5, june: 6, july: 7, august: 8, september: 9, october: 10, november: 11, december: 12 };
const p2 = (n) => String(n).padStart(2, "0");
// yılı yazmayan tarih: bu yıl ya da (aralık–ocak geçişi) gelecek yıl; yalnızca 45 gün öncesi ile 120 gün sonrası arasında kabul edilir, yoksa yok sayılır
const yearless = (y, m, d) => { for (const yy of [y, y + 1, y - 1]) { const s = okD(yy, m, d); if (s && s >= LO && s <= addD(todayS, 120)) return s; } return null; };
const okD = (y, m, d) => y >= 2024 && y <= 2030 && m >= 1 && m <= 12 && d >= 1 && d <= 31 ? `${y}-${p2(m)}-${p2(d)}` : null;
const NAMED = /^\s*(?:[üu]niversite|anma|atat[üu]rk|deprem|cumhuriyet bayram|zafer|kamp[üu]s|yerle[şs]ke|mahalle|cadde|cad\.|bulvar|stad|g[üu]n[üu] ve|ulusal egemenlik|gen[çc]lik ve spor|demokrasi ve mill)/;
function datesIn(text, refYear) {
  const out = [], t = low(text);
  for (const m of t.matchAll(/(?<![\d.])(\d{1,2})[./](\d{1,2})[./](20\d\d)(?![\d])/g)) { const s = okD(+m[3], +m[2], +m[1]); if (s) out.push({ s, i: m.index, n: m[0].length }); }
  for (const m of t.matchAll(new RegExp(`(?<!\\d)(\\d{1,2})(?:\\s*[-–]\\s*\\d{1,2})?\\s+(${MON})(?:\\s+(20\\d\\d))?`, "g"))) {
    if (!m[3] && NAMED.test(t.slice(m.index + m[0].length, m.index + m[0].length + 30))) continue; // "29 Mayıs Üniversitesi", "10 Kasım Atatürk'ü anma"
    const s = m[3] ? okD(+m[3], MI[m[2]], +m[1]) : yearless(refYear, MI[m[2]], +m[1]); if (s) out.push({ s, i: m.index, n: m[0].length, noYear: !m[3] });
  }
  for (const m of t.matchAll(/(?<!\d)(\d{1,2})\s+(january|february|march|april|may|june|july|august|september|october|november|december)(?:\s+(20\d\d))?/g)) { const s = m[3] ? okD(+m[3], EN[m[2]], +m[1]) : yearless(refYear, EN[m[2]], +m[1]); if (s) out.push({ s, i: m.index, n: m[0].length, noYear: !m[3] }); }
  for (const m of t.matchAll(/(20\d\d)-(\d\d)-(\d\d)/g)) { const s = okD(+m[1], +m[2], +m[3]); if (s) out.push({ s, i: m.index, n: m[0].length, iso: 1 }); }
  return out.sort((a, b) => a.i - b.i);
}
const timeNear = (t, i) => { const w = t.slice(Math.max(0, i - 60), i + 140); const m = w.match(/saat\s*:?\s*(\d{1,2})[.:](\d{2})/i) || w.match(/(?<![\d.\/])([01]?\d|2[0-3])[.:]([0-5]\d)(?![\d.\/])/); return m && +m[1] >= 8 && +m[1] <= 22 && +m[2] % 5 === 0 ? `${p2(+m[1])}:${m[2]}` : ""; };
const PLACE = /((?:[A-ZÇĞİÖŞÜ0-9][\wçğıöşüÇĞİÖŞÜ.'’\-]*\s+){0,6}(?:Konferans Salonu|Toplantı Salonu|Seminer Salonu|Senato Salonu|Kültür Merkezi|Kongre Merkezi|Oditoryum(?:u)?|Amfi(?:si)?|Amfitiyatro(?:su)?|Derslik|Dersliği|Salonu|Kütüphanesi|Kampüsü|Yerleşkesi|Fakültesi Binası|Hall|Auditorium))/;
const ONLINE = /zoom|online|çevrim ?içi|cevrim ?ici|youtube|teams|webex|google meet|uzaktan/i;

/* ---------- ağ ---------- */
const get = async (u) => { if (Date.now() - T0 > BUDGET) return { status: 0, text: "" }; return fetchText(u, { timeout: 15000, retries: 0 }); };
const okH = (r) => r && r.status === 200 && r.text && /hukuk|faculty of law|law/i.test(r.text.slice(0, 60000));

const slugify = (s) => low(s).replace(/[çğıöşü]/g, (c) => ({ ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u" })[c]).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 70);
const short = (ad) => /Hacı Bayram Veli/.test(ad) ? "GAZİ HUKUK" : ad.replace(/^İhsan Doğramacı /, "").replace(/ Üniversitesi$/, "") + " Hukuk";
const fid = (dom) => dom.replace(/\.edu\.tr$/, "").replace(/[^a-z0-9]+/g, "-");

const cache = await rj("onbellek.json", {}); // url → {t, d, s, yer, onl, img, tur, ok, at}
const yer = await rj("yer.json", {});        // fid → {lat, lng, q, at} | {yok:1, at}
const old = await rj("hukuk.json", { e: [] });

/* ---------- liste sayfasından adaylar ---------- */
function items(html, base, facHost) {
  const R = [], seen = new Set();
  for (const m of html.matchAll(/<a\b([^>]*?)href=["']([^"'#]+)["']([^>]*)>([\s\S]{0,600}?)<\/a>/gi)) {
    const u = abs(m[2], base); if (!u || !/^https?:/.test(u) || seen.has(u)) continue;
    let t = strip(m[4]).replace(/\s+/g, " ").trim(); const tt = (m[1] + m[3]).match(/title=["']([^"']{12,240})["']/i);
    if ((!t || t.length < 12) && tt) t = dec(tt[1]);
    // "Devamı", "Detay" gibi bağlantılarda başlık hemen önceki metindir
    if (!t || t.length < 12 || /^(devam[ıi]|devam[ıi]n[ıi] oku|detay|detaylar|ayr[ıi]nt[ıi]|incele|oku|more|read more|t[ıi]klay[ıi]n[ıi]z)\b/i.test(t)) { let a0 = Math.max(0, m.index - 700); const g = html.indexOf(">", a0); if (g > 0 && g < m.index) a0 = g + 1;
      const ctx = strip(html.slice(a0, m.index)).split("\n").map((x) => x.trim()).filter((x) => x.length >= 12 && !/[<>=;{}]|url\(|%[0-9a-f]{2}/i.test(x)); t = (ctx.slice(-1)[0] || "").slice(-200); }
    if (!isEv(t)) continue;
    if (/\.(pdf|docx?|xlsx?|jpe?g|png)(\?|$)/i.test(u) && !/afi[şs]|poster/i.test(u + t)) continue;
    let host; try { host = new URL(u).host; } catch { continue; }
    if (!host.endsWith(facHost.split(".").slice(-3).join("."))) continue; // yalnızca üniversitenin kendi alanı
    seen.add(u); R.push({ u, t: t.slice(0, 200) });
  }
  return R;
}

/* ---------- detay sayfası ---------- */
async function detail(u, listTitle, refDate) {
  const c = cache[u];
  if (c && (c.ok || Date.now() - c.at < 7 * 864e5)) return c;
  const r = await get(u);
  if (r.status !== 200 || !r.text) { const x = { ok: 0, at: Date.now() }; if (r.status === 404) cache[u] = x; return null; }
  const h = r.text;
  // JSON-LD Event varsa onu kullan
  for (const m of h.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    try { const j = JSON.parse(m[1]); const L = [].concat(j["@graph"] || j); const ev = L.find((x) => /Event/.test(x?.["@type"]));
      if (ev?.startDate) { const sd = String(ev.startDate); const x = { ok: 1, at: Date.now(), t: dec(ev.name || listTitle).slice(0, 200), d: sd.slice(0, 10), s: /T(\d\d:\d\d)/.test(sd) ? sd.match(/T(\d\d:\d\d)/)[1] : "", yer: dec(ev.location?.name || "").slice(0, 120), onl: /Online/i.test(ev.eventAttendanceMode || "") ? 1 : 0, img: [].concat(ev.image || [])[0]?.url || [].concat(ev.image || [])[0] || "" };
        x.tur = turOf(x.t); cache[u] = x; return x; } } catch {}
  }
  const title = (dec((h.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i) || [])[1] ? strip(h.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i)[1]) : "") || meta(h, "og:title") || listTitle).replace(/\s*[|–-]\s*[^|–-]*(Üniversitesi|University|Fakültesi)[^|–-]*$/i, "").trim();
  const main = (h.match(/<article[\s\S]*?<\/article>/i) || h.match(/<main[\s\S]*?<\/main>/i) || [h])[0];
  const text = strip(main).slice(0, 12000);
  const lt = cleanT(listTitle), ht = cleanT(title), T = isEv(ht) ? ht : lt;
  const ref = (refDate || todayS);
  const year = +ref.slice(0, 4);
  // tarih: önce başlıkta, sonra metinde "tarih/saat/gün" sözcüklerine yakın olanlar; yayın tarihinden önceki günler sayılmaz
  const cand = [...datesIn(T, year).map((x) => ({ ...x, src: "b", w: 3 })), ...datesIn(text, year).map((x) => ({ ...x, src: "m", w: 0 }))];
  for (const x of cand) {
    if (x.src === "m") { const w = low(text.slice(Math.max(0, x.i - 50), x.i + 120)); if (/tarih|saat|g[üu]n[üu]|date|time|tarihinde|günü|saat\s*\d/.test(w)) x.w += 2; if (timeNear(text, x.i)) x.w += 2; if (/yay[ıi]n|g[üu]ncelle|olu[şs]tur|kay[ıi]t|son ba[şs]vuru/.test(w)) x.w -= 3; }
  }
  const good = cand.filter((x) => x.s >= LO && x.s <= HI && x.w > -2).sort((a, b) => b.w - a.w || (a.s >= todayS ? 0 : 1) - (b.s >= todayS ? 0 : 1));
  const best = good[0];
  if (!best) { cache[u] = { ok: 0, at: Date.now() }; return null; }
  const s = best.src === "b" ? (timeNear(T, best.i) || timeNear(text, (datesIn(text, year).find((y) => y.s === best.s) || { i: -1 }).i ?? -1)) : timeNear(text, best.i);
  const di = best.src === "m" ? best.i : (datesIn(text, year).find((y) => y.s === best.s) || { i: 0 }).i;
  const pm = (T + "\n" + text.slice(Math.max(0, di - 250), di + 350)).match(PLACE);
  let place = pm ? pm[1].replace(/^(?:Saat|Tarih|Yer|Adres|Mekan|Mekân)\s*:?\s*/i, "").replace(/^[\d.:\s]+/, "").trim().slice(0, 100) : "";
  if (/kural|s[ıi]nav|duyuru|program|^\d|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık|pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar/i.test(place) || place.split(" ").length < 2) place = "";
  let img = meta(h, "og:image");
  const bimg = [...main.matchAll(/<img[^>]+src=["']([^"']+)["'][^>]*>/gi)].map((m) => abs(m[1], r.url)).find((x) => x && /afi[şs]|poster|duyuru|etkinlik|upload|files|image/i.test(x) && !/logo|icon|sprite|avatar|flag|bayrak/i.test(x));
  if (bimg) img = bimg; else if (img) img = abs(img, r.url);
  if (img && /logo|default|placeholder|favicon/i.test(img)) img = "";
  const x = { ok: 1, at: Date.now(), t: T.replace(/\s+/g, " ").slice(0, 200), d: best.s, s: s || "", yer: place, onl: ONLINE.test(T + " " + text.slice(0, 3000)) && !place ? 1 : 0, img: img || "", tur: turOf(T) };
  cache[u] = x; return x;
}

/* ---------- konum ---------- */
let lastGeo = 0, geoQ = Promise.resolve();
const geo = (f) => (geoQ = geoQ.then(() => geo1(f), () => geo1(f)));
async function geo1(f) {
  const id = fid(f[2]); const y = yer[id];
  if (y && (y.lat || Date.now() - y.at < 20 * 864e5)) return y;
  const qs = [`${f[0]} Hukuk Fakültesi`, f[0], f[0].replace(/ Üniversitesi$/, "") + " University"];
  for (const q of qs) {
    const w = 1100 - (Date.now() - lastGeo); if (w > 0) await new Promise((r) => setTimeout(r, w)); lastGeo = Date.now();
    try {
      const r = await fetch(`https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&countrycodes=tr&accept-language=tr&q=${encodeURIComponent(q + ", " + f[1])}`, { headers: { "User-Agent": `${BOT}/1.0 (+https://nevarneyok.net.tr; contact.openmind.vision@gmail.com)` } });
      if (!r.ok) { log(`  konum: Nominatim ${r.status}`); break; } const L = await r.json();
      const hit = L.find((x) => /hukuk|law/i.test(x.display_name)) || (q !== qs[0] ? L.find((x) => /universit|üniversite|kampüs|kampus|yerleşke|college/i.test(x.display_name + " " + x.type + " " + x.category)) : null);
      if (hit) return (yer[id] = { lat: +(+hit.lat).toFixed(5), lng: +(+hit.lon).toFixed(5), q, at: Date.now() });
    } catch { break; }
  }
  return (yer[id] = { yok: 1, at: Date.now() });
}
// Kullanıcının belirlediği konumlar (CLAUDE.md: Gazi Hukuk = Beşevler yerleşkesi)
const FIX = { hbv: { lat: 39.9347, lng: 32.8282 } };

/* ---------- Ankara Hacı Bayram Veli (GAZİ HUKUK): site tek sayfalık uygulama; etkinlikleri sayfanın kendi kullandığı açık listeden okunur
   (probe.yml 09.12.2026: POST /api/events/getRange {pageIndex, pageSize, pageId}; hukuk sayfasının pageId'si). robots.txt'e uyulur. ---------- */
async function hbv(f, id) {
  const F = { ad: f[0], kisa: short(f[0]), il: ilId(f[1]), site: "https://www.hbv.edu.tr/hukuk", n: 0, ...FIX.hbv }, E = [];
  const { robotsAllows } = await import("./lib/net.mjs");
  for (const kind of ["events", "announcements"]) {
    const u = `https://www.hbv.edu.tr/api/${kind}/getRange`; if (!(await robotsAllows(u)).ok) { log("  hbv: robots izin vermiyor " + kind); continue; }
    try {
      const r = await fetch(u, { method: "POST", headers: { "User-Agent": `${BOT}/1.0 (+https://nevarneyok.net.tr)`, "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ pageIndex: 1, pageSize: 30, pageId: "142f7376-36be-4c3d-9bea-ac44fa740b09" }), signal: AbortSignal.timeout(20000) });
      const j = await r.json(); const L = j.posts?.standard || j.posts || j.news || [];
      const A = [...(Array.isArray(L) ? L : []), ...(Array.isArray(j.posts?.emphasized) ? j.posts.emphasized : [])];
      if (A[0] && kind === "events") log("  hbv alanlar: " + Object.keys(A[0]).join(","));
      for (const x of A) {
        const title = cleanT(dec(x.title || "").replace(/^[\s"“”']+|[\s"“”']+$/g, "").replace(/["“”]/g, "").replace(/\s+(?:paneline|seminerine|konferans[ıi]na|s[öo]yle[şs]isine|sempozyumuna|etkinli[ğg]ine)\s+t[üu]m ilgilileri davet ediyoruz\.?$/i, (m) => " " + m.trim().split(/\s+/)[0].replace(/(ne|ine|[ıi]na|sine|una|[ğg]ine)$/i, "")).replace(/ panel$/i, " Paneli")), html = (() => { const out = []; const walk = (o) => { if (typeof o === "string") out.push(o); else if (o && typeof o === "object") for (const v of Object.values(o)) walk(v); }; try { walk(JSON.parse(x.content || "{}")); } catch { out.push(String(x.content || "")); } return out.join("\n"); })();
        const text = strip(html + "\n" + (x.shortContent || ""));
        const ds = String(x.startDate || x.eventDate || x.beginDate || x.eventStartDate || "");
        let d = /^\d{4}-\d\d-\d\d/.test(ds) ? ds.slice(0, 10) : "", s = /T(\d\d:\d\d)/.test(ds) ? ds.match(/T(\d\d:\d\d)/)[1] : "";
        if (!d) { const D = datesIn(title + "\n" + text, +todayS.slice(0, 4)).filter((y) => y.s >= LO && y.s <= HI); const b = D.find((y) => timeNear(title + "\n" + text, y.i)) || D[0];
          if (b) { d = b.s; s = timeNear(title + "\n" + text, b.i); } else if (kind === "events" && /^\d{4}-\d\d-\d\d/.test(x.date || "")) { d = x.date.slice(0, 10); s = /T(\d\d:\d\d)/.test(x.date) && x.date.slice(11, 16) !== "00:00" ? x.date.slice(11, 16) : ""; } }
        if (!d || d < LO || d > HI || !isEv(title)) continue;
        const loc = cleanT(dec(typeof x.location === "string" ? x.location : x.location?.name || "")); const pm = loc ? [0, loc] : (title + "\n" + text).match(PLACE); const img = x.coverImage ? abs(x.coverImage, "https://www.hbv.edu.tr/") : "";
        E.push({ u: `https://www.hbv.edu.tr/hukuk/${kind === "events" ? "etkinlikler" : "duyurular"}/${x.slug || ""}`.replace(/\/$/, ""), ok: 1, t: title.slice(0, 200), d, s, yer: pm ? pm[1].trim().slice(0, 100) : "", onl: ONLINE.test(title + " " + text.slice(0, 2000)) && !pm ? 1 : 0, img, tur: turOf(title) });
      }
    } catch (e) { log(`  hbv ${kind}: ${e.message}`); }
  }
  const seen = new Set(), U = E.filter((e) => { const k = slugify(e.t).slice(0, 40) + e.d; if (seen.has(k)) return false; seen.add(k); return true; });
  F.n = U.filter((e) => e.d >= todayS).length; return { id, F, E: U };
}

/* ---------- fakülte fakülte ---------- */
async function one(f) {
  const [ad, il, dom, site] = f, id = fid(dom);
  const cands = [site, SEED[ad], `https://hukuk.${dom}/`, `https://www.hukuk.${dom}/`, `https://law.${dom}/`, `https://www.${dom}/hukuk`, `https://${dom}/hukuk`, `https://hukukfakultesi.${dom}/`].filter(Boolean);
  let home = null;
  if (dom === "hbv.edu.tr") return hbv(f, id);
  for (const u of [...new Set(cands)]) { const r = await get(u); if (okH(r)) { home = r; break; } }
  if (!home) { const r = await get(`https://www.${dom}/`); // üniversitenin ana sayfasındaki "Hukuk Fakültesi" bağlantısı
    const l = r.status === 200 ? [...r.text.matchAll(/<a\b[^>]*href=["']([^"'#]+)["'][^>]*>([\s\S]{0,160}?)<\/a>/gi)].map((m) => [abs(m[1], r.url), strip(m[2])]).find(([u, t]) => u && /hukuk fak|faculty of law|^hukuk$/i.test(t.trim())) : null;
    if (l) { const r2 = await get(l[0]); if (okH(r2)) home = r2; } }
  const F = { ad, kisa: short(ad), il: ilId(il), site: home?.url || SEED[ad] || "", n: 0 };
  const g = FIX[id] || await geo(f); if (g?.lat) { F.lat = g.lat; F.lng = g.lng; }
  if (!home) return { id, F, E: [] };
  const facHost = new URL(home.url).host;
  // liste sayfaları: tohum + fakülte ana sayfasındaki etkinlik/duyuru/haber bağlantıları
  const L = new Set([home.url]); if (SEED[ad]) L.add(SEED[ad]);
  for (const m of home.text.matchAll(/<a\b[^>]*href=["']([^"'#]+)["'][^>]*>([\s\S]{0,160}?)<\/a>/gi)) {
    const u = abs(m[1], home.url), t = strip(m[2]); if (!u) continue;
    if (/etkinlik|event|duyuru|haber|announcement|news|semin|konferans/i.test(u + " " + t) && !/akademik.?takvim|academic.?calendar|s[ıi]nav|ders/i.test(u + " " + t) && new URL(u).host.endsWith(dom)) L.add(u);
    if (L.size >= 5) break;
  }
  const C = new Map();
  for (const u of L) {
    const r = u === home.url ? home : await get(u); if (r.status !== 200) continue;
    const onFac = /hukuk|law/i.test(r.url);
    for (const it of items(r.text, r.url, dom)) {
      if (!/hukuk|law/i.test(it.u) && !LAW.test(it.t)) continue; // fakülte sayfasının kenarındaki ya da üniversite genelindeki hukuk dışı etkinlikler girmez
      if (!onFac && !/hukuk|law/i.test(it.t + " " + it.u)) continue;
      if (!C.has(it.u)) C.set(it.u, it);
    }
  }
  const E = [];
  for (const it of [...C.values()].slice(0, 25)) {
    const x = await detail(it.u, it.t);
    if (!x || !x.ok || !x.d || x.d < LO || x.d > HI) continue;
    if (!isEv(x.t)) continue;
    E.push({ u: it.u, ...x });
  }
  F.n = E.filter((e) => e.d >= todayS).length;
  return { id, F, E };
}

// il adı → il kimliği (data/cities.json)
const CITIES = JSON.parse(await readFile(join(ROOT, "data/cities.json"), "utf8")).cities;
const IL = Object.fromEntries(Object.entries(CITIES).map(([k, v]) => [low(v.name), k]));
const ilId = (n) => IL[low(n)] || low(n).replace(/[çğıöşü]/g, (c) => ({ ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u" })[c]);

const ONLY = process.env.ONLY ? new RegExp(process.env.ONLY, "i") : null;
const Q = FAK.filter((f) => !ONLY || ONLY.test(f[0] + " " + f[1])); const res = [];
await Promise.all(Array.from({ length: 8 }, async () => { while (Q.length) { const f = Q.shift(); try { const r = await one(f); res.push(r); log(`${r.E.length ? "✓" : "·"} ${f[0]} · ${f[1]}: ${r.E.length} etkinlik${r.F.lat ? "" : " (konum yok)"}`); for (const e of r.E.slice(0, 4)) log(`     ${e.d} ${e.s || "--:--"} ${e.tur.padEnd(12)} ${e.t.slice(0, 90)}${e.yer ? " @ " + e.yer : ""}${e.onl ? " [çevrim içi]" : ""}`); } catch (e) { log(`! ${f[0]}: ${e.message}`); } } }));

/* ---------- birleştir ve yaz ---------- */
const fak = {}, ev = [];
for (const { id, F, E } of res) {
  fak[id] = F;
  const seen = new Set();
  for (const e of E) {
    const k = slugify(e.t) + e.d; if (seen.has(k)) continue; seen.add(k);
    ev.push({ slug: `k-${id}-${slugify(e.t)}-${e.d.slice(5).replace("-", "")}`, title: e.t, d: e.d, t: e.s, fak: id, il: F.il, tur: e.tur, yer: e.yer, onl: e.onl, img: e.img, url: e.u });
  }
}
// bu çalışmada okunamayan fakültenin (süre/bağlantı) yaklaşan etkinlikleri korunur
for (const e of old.e || []) if (!fak[e.fak] && e.d >= todayS) { ev.push(e); fak[e.fak] ||= (old.fak || {})[e.fak]; }
ev.sort((a, b) => (a.d + a.t).localeCompare(b.d + b.t));
// önbellek: 120 günden eski kayıtları at
for (const [u, x] of Object.entries(cache)) if (Date.now() - x.at > 120 * 864e5) delete cache[u];
await mkdir(DIR, { recursive: true });
await writeFile(join(DIR, "hukuk.json"), JSON.stringify({ guncel: new Date().toISOString(), fak, e: ev }));
await writeFile(join(DIR, "onbellek.json"), JSON.stringify(cache));
await writeFile(join(DIR, "yer.json"), JSON.stringify(yer));
const up = ev.filter((e) => e.d >= todayS);
log(`\nÖZET: ${Object.keys(fak).length} fakülte, ${Object.values(fak).filter((f) => f.n).length} fakültede yaklaşan etkinlik, ${up.length} yaklaşan etkinlik (${up.filter((e) => e.t).length} saatli, ${up.filter((e) => e.yer).length} yerli, ${up.filter((e) => e.onl).length} çevrim içi, ${up.filter((e) => e.img).length} görselli); konumu bilinen fakülte ${Object.values(fak).filter((f) => f.lat).length}; süre ${Math.round((Date.now() - T0) / 1000)} sn`);
const byIl = {}; for (const e of up) byIl[e.il] = (byIl[e.il] || 0) + 1; log("İl il:", JSON.stringify(byIl));
process.exit(0);
