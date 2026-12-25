// BELEDİYE ETKİNLİK TAKVİMLERİ (23.12.2026, kullanıcı: "düzenli olarak belediyeler de kontrol edilsin")
// Her belediyenin ana sayfası açılır, "Etkinlikler" bağlantısı kendiliğinden bulunur, listedeki yaklaşan etkinlikler okunur, saat ve yer detay sayfasından tamamlanır.
// Belediye sitesini yenilese ya da takvim açsa bir sonraki taramada yakalanır; site site ayar gerekmez.
// Kurallar aynı: robots.txt ve bekleme süresi (getPage), yalnızca olgular (ad, tarih, saat, yer), tanıtım metni alınmaz.
// Yeri okunamayan etkinlik yazılmaz (yanlış adrese davet olmasın); tarihi belirsiz olan geçmiş sayılır.
import { linksIn, eventsFromLd, eventsFromJson, metaTags } from "./extract.mjs";
import { clean, stripTags, decodeEntities, absUrl, hostOf, todayIST } from "./util.mjs";

const AD = { afyonkarahisar: "afyon" };
// Ankara, İstanbul, İzmir, Antalya, Kayseri büyükşehirlerinin kendi kaynağı var (index.mjs, city.mjs)
const KENDI = new Set(["ankara", "istanbul", "izmir", "antalya", "kayseri"]);
// Kültür programı yoğun ilçe belediyeleri
const ILCE = {
  ankara: "altindag sincan pursaklar golbasi polatli", istanbul: "kadikoy besiktas sisli uskudar bakirkoy atasehir maltepe kartal beyoglu sariyer fatih umraniye pendik zeytinburnu",
  izmir: "karsiyaka bornova konak buca bayrakli cigli urla", bursa: "nilufer osmangazi mudanya inegol", eskisehir: "tepebasi odunpazari", antalya: "muratpasa konyaalti kepez alanya manavgat",
  adana: "seyhan cukurova yuregir", konya: "selcuklu meram karatay", mersin: "mezitli tarsus", kocaeli: "izmit gebze golcuk", samsun: "atakum ilkadim canik", mugla: "bodrum fethiye marmaris",
  aydin: "kusadasi didim efeler", gaziantep: "sahinbey sehitkamil", kayseri: "melikgazi kocasinan talas", tekirdag: "corlu suleymanpasa", balikesir: "karesi edremit bandirma", hatay: "antakya iskenderun",
  denizli: "pamukkale merkezefendi", trabzon: "ortahisar", sakarya: "adapazari serdivan", manisa: "yunusemre sehzadeler", erzurum: "yakutiye palandoken", malatya: "battalgazi yesilyurt", ordu: "altinordu unye",
};
export const belediyeler = (il) => [...(KENDI.has(il) ? [] : [AD[il] || il]), ...(ILCE[il] || "").split(" ").filter(Boolean)].map((x) => `https://www.${x}.bel.tr/`);

