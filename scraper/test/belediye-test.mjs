// Belediye takvimleri: gerçek sitelerin düzenleri örnek alınarak (Kırşehir, Bursa, Samsun, Konya, Yalova, Edirne)
import assert from "node:assert/strict";
import { tarihler, listeBul, kartlar, detay, belediyeCollect, belediyeler, belediyeKaynak } from "../lib/belediye.mjs";
const T = "2026-12-23"; let hata = 0; const t = async (ad, f) => { try { await f(); console.log("  ✓", ad); } catch (e) { hata++; console.log("  ✗", ad, "\n    ", e.message); } };
const d = (s) => tarihler(s, T).map((x) => x.d + (x.son ? ">" + x.son : ""));
await t("tarih biçimleri", () => {
  assert.deepEqual(d("2026-12-28 17:30"), ["2026-12-28"]); assert.deepEqual(d("26 Aralık 2026, Cumartesi 13:00"), ["2026-12-26"]); assert.deepEqual(d("31.10.26"), ["2026-10-31"]);
  assert.deepEqual(d("24–27 Aralık 2026"), ["2026-12-24>2026-12-27"]); assert.deepEqual(d("30 Aralık - 2 Ocak"), ["2026-12-30>2027-01-02"]); assert.deepEqual(d("28 Aralık 2026 - 3 Ocak 2027"), ["2026-12-28>2027-01-03"]);
});
await t("yılsız tarih: ocak gelecek yıl, ekim geçmiş", () => { assert.deepEqual(d("9 Ocak"), ["2027-01-09"]); assert.deepEqual(d("26 Eki"), ["2026-10-26"]); assert.deepEqual(d("18 Ağustos"), ["2026-08-18"]); });
const menu = `<html><body><nav><a href="/baskan">Başkan</a><a href="/gundem/haberler">Haberler</a><a href="/etkinlikler">Etkinlikler</a></nav>`;
await t("ana sayfadan liste bulunur; haber ve proje sayılmaz", () => {
  assert.deepEqual(listeBul(menu + `<a href="/haber/etkinlikler-basladi">Etkinlikler başladı</a>`, "https://www.x.bel.tr/"), ["https://www.x.bel.tr/etkinlikler"]);
  assert.equal(listeBul(`<a href="https://etkinlik.yalova.bel.tr/">ETKİNLİKLER</a><a href="/sayfa/kultur-sanat">Kültür ve Sanat</a>`, "https://www.yalova.bel.tr/")[0], "https://etkinlik.yalova.bel.tr/");
  assert.equal(listeBul(`<a href="/tr/etkinlikler">Tümü</a>`, "https://www.antalya.bel.tr/")[0], "https://www.antalya.bel.tr/tr/etkinlikler");
  assert.equal(listeBul(`<a href="?sayfa=duyurular">Duyurular</a>`, "https://www.kirikkale.bel.tr/").length, 0);
});
const K = (g, s, ad, sl) => `<div class="col"><div class="item"><div><span><i></i> ${g}</span><span><i></i> ${s}</span></div><div>${ad}</div><div><div>${ad}</div><a href="https://www.kirsehir.bel.tr/etkinlikler/${sl}">Detayları İncele <i></i></a></div></div></div>`;
const kirsehir = menu + `<div class="row">` + K("2026-12-28", "17:30", "KIRŞEHİR BELEDİYESİ YILBAŞI PAZARI AÇILIYOR", "yilbasi-pazari") + K("2026-12-26", "19:00", "4. TİYATRO FESTİVALİ &quot;HİSSE-İ ŞAİYA&quot;", "hisse-i-saiya") + K("2026-12-19", "19:00", "4. TİYATRO FESTİVALİ", "festival") + K("2026-12-29", "12:00", "MEVLİD VE HELVA DAĞITIMI", "mevlid") + `</div>`;
await t("Kırşehir: tarih ve saat doğru karta bağlanır, geçmiş ve etkinlik olmayan alınmaz", () => { const r = kartlar(kirsehir, "https://www.kirsehir.bel.tr/etkinlikler", T); assert.deepEqual(r.kart.map((x) => [x.d, x.t, x.title]), [["2026-12-28", "17:30", "KIRŞEHİR BELEDİYESİ YILBAŞI PAZARI AÇILIYOR"], ["2026-12-26", "19:00", '4. TİYATRO FESTİVALİ "HİSSE-İ ŞAİYA"']]); assert.equal(r.gecmis, 1); });
await t("Bursa: kartın tamamı bağlantı, tarih aralığı, yer kartta", () => { const r = kartlar(`<ul><li><a href="/etkinlik/kim-var"><img src="/a.jpg"><h3>&quot;Kim Var&quot; Video Mapping</h3><p>21–27 Aralık 2026</p><p>Tayyare Kültür Merkezi</p></a></li><li><a href="/etkinlik/masal"><h3>Masal Saati</h3><p>2 Ocak</p><p>Lala Şahin Paşa Çocuk Kütüphanesi</p></a></li></ul>`, "https://www.bursa.bel.tr/etkinlik", T);
  assert.deepEqual(r.kart.map((x) => [x.d, x.venue]), [[T, "Tayyare Kültür Merkezi"], ["2027-01-02", "Lala Şahin Paşa Çocuk Kütüphanesi"]]); assert.equal(r.kart[0].image, "https://www.bursa.bel.tr/a.jpg"); });
