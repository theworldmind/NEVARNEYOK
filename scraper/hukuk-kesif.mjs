// Hukuk fakülteleri keşfi (09.12.2026, kullanıcı: "kaç üniversiteyi yapabiliriz; temel isteğim tüm hukuk fakülteleri").
// Her üniversite için hukuk fakültesinin sitesini bulur, etkinlik/duyuru sayfasını arar, tarihleri sayar.
// Yalnızca günlüğe ve out/hukuk-kesif.json'a yazar; depoya bir şey kaydetmez. robots.txt'e uyulur (fetchText), bot koruması aşılmaz.
import { fetchText, getPage, closeBrowser } from "./lib/net.mjs";
import { mkdir, writeFile } from "node:fs/promises";

// [üniversite, il, alan adı, (isteğe bağlı) fakülte sitesi]
const U = [
  ["Ankara Üniversitesi", "Ankara", "ankara.edu.tr"], ["Hacettepe Üniversitesi", "Ankara", "hacettepe.edu.tr"],
  ["Ankara Hacı Bayram Veli Üniversitesi", "Ankara", "hbv.edu.tr"], ["Gazi Üniversitesi", "Ankara", "gazi.edu.tr"],
  ["Ankara Yıldırım Beyazıt Üniversitesi", "Ankara", "aybu.edu.tr"], ["Ankara Sosyal Bilimler Üniversitesi", "Ankara", "asbu.edu.tr"],
  ["İhsan Doğramacı Bilkent Üniversitesi", "Ankara", "bilkent.edu.tr", "https://law.bilkent.edu.tr/"],
  ["TOBB Ekonomi ve Teknoloji Üniversitesi", "Ankara", "etu.edu.tr"], ["Çankaya Üniversitesi", "Ankara", "cankaya.edu.tr"],
  ["Atılım Üniversitesi", "Ankara", "atilim.edu.tr"], ["Başkent Üniversitesi", "Ankara", "baskent.edu.tr"],
  ["Ufuk Üniversitesi", "Ankara", "ufuk.edu.tr"], ["OSTİM Teknik Üniversitesi", "Ankara", "ostimteknik.edu.tr"],
  ["Ankara Medipol Üniversitesi", "Ankara", "ankaramedipol.edu.tr"], ["Yüksek İhtisas Üniversitesi", "Ankara", "yiu.edu.tr"],
  ["Kırıkkale Üniversitesi", "Kırıkkale", "kku.edu.tr"],
  ["İstanbul Üniversitesi", "İstanbul", "istanbul.edu.tr"], ["Marmara Üniversitesi", "İstanbul", "marmara.edu.tr"],
  ["Galatasaray Üniversitesi", "İstanbul", "gsu.edu.tr"], ["Boğaziçi Üniversitesi", "İstanbul", "bogazici.edu.tr"],
  ["Koç Üniversitesi", "İstanbul", "ku.edu.tr", "https://law.ku.edu.tr/"], ["İstanbul Bilgi Üniversitesi", "İstanbul", "bilgi.edu.tr"],
  ["Bahçeşehir Üniversitesi", "İstanbul", "bau.edu.tr"], ["Yeditepe Üniversitesi", "İstanbul", "yeditepe.edu.tr"],
  ["Özyeğin Üniversitesi", "İstanbul", "ozyegin.edu.tr"], ["İstanbul Kültür Üniversitesi", "İstanbul", "iku.edu.tr"],
  ["İstanbul Medeniyet Üniversitesi", "İstanbul", "medeniyet.edu.tr"], ["Türk-Alman Üniversitesi", "İstanbul", "tau.edu.tr"],
  ["Altınbaş Üniversitesi", "İstanbul", "altinbas.edu.tr"], ["İstanbul Aydın Üniversitesi", "İstanbul", "aydin.edu.tr"],
  ["İstanbul Arel Üniversitesi", "İstanbul", "arel.edu.tr"], ["Beykent Üniversitesi", "İstanbul", "beykent.edu.tr"],
  ["İstanbul Gelişim Üniversitesi", "İstanbul", "gelisim.edu.tr"], ["İstanbul Okan Üniversitesi", "İstanbul", "okan.edu.tr"],
  ["İstanbul Medipol Üniversitesi", "İstanbul", "medipol.edu.tr"], ["İstanbul Sabahattin Zaim Üniversitesi", "İstanbul", "izu.edu.tr"],
  ["Fatih Sultan Mehmet Vakıf Üniversitesi", "İstanbul", "fsm.edu.tr"], ["İbn Haldun Üniversitesi", "İstanbul", "ihu.edu.tr"],
  ["İstanbul 29 Mayıs Üniversitesi", "İstanbul", "29mayis.edu.tr"], ["İstanbul Ticaret Üniversitesi", "İstanbul", "ticaret.edu.tr"],
  ["Maltepe Üniversitesi", "İstanbul", "maltepe.edu.tr"], ["İstanbul Yeni Yüzyıl Üniversitesi", "İstanbul", "yeniyuzyil.edu.tr"],
  ["İstinye Üniversitesi", "İstanbul", "istinye.edu.tr"], ["Doğuş Üniversitesi", "İstanbul", "dogus.edu.tr"],
  ["Nişantaşı Üniversitesi", "İstanbul", "nisantasi.edu.tr"], ["İstanbul Topkapı Üniversitesi", "İstanbul", "topkapi.edu.tr"],
  ["İstanbul Atlas Üniversitesi", "İstanbul", "atlas.edu.tr"], ["İstanbul Esenyurt Üniversitesi", "İstanbul", "esenyurt.edu.tr"],
  ["Bezmiâlem Vakıf Üniversitesi", "İstanbul", "bezmialem.edu.tr"], ["Haliç Üniversitesi", "İstanbul", "halic.edu.tr"],
  ["Işık Üniversitesi", "İstanbul", "isikun.edu.tr"], ["İstanbul Rumeli Üniversitesi", "İstanbul", "rumeli.edu.tr"],
  ["İstanbul Kent Üniversitesi", "İstanbul", "kent.edu.tr"], ["Biruni Üniversitesi", "İstanbul", "biruni.edu.tr"],
  ["Dokuz Eylül Üniversitesi", "İzmir", "deu.edu.tr"], ["Ege Üniversitesi", "İzmir", "ege.edu.tr"],
  ["İzmir Ekonomi Üniversitesi", "İzmir", "ieu.edu.tr"], ["Yaşar Üniversitesi", "İzmir", "yasar.edu.tr"],
  ["İzmir Kâtip Çelebi Üniversitesi", "İzmir", "ikcu.edu.tr"], ["İzmir Bakırçay Üniversitesi", "İzmir", "bakircay.edu.tr"],
  ["İzmir Tınaztepe Üniversitesi", "İzmir", "tinaztepe.edu.tr"], ["İzmir Demokrasi Üniversitesi", "İzmir", "idu.edu.tr"],
  ["Akdeniz Üniversitesi", "Antalya", "akdeniz.edu.tr"], ["Antalya Bilim Üniversitesi", "Antalya", "antalya.edu.tr"],
  ["Alanya Alaaddin Keykubat Üniversitesi", "Antalya", "alanya.edu.tr"], ["Anadolu Üniversitesi", "Eskişehir", "anadolu.edu.tr"],
  ["Bursa Uludağ Üniversitesi", "Bursa", "uludag.edu.tr"], ["Mudanya Üniversitesi", "Bursa", "mudanya.edu.tr"],
  ["Erciyes Üniversitesi", "Kayseri", "erciyes.edu.tr"], ["Kayseri Üniversitesi", "Kayseri", "kayseri.edu.tr"],
  ["Nuh Naci Yazgan Üniversitesi", "Kayseri", "nny.edu.tr"], ["Selçuk Üniversitesi", "Konya", "selcuk.edu.tr"],
  ["Necmettin Erbakan Üniversitesi", "Konya", "erbakan.edu.tr"], ["KTO Karatay Üniversitesi", "Konya", "karatay.edu.tr"],
  ["Konya Gıda ve Tarım Üniversitesi", "Konya", "gidatarim.edu.tr"], ["Atatürk Üniversitesi", "Erzurum", "atauni.edu.tr"],
  ["Erzurum Teknik Üniversitesi", "Erzurum", "erzurum.edu.tr"], ["Dicle Üniversitesi", "Diyarbakır", "dicle.edu.tr"],
  ["İnönü Üniversitesi", "Malatya", "inonu.edu.tr"], ["Malatya Turgut Özal Üniversitesi", "Malatya", "ozal.edu.tr"],
  ["Karadeniz Teknik Üniversitesi", "Trabzon", "ktu.edu.tr"], ["Trabzon Üniversitesi", "Trabzon", "trabzon.edu.tr"],
  ["Ondokuz Mayıs Üniversitesi", "Samsun", "omu.edu.tr"], ["Samsun Üniversitesi", "Samsun", "samsun.edu.tr"],
  ["Çukurova Üniversitesi", "Adana", "cu.edu.tr"], ["Adana Alparslan Türkeş BTÜ", "Adana", "atu.edu.tr"],
  ["Gaziantep Üniversitesi", "Gaziantep", "gantep.edu.tr"], ["Hasan Kalyoncu Üniversitesi", "Gaziantep", "hku.edu.tr"],
  ["SANKO Üniversitesi", "Gaziantep", "sanko.edu.tr"], ["Sakarya Üniversitesi", "Sakarya", "sakarya.edu.tr"],
  ["Kocaeli Üniversitesi", "Kocaeli", "kocaeli.edu.tr"], ["Trakya Üniversitesi", "Edirne", "trakya.edu.tr"],
  ["Kırklareli Üniversitesi", "Kırklareli", "klu.edu.tr"], ["Tekirdağ Namık Kemal Üniversitesi", "Tekirdağ", "nku.edu.tr"],
  ["Çanakkale Onsekiz Mart Üniversitesi", "Çanakkale", "comu.edu.tr"], ["Balıkesir Üniversitesi", "Balıkesir", "balikesir.edu.tr"],
  ["Muğla Sıtkı Koçman Üniversitesi", "Muğla", "mu.edu.tr"], ["Pamukkale Üniversitesi", "Denizli", "pau.edu.tr"],
  ["Süleyman Demirel Üniversitesi", "Isparta", "sdu.edu.tr"], ["Afyon Kocatepe Üniversitesi", "Afyonkarahisar", "aku.edu.tr"],
  ["Kütahya Dumlupınar Üniversitesi", "Kütahya", "dpu.edu.tr"], ["Uşak Üniversitesi", "Uşak", "usak.edu.tr"],
  ["Manisa Celal Bayar Üniversitesi", "Manisa", "mcbu.edu.tr"], ["Aydın Adnan Menderes Üniversitesi", "Aydın", "adu.edu.tr"],
  ["Mersin Üniversitesi", "Mersin", "mersin.edu.tr"], ["Toros Üniversitesi", "Mersin", "toros.edu.tr"], ["Çağ Üniversitesi", "Mersin", "cag.edu.tr"],
  ["Hatay Mustafa Kemal Üniversitesi", "Hatay", "mku.edu.tr"], ["Kahramanmaraş Sütçü İmam Üniversitesi", "Kahramanmaraş", "ksu.edu.tr"],
  ["Adıyaman Üniversitesi", "Adıyaman", "adiyaman.edu.tr"], ["Harran Üniversitesi", "Şanlıurfa", "harran.edu.tr"],
  ["Van Yüzüncü Yıl Üniversitesi", "Van", "yyu.edu.tr"], ["Bitlis Eren Üniversitesi", "Bitlis", "beu.edu.tr"],
  ["Erzincan Binali Yıldırım Üniversitesi", "Erzincan", "ebyu.edu.tr"], ["Kafkas Üniversitesi", "Kars", "kafkas.edu.tr"],
  ["Sivas Cumhuriyet Üniversitesi", "Sivas", "cumhuriyet.edu.tr"], ["Tokat Gaziosmanpaşa Üniversitesi", "Tokat", "gop.edu.tr"],
  ["Amasya Üniversitesi", "Amasya", "amasya.edu.tr"], ["Ordu Üniversitesi", "Ordu", "odu.edu.tr"], ["Giresun Üniversitesi", "Giresun", "giresun.edu.tr"],
  ["Recep Tayyip Erdoğan Üniversitesi", "Rize", "erdogan.edu.tr"], ["Kastamonu Üniversitesi", "Kastamonu", "kastamonu.edu.tr"],
  ["Karabük Üniversitesi", "Karabük", "karabuk.edu.tr"], ["Bolu Abant İzzet Baysal Üniversitesi", "Bolu", "ibu.edu.tr"],
  ["Düzce Üniversitesi", "Düzce", "duzce.edu.tr"], ["Zonguldak Bülent Ecevit Üniversitesi", "Zonguldak", "beun.edu.tr"],
  ["Yozgat Bozok Üniversitesi", "Yozgat", "bozok.edu.tr"], ["Kırşehir Ahi Evran Üniversitesi", "Kırşehir", "ahievran.edu.tr"],
  ["Nevşehir Hacı Bektaş Veli Üniversitesi", "Nevşehir", "nevsehir.edu.tr"], ["Niğde Ömer Halisdemir Üniversitesi", "Niğde", "ohu.edu.tr"],
  ["Aksaray Üniversitesi", "Aksaray", "aksaray.edu.tr"], ["Karamanoğlu Mehmetbey Üniversitesi", "Karaman", "kmu.edu.tr"],
  ["Bilecik Şeyh Edebali Üniversitesi", "Bilecik", "bilecik.edu.tr"], ["Burdur Mehmet Akif Ersoy Üniversitesi", "Burdur", "mehmetakif.edu.tr"],
  ["Fırat Üniversitesi", "Elazığ", "firat.edu.tr"], ["Mardin Artuklu Üniversitesi", "Mardin", "artuklu.edu.tr"],
  ["Batman Üniversitesi", "Batman", "batman.edu.tr"], ["Siirt Üniversitesi", "Siirt", "siirt.edu.tr"], ["Şırnak Üniversitesi", "Şırnak", "sirnak.edu.tr"],
  ["Hitit Üniversitesi", "Çorum", "hitit.edu.tr"], ["Çankırı Karatekin Üniversitesi", "Çankırı", "karatekin.edu.tr"],
  ["Ağrı İbrahim Çeçen Üniversitesi", "Ağrı", "agri.edu.tr"], ["Bingöl Üniversitesi", "Bingöl", "bingol.edu.tr"],
  ["Muş Alparslan Üniversitesi", "Muş", "alparslan.edu.tr"], ["Iğdır Üniversitesi", "Iğdır", "igdir.edu.tr"],
  ["Osmaniye Korkut Ata Üniversitesi", "Osmaniye", "osmaniye.edu.tr"], ["Kilis 7 Aralık Üniversitesi", "Kilis", "kilis.edu.tr"],
  ["Sinop Üniversitesi", "Sinop", "sinop.edu.tr"], ["Bartın Üniversitesi", "Bartın", "bartin.edu.tr"], ["Yalova Üniversitesi", "Yalova", "yalova.edu.tr"],
  ["Gümüşhane Üniversitesi", "Gümüşhane", "gumushane.edu.tr"], ["Bayburt Üniversitesi", "Bayburt", "bayburt.edu.tr"],
  ["Artvin Çoruh Üniversitesi", "Artvin", "artvin.edu.tr"], ["Ardahan Üniversitesi", "Ardahan", "ardahan.edu.tr"],
  ["Hakkari Üniversitesi", "Hakkari", "hakkari.edu.tr"], ["Munzur Üniversitesi", "Tunceli", "munzur.edu.tr"],
];