/* ---------- küçük belge ağacı (kart sınırını bulmak için) ---------- */
const BOS = new Set("area base br col embed hr img input link meta param source track wbr".split(" "));
function agac(html) {
  const kok = { tag: "#", ch: [], up: null, at: "" }; let n = kok;
  const re = /<!--[\s\S]*?-->|<(script|style|noscript|svg|template)\b[\s\S]*?<\/\1\s*>|<(\/?)([a-z][a-z0-9-]*)((?:"[^"]*"|'[^']*'|[^"'>])*)>|[^<]+|</gi;
  for (const m of String(html || "").matchAll(re)) {
    if (m[3]) {
      const tag = m[3].toLowerCase();
      if (m[2]) { let p = n; while (p && p.tag !== tag) p = p.up; if (p?.up) n = p.up; }
      else { const x = { tag, at: m[4] || "", ch: [], up: n }; n.ch.push(x); if (!BOS.has(tag) && !/\/\s*$/.test(x.at)) n = x; }
    } else if (!m[1] && !m[0].startsWith("<!--")) { const t = clean(decodeEntities(m[0])); if (t) n.ch.push({ t }); }
  }
  return kok;
}
const gez = (n, f) => { f(n); for (const c of n.ch || []) if (c.tag) gez(c, f); };
const satir = (n, L = []) => { for (const c of n.ch || []) c.t ? L.push(c.t) : satir(c, L); return L; };
const oz = (n, k) => decodeEntities((n.at.match(new RegExp(`\\b${k}\\s*=\\s*(?:"([^"]*)"|'([^']*)')`, "i")) || []).slice(1).find((x) => x != null) || "");

/* ---------- tarih ---------- */
const AY = { oca: 1, sub: 2, mar: 3, nis: 4, may: 5, haz: 6, tem: 7, agu: 8, eyl: 9, eki: 10, kas: 11, ara: 12 };
const sade = (s) => String(s || "").normalize("NFC").toLocaleLowerCase("tr").replace(/\u0307/g, "").replace(/[ığüşöçâ]/g, (c) => ({ ı: "i", ğ: "g", ü: "u", ş: "s", ö: "o", ç: "c", â: "a" })[c]);
const iki = (x) => String(x).padStart(2, "0"), gunNo = (d) => Date.parse(d + "T12:00:00Z") / 864e5;
const gecerli = (y, m, d) => { const x = new Date(Date.UTC(y, m - 1, d)); return m >= 1 && m <= 12 && x.getUTCMonth() === m - 1 ? `${y}-${iki(m)}-${iki(d)}` : ""; };
// Yıl yazmıyorsa bugüne en yakın yıl; dört aydan ileri düşen yılsız tarih geçmişin tarihidir ("26 Eki" aralıkta gelecek ekim sanılmasın)
function yilsiz(m, d, today) {
  const y = +today.slice(0, 4), L = [y - 1, y, y + 1].map((k) => gecerli(k, m, d)).filter(Boolean).sort((a, b) => Math.abs(gunNo(a) - gunNo(today)) - Math.abs(gunNo(b) - gunNo(today)));
  return L[0] && gunNo(L[0]) - gunNo(today) <= 120 ? L[0] : "";
}
const AYRE = "(ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik|oca|sub|mar|nis|may|haz|tem|agu|eyl|eki|kas|ara)(?![a-z])";
// Metindeki bütün tarihler: [{ d, son }] (son: "24-27 Aralık" gibi aralığın bitişi)
export function tarihler(metin, today = todayIST()) {
  const s = sade(metin).replace(/\s+/g, " "), L = [];
  for (const m of s.matchAll(/\b(20\d\d)-(\d\d)-(\d\d)\b/g)) L.push({ i: m.index, d: gecerli(+m[1], +m[2], +m[3]) });
  for (const m of s.matchAll(/\b(\d{1,2})[./](\d{1,2})[./](20\d\d|\d\d)\b/g)) L.push({ i: m.index, d: gecerli(m[3].length === 2 ? 2000 + +m[3] : +m[3], +m[2], +m[1]) });
  const re = new RegExp(`\\b(\\d{1,2})(?: ?${AYRE})?(?: ?(20\\d\\d))? ?[-–—] ?(\\d{1,2}) ?${AYRE}(?:,? ?(20\\d\\d))?|\\b(\\d{1,2}) ?${AYRE}(?:,? ?(20\\d\\d))?`, "g");
  for (const m of s.matchAll(re)) {
    const k = (d, a, y) => (y ? gecerli(+y, AY[a.slice(0, 3)], +d) : yilsiz(AY[a.slice(0, 3)], +d, today));
    if (m[4]) { const son = k(m[4], m[5], m[6]); let d = k(m[1], m[2] || m[5], m[3] || m[6]); if (d && son && d > son) d = k(m[1], m[2] || m[5], String(+son.slice(0, 4) - 1)); L.push({ i: m.index, d: d || son, son }); }
    else L.push({ i: m.index, d: k(m[7], m[8], m[9]) });
  }
  return L.filter((x) => x.d).sort((a, b) => a.i - b.i);
}
const saat = (s) => { const m = String(s || "").match(/(?:^|[^\d.:/-])([01]?\d|2[0-3])[:.]([0-5]\d)(?![\d.:/]|\s*(?:tl|₺))/i); return m && !(+m[1] === 0 && m[2] === "00") ? `${iki(m[1])}:${m[2]}` : ""; };

// Kalıplar Türkçe harf ve büyük/küçük farkı gözetmeden (MERKEZİ = merkezi) aranır
const KLP = (r) => ({ test: (x) => r.test(sade(x)) });

/* ---------- yer ---------- */
const YERRE = KLP(/(kultur (?:ve |[& ]*)?(?:sanat )?(?:merkezi|evi|sarayi|park)|sanat (?:merkezi|galerisi|evi)|sahnesi|salonu|tiyatrosu$|meydani|kutuphanesi|amfi ?tiyatro|kongre merkezi|fuar (?:alani|merkezi)|muzesi|konagi|parki|genclik merkezi|egitim merkezi|anit park|bahcesi)/);
const yerMi = (x) => x.length >= 5 && x.length <= 90 && YERRE.test(x) && !/[.!?]\s|[.!?]$/.test(x) && !/(belediye baskan|haber|acildi|devam ediyor|kurs|proje|tum |hizmet)/.test(sade(x));
function yer(L, baslik) {
  const b = sade(baslik);
  for (let i = 0; i < L.length; i++) {
    const m = L[i].match(/^(?:etk[iİ]nl[iİ]k )?(?:yer[iİ]?|mek[aâ]n|konum|adres|salon)\s*[:：]\s*(.*)$/i) || (/^(etkinlik )?(yeri?|mekan|konum|salon)$/.test(sade(L[i])) ? ["", ""] : null);
    if (m) { const v = clean(m[1] || L[i + 1] || ""); if (v.length >= 3 && v.length <= 90 && !tarihler(v).length) return v; }
  }
  for (const x of L) for (const p of x.split(/\s[|•]\s/)) { const v = clean(p); if (yerMi(v) && sade(v) !== b && !tarihler(v).length) return v; }
  return "";
}

/* ---------- sayfalar ---------- */
const GECMIS = KLP(/gecmis etkinlik|gerceklesti\b|sona erdi|tamamlandi\b|iptal edil/);
const GENEL = KLP(/^((detay|incele|devam)[a-z]*\b|tum(u|unu)?\b.{0,14}$|daha\b.{0,10}$|oku$|tikla[a-z]*$|bilet( al)?$|goruntule$|etkinlik(ler)?( detayi?)?$|yeni$|bugun$|konser$|tiyatro$|sergi$|sinema$|atolye$|ucretsiz)/);
// Ziyaretçi etkinliği olmayanlar
const DISI = KLP(/\b(ihale|meclis(i)? (toplant|gundem)|kpss|yks|lgs|kurs kayit|basvuru|mevlid|helva|kan bagis|toplu nikah|toplu sunnet|temel atma|sokak hayvan|su kesintisi|taziye)/);
const TAKVIM = KLP(/^(?!.*\b\d{1,2} (ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik))(?=.*(takvim|programi?|bulten))(?=.*(ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)).{0,60}$/);
const DETAY = /(etkinlik|event|konser|tiyatro|sergi|soylesi|festival)/i, DEGIL = /(kategori|categor|takvim|arsiv|gecmis|page=|sayfa=|\/sayfa\/|\/page\/|haber|duyuru|proje|ihale|video|galeri|\.(pdf|jpe?g|png|webp)$|facebook|twitter|x\.com|instagram|youtube|whatsapp|t\.me)/i;
const yol = (u) => { try { const x = new URL(u); return decodeURIComponent(x.pathname + x.search).toLowerCase(); } catch { return ""; } };

// Ana sayfadaki etkinlik listesi adresleri, en olası önce
export function listeBul(html, base) {
  const P = new Map(), kok = hostOf(base).split(".").slice(-3).join(".");
  gez(agac(html), (n) => {
    if (n.tag !== "a") return; const u = absUrl(oz(n, "href"), base); if (!u || !/^https?:/.test(u) || u.replace(/\/$/, "") === base.replace(/\/$/, "")) return;
    const y = yol(u), t = sade([...satir(n), oz(n, "title")].join(" ")), ev = hostOf(u).endsWith(kok);
    if (/(facebook|twitter|instagram|youtube|google|play\.|apple)/.test(hostOf(u)) || /(haber|duyuru|ihale|proje|\.pdf)/.test(y)) return;
    let p = 0; if (/\/(tum-)?etkinlik(ler|leri)?\/?$|etkinlik-takvimi\/?$/.test(y) || /^https?:\/\/(etkinlik|kultursanat|kultur)[a-z]*\./.test(u)) p += 6;
    if (/^(tum )?etkinlik(ler|leri| takvimi)?( .{0,3})?$/.test(t)) p += 5; else if (/etkinlik|kultur ?sanat/.test(t) && t.length < 40) p += 2;
    if (/etkinlik/.test(y)) p += 1; if (!ev) p -= 1; if (y.split("/").filter(Boolean).length > 3) p -= 3;
    if (p >= 4) P.set(u, Math.max(p, P.get(u) || 0));
  });
  return [...P].sort((a, b) => b[1] - a[1]).map((x) => x[0]).slice(0, 3);
}

// Liste sayfası → { kart: [{ title, d, t, venue, url, image }], takvim: afişle verilen aylık program sayısı, gecmis }
export function kartlar(html, base, today = todayIST()) {
  const kok = agac(html), L = [], ly = yol(base).replace(/\/$/, "");
  gez(kok, (n) => { if (n.tag !== "a") return; const u = absUrl(oz(n, "href"), base), y = yol(u); if (!u || !/^https?:/.test(u) || !DETAY.test(y) || DEGIL.test(u) || y.replace(/\/$/, "") === ly) return;
    if (!/[?&](id|no)=\w+/.test(y) && !/\/[^/]{4,}\/?$/.test(y.replace(/^.*?(etkinlik|event|konser|tiyatro|sergi|soylesi|festival)[a-z-]*/, ""))) return; n.u = u; L.push(n); });
  const cok = (n) => { const S = new Set(); gez(n, (x) => x.u && S.add(x.u)); return S.size; };
  const gor = new Set(), kart = []; let takvim = 0, gecmis = 0;
  for (const a of L) {
    if (gor.has(a.u)) continue;
    let k = a; while (k.up?.up && cok(k.up) === 1) k = k.up; // yalnızca bu etkinliği içeren en geniş kutu
    const S = satir(k), T = tarihler(S.join(" \n "), today); if (!T.length) continue; gor.add(a.u);
    let baslik = ""; gez(k, (x) => { if (!baslik && /^h[1-6]$/.test(x.tag)) { const t = clean(satir(x).join(" ")); if (t.length > 3 && !GENEL.test(t) && !(tarihler(t, today).length && t.length < 24)) baslik = t; } });
    if (!baslik) baslik = S.filter((x) => x.length > 3 && x.length < 160 && !GENEL.test(x) && !YERRE.test(x) && !(tarihler(x, today).length && x.length < 30)).sort((x, y) => y.length - x.length)[0] || clean(oz(a, "title"));
    if (!baslik) continue;
    if (TAKVIM.test(baslik)) { takvim++; continue; }
    const g = T.find((x) => x.d >= today) || T.find((x) => x.son >= today);
    if (!g || S.some((x) => x.length < 40 && GECMIS.test(x))) { gecmis++; continue; }
    if (DISI.test(baslik)) continue;
    let image = ""; gez(k, (x) => { if (!image && x.tag === "img") { const u = absUrl(oz(x, "data-src") || oz(x, "src"), base); if (u && /^https?:/.test(u) && !/logo|icon|placeholder/i.test(u)) image = u; } });
    kart.push({ title: baslik, d: g.d >= today ? g.d : today, t: saat(S.join(" | ")), venue: yer(S, baslik), url: a.u, image });
  }
  // Bağlantısız takvim: "Aralık ayı takvimi" gibi tek afişle verilen program
  if (!kart.length && !takvim) { const S = satir(kok); takvim = new Set(S.filter((x) => TAKVIM.test(x))).size; }
  return { kart, takvim, gecmis };
}

export function detay(html, e, today = todayIST()) {
  const S = [], k = agac(html); let bas = null;
  gez(k, (n) => { if (!bas && n.tag === "h1") bas = n; });
  // menü ve alt bilgi okunmaz
  const topla = (n) => { for (const c of n.ch || []) { if (c.t) S.push(c.t); else if (!/^(nav|header|footer|aside)$/.test(c.tag)) topla(c); } }; topla(k);
  const m = metaTags(html), ld = eventsFromLd(html, e.url).find((x) => x.d === e.d) || {};
  const i = Math.max(0, S.findIndex((x) => sade(x).includes(sade(e.title).slice(0, 24)))), G = S.slice(i, i + 60);
  const gun = tarihler(G.slice(0, 40).join(" \n "), today).filter((x) => x.d >= today);
  // Aynı sayfada farklı günler farklı yerlerdeyse yalnızca bu güne ait satırların yeri alınır
  let v = e.venue || ld.venue || ""; if (!v) { if (new Set(gun.map((x) => x.d)).size > 1) { const j = G.findIndex((x) => tarihler(x, today).some((y) => y.d === e.d)); v = j < 0 ? "" : yer(G.slice(j, j + 4), e.title); } else v = yer(G, e.title); }
  return { ...e, t: e.t || ld.t || saat(G.slice(0, 30).join(" | ")), venue: v, image: e.image || m["og:image"] || "" };
}

export async function belediyeCollect({ getPage, today = todayIST(), src, log = () => {} }) {
  const out = [], not = [], son = Date.now() + (src.collectMin || 9) * 6e4;
  for (const ev of src.belediyeler) {
    const ad = hostOf(ev); if (Date.now() > son) { not.push(`${ad}=süre`); continue; }
    let p = await getPage(ev, { render: true, scrolls: 1 }).catch(() => null);
    if (!p?.html || p.status >= 400) { not.push(`${ad}=${p?.robots ? "izin yok" : "açılmadı" + (p?.status ? " " + p.status : "")}`); continue; }
    const listeler = listeBul(p.html, p.url || ev), gor = new Map(); let takvim = 0, gecmis = 0, yersiz = 0;
    for (const u of listeler) {
      const q = await getPage(u, { render: true, scrolls: 3 }).catch(() => null); if (!q?.html || q.status >= 400) continue;
      const r = kartlar(q.html, q.url || u, today); takvim += r.takvim; gecmis += r.gecmis;
      const yapi = [...eventsFromLd(q.html, q.url || u), ...(q.jsons || []).flatMap((j) => eventsFromJson(j.data, j.url))].filter((e) => e.d >= today && !DISI.test(e.title) && !TAKVIM.test(e.title));
      for (const e of [...r.kart, ...yapi.map((e) => ({ title: e.title, d: e.d, t: e.t, venue: e.venue, url: e.url || u, image: e.image || "" }))]) { const k = sade(e.title).replace(/[^a-z0-9]+/g, "") + e.d; if (!gor.has(k)) gor.set(k, e); }
      if (gor.size) break;
    }
    let n = 0;
    for (const e0 of [...gor.values()].sort((a, b) => a.d.localeCompare(b.d)).slice(0, 45)) {
      let e = e0;
      if ((!e.t || !e.venue || !e.image) && e.url && !listeler.includes(e.url) && Date.now() < son) { const q = await getPage(e.url, { render: false }).catch(() => null); if (q?.html) e = detay(q.html, e, today); }
      if (!e.venue) { yersiz++; continue; }
      out.push({ title: e.title, d: e.d, t: e.t || "", venue: e.venue, address: "", city: src.cityName, url: e.url, image: e.image, org: `${ad}`, via: "site", pc: 0, status: "" }); n++;
    }
    not.push(`${ad}=${n ? n : takvim ? "afiş takvim" : !listeler.length ? "takvim yok" : gecmis ? "yaklaşan yok" : "okunamadı"}${yersiz ? ` (${yersiz} yersiz)` : ""}`);
    log(`  belediye ${not.at(-1)}`);
  }
  return { raws: out, note: "belediye: " + not.join("; ") };
}
export const belediyeKaynak = (il, ad) => { const L = belediyeler(il); return L.length ? [{ id: "belediye", name: "Belediyeler", kind: "kurum", home: L[0], belediyeler: L, cityName: ad, collect: belediyeCollect, collectMin: 6 + L.length * 2, budgetMin: 10 + L.length * 2, listings: [], link: null, city: il }] : []; };