await t("Yalova: 'geçmiş etkinlik' işaretli olan alınmaz", () => { const r = kartlar(`<div><div><a href="/etkinlik/yoga"><h4>Yoga Etkinliği</h4></a><span>24 Ara</span><b>GEÇMİŞ ETKİNLİK</b></div></div>`, "https://etkinlik.yalova.bel.tr/", T); assert.equal(r.kart.length, 0); assert.equal(r.gecmis, 1); });
await t("Edirne: afişle verilen aylık program fark edilir", () => assert.ok(kartlar(`<div><div>1</div><div>AKM ARALIK AYI TAKVİMİ</div><div>2</div><div>AKM ARALIK AYI TAKVİMİ</div></div>`, "https://www.edirne.bel.tr/gundem/etkinlikler", T).takvim === 1));
await t("büyük harfli Türkçe: MERKEZİ, SAHNESİ, İHALE", () => { const r = kartlar(`<div><div><a href="/etkinlik/a1b2"><h4>TİYATRO GECESİ</h4></a><p>24.12.2026 20:30</p><p>ŞEHİT ÖMER HALİSDEMİR KÜLTÜR MERKEZİ</p></div><div><a href="/etkinlik/c3d4"><h4>İHALE GÜNÜ</h4></a><p>25.12.2026</p></div></div>`, "https://x.bel.tr/etkinlikler", T); assert.deepEqual(r.kart.map((x) => [x.t, x.venue]), [["20:30", "ŞEHİT ÖMER HALİSDEMİR KÜLTÜR MERKEZİ"]]); });
await t("anma programı takvim, 'Tümay' düğme sanılmaz", () => { const r = kartlar(`<div><div><a href="/etkinlik/a1b2"><h4>27 ARALIK ATATÜRK'ÜN GELİŞİ PROGRAMI</h4></a><p>27.12.2026</p></div><div><a href="/etkinlik/c3d4"><h4>Tümay Özokur Konseri</h4></a><p>29.12.2026</p></div></div>`, "https://x.bel.tr/etkinlikler", T); assert.deepEqual(r.kart.map((x) => x.title), ["27 ARALIK ATATÜRK'ÜN GELİŞİ PROGRAMI", "Tümay Özokur Konseri"]); });
await t("detaydan saat ve yer; çok yerli etkinlikte o günün yeri", () => {
  assert.deepEqual((({ t, venue }) => [t, venue])(detay(`<nav>Kültür Merkezi</nav><h1>Kafesten Bir Kuş Uçtu</h1><p>25 Aralık 2026</p><p>Saat: 20.00</p><p>Yer</p><p>Selçuklu Kongre Merkezi</p>`, { title: "Kafesten Bir Kuş Uçtu", d: "2026-12-25", url: "https://k.com/e/1" }, T)), ["20:00", "Selçuklu Kongre Merkezi"]);
  assert.equal(detay(`<h1>Bir de Böyle Düşün</h1><div>24 Aralık 2026</div><div>Sezai Karakoç Canik Kültür Merkezi</div><div>26 Aralık 2026</div><div>Alaçam Halk Eğitim Merkezi Konferans Salonu</div>`, { title: "Bir de Böyle Düşün", d: "2026-12-26", url: "https://s/e" }, T).venue, "Alaçam Halk Eğitim Merkezi Konferans Salonu");
});
await t("uçtan uca: ana sayfa → liste → detay; yersiz etkinlik yazılmaz; açılmayan site ötekileri durdurmaz", async () => {
  const S = { "https://www.kirsehir.bel.tr/": menu, "https://www.kirsehir.bel.tr/etkinlikler": kirsehir, "https://www.kirsehir.bel.tr/etkinlikler/hisse-i-saiya": `<h1>HİSSE-İ</h1><p>4. TİYATRO FESTİVALİ "HİSSE-İ ŞAİYA"</p><p>2026-12-26</p><p>Neşet Ertaş Kültür Sanat Merkezi</p>`, "https://www.kirsehir.bel.tr/etkinlikler/yilbasi-pazari": "<h1>x</h1>" };
  const r = await belediyeCollect({ today: T, src: { cityName: "Kırşehir", belediyeler: ["https://www.yok.bel.tr/", "https://www.kirsehir.bel.tr/"] }, getPage: async (u) => { if (u.includes("yok")) throw Error("x"); return { status: S[u] ? 200 : 404, html: S[u] || "", url: u, jsons: [] }; } });
  assert.deepEqual(r.raws.map((x) => [x.title, x.d, x.t, x.venue, x.city]), [['4. TİYATRO FESTİVALİ "HİSSE-İ ŞAİYA"', "2026-12-26", "19:00", "Neşet Ertaş Kültür Sanat Merkezi", "Kırşehir"]]);
  assert.match(r.note, /yok\.bel\.tr=açılmadı; kirsehir\.bel\.tr=1 \(1 yersiz\)/);
});
await t("81 ilin hepsinde belediye kaynağı var (büyükşehirler ilçeleriyle)", async () => { const { CITIES } = await import("../lib/cities.mjs"); const B = CITIES.map((c) => [c.id, belediyeler(c.id).length]); assert.equal(B.length, 81); assert.deepEqual(B.filter((x) => !x[1]), []); console.log("     toplam belediye:", B.reduce((a, x) => a + x[1], 0)); });
process.exit(hata ? 1 : 0);