const MON = "ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik";
const MI = { ocak: 1, şubat: 2, subat: 2, mart: 3, nisan: 4, mayıs: 5, mayis: 5, haziran: 6, temmuz: 7, ağustos: 8, agustos: 8, eylül: 9, eylul: 9, ekim: 10, kasım: 11, kasim: 11, aralık: 12, aralik: 12 };
const txt = (h) => h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " ").replace(/<[^>]+>/g, " ").replace(/&nbsp;|&#160;/g, " ").replace(/&amp;/g, "&").replace(/\s+/g, " ");
const today = new Date(); today.setHours(0, 0, 0, 0);
function dates(t) {
  const out = [];
  for (const m of t.matchAll(/\b(\d{1,2})[./](\d{1,2})[./](20\d\d)\b/g)) out.push(new Date(+m[3], +m[2] - 1, +m[1]));
  for (const m of t.toLocaleLowerCase("tr").matchAll(new RegExp(`\\b(\\d{1,2})\\s+(${MON})\\s+(20\\d\\d)`, "g"))) out.push(new Date(+m[3], MI[m[2]] - 1, +m[1]));
  return out.filter((d) => !isNaN(d));
}
const abs = (h, base) => { try { return new URL(h.replace(/&amp;/g, "&"), base).href; } catch { return null; } };
const RENDER = !!process.env.RENDER, TAKVIM = /akademik.?takvim|academic.?calendar|akademiktakvim/i;
const EV = /etkinlik|event|takvim|calendar|seminer|konferans|söyleşi|soylesi|sempozyum/i, NEWS = /duyuru|haber|announcement|news/i;

async function one([ad, il, dom, site]) {
  const cands = site ? [site] : [`https://hukuk.${dom}/`, `https://www.hukuk.${dom}/`, `https://law.${dom}/`, `https://www.${dom}/hukuk`, `https://${dom}/hukuk`, `https://www.${dom}/tr/hukuk`, `https://www.${dom}/hukuk-fakultesi`, `https://hukukfakultesi.${dom}/`];
  let home = null, robots = false;
  const okH = (r) => r && r.status === 200 && /hukuk fak|faculty of law|law school|hukuk/i.test(txt(r.text || r.html || "").slice(0, 20000));
  for (const u of cands) {
    const r = await fetchText(u, { timeout: 15000, retries: 0 });
    if (r.robots) robots = true;
    if (okH(r) && r.text.length > 2000) { home = r; break; }
    if (r.status === 200 && r.text.length < 6000 && RENDER) { const g = await getPage(u, { render: true, scrolls: 1, waitMs: 2000, timeout: 30000 }).catch(() => null); if (g && okH(g)) { home = { status: 200, text: g.html || g.text, url: g.url || u }; break; } }
  }
  // fakülte sitesi bulunamazsa üniversitenin ana sayfasından "hukuk" bağlantısı
  if (!home) { const r = await fetchText(`https://www.${dom}/`, { timeout: 15000, retries: 0 }); if (r.robots) robots = true;
    const l = r.status === 200 ? [...r.text.matchAll(/<a\b[^>]*href="([^"#]+)"[^>]*>([\s\S]{0,160}?)<\/a>/gi)].map((m) => [abs(m[1], r.url), txt(m[2])]).find(([u, t]) => u && /hukuk/i.test(t + " " + u)) : null;
    if (l) { const r2 = await fetchText(l[0], { timeout: 15000, retries: 0 }); if (okH(r2)) home = r2; } }
  if (!home) return { ad, il, dom, durum: robots ? "robots-kapali" : "fakulte-sitesi-yok" };
  const hrefs = [...home.text.matchAll(/<a\b[^>]*href="([^"#]+)"[^>]*>([\s\S]{0,200}?)<\/a>/gi)].map((m) => [abs(m[1], home.url), txt(m[2]).trim()]).filter((x) => x[0] && x[0].startsWith("http"));
  const evL = [...new Set(hrefs.filter(([u, t]) => (EV.test(u) || EV.test(t)) && !TAKVIM.test(u + " " + t)).map((x) => x[0]))].slice(0, 3);
  const nwL = [...new Set(hrefs.filter(([u, t]) => (NEWS.test(u) || NEWS.test(t)) && !TAKVIM.test(u + " " + t)).map((x) => x[0]))].slice(0, 2);
  // üniversitenin genel etkinlik sayfası (hukuk etkinlikleri orada da duyurulur)
  const genL = [`https://www.${dom}/etkinlikler`, `https://www.${dom}/tr/etkinlikler`, `https://www.${dom}/etkinlik`];
  const res = { ad, il, dom, site: home.url, durum: "etkinlik-sayfasi-yok", sayfa: null, gelecek: 0, son60: 0, ornek: [] };
  for (const u of [...evL, ...nwL, home.url, ...genL]) {
    const r = u === home.url ? home : await fetchText(u, { timeout: 15000, retries: 0 });
    if (r.status !== 200) continue;
    const t = txt(r.text), D = dates(t); if (genL.includes(u) && !/hukuk/i.test(t)) continue;
    const fut = D.filter((d) => d >= today && d - today < 200 * 864e5).length, rec = D.filter((d) => d < today && today - d < 60 * 864e5).length;
    if (fut + rec > res.gelecek + res.son60) {
      Object.assign(res, { sayfa: r.url, gelecek: fut, son60: rec, tur: genL.includes(u) ? "universite-geneli" : EV.test(u) ? "etkinlik" : u === home.url ? "ana-sayfa" : "duyuru",
        jsonld: /"@type"\s*:\s*"(Event|EducationEvent)"/.test(r.text), ics: /\.ics\b|webcal:/i.test(r.text), rss: /application\/rss\+xml/i.test(r.text),
        ornek: [...t.matchAll(/(?:seminer|konferans|söyleşi|panel|sempozyum|çalıştay|calistay|yuvarlak masa|etkinli[ğk])[^.]{0,90}/gi)].map((m) => m[0].trim()).slice(0, 3) });
    }
  }
  if (res.gelecek > 0) res.durum = "taranabilir";
  else if (res.son60 > 0) res.durum = "taranabilir-su-an-bos";
  return res;
}

const out = [], Q = [...U]; let n = 0;
await Promise.all(Array.from({ length: 8 }, async () => { while (Q.length) { const u = Q.shift(); const r = await one(u).catch((e) => ({ ad: u[0], il: u[1], dom: u[2], durum: "hata", hata: e.message })); out.push(r); n++;
  console.log(`[${n}/${U.length}] ${r.durum.padEnd(22)} ${r.ad} · ${r.il}${r.sayfa ? " → " + r.sayfa + ` (gelecek ${r.gelecek}, son 60 gün ${r.son60}${r.jsonld ? ", JSON-LD" : ""}${r.ics ? ", ics" : ""}${r.rss ? ", rss" : ""})` : r.site ? " → " + r.site : ""}`);
  for (const o of r.ornek || []) console.log("      ·", o.slice(0, 110)); } }));
const say = {}; for (const r of out) say[r.durum] = (say[r.durum] || 0) + 1;
console.log("\nÖZET:", JSON.stringify(say), "toplam", out.length);
for (const k of Object.keys(say)) console.log(`\n## ${k} (${say[k]})\n` + out.filter((r) => r.durum === k).map((r) => `${r.ad} · ${r.il}`).join("\n"));
await closeBrowser(); await mkdir("out", { recursive: true }); await writeFile("out/hukuk-kesif.json", JSON.stringify(out, null, 1));
process.exit(0);
