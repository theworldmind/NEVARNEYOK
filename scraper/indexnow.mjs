// IndexNow (Bing, Yandex, Seznam, Naver…): yeni ve değişen adresleri arama motorlarına bildirir.
// Hesap ya da kayıt gerekmez; anahtar sitenin kökündeki kendi dosyamızdır (fc95d416d219afae07a2fde01f543db9.txt), gizli değildir.
// Kullanım: node scraper/indexnow.mjs _site   (pages.yml, yayından sonra; hata yayını bozmaz)
import { readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
const DIR = process.argv[2] || ".", HOST = "nevarneyok.net.tr", KEY = "fc95d416d219afae07a2fde01f543db9";
const urls = new Set([`https://${HOST}/`]);
for (const f of (await readdir(DIR)).filter((f) => /^sitemap.*\.xml$/.test(f))) {
  const x = await readFile(join(DIR, f), "utf8").catch(() => "");
  for (const m of x.matchAll(/<loc>([^<]+)<\/loc>/g)) urls.add(m[1].replace(/&amp;/g, "&"));
}
const all = [...urls].filter((u) => u.startsWith(`https://${HOST}/`));
for (let i = 0; i < all.length; i += 10000) {
  const r = await fetch("https://api.indexnow.org/indexnow", { method: "POST", headers: { "content-type": "application/json; charset=utf-8" },
    body: JSON.stringify({ host: HOST, key: KEY, keyLocation: `https://${HOST}/${KEY}.txt`, urlList: all.slice(i, i + 10000) }) }).catch((e) => ({ status: "hata " + e.message }));
  console.log(`IndexNow: ${Math.min(all.length - i, 10000)} adres → ${r.status}`);
}
