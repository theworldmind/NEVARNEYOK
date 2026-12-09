// Kullanıcı kararı (19.11.2026; 18:12 düzeltme: asıl yer Beşevler'deki eski İİBF yerleşkesi, OSM way 474010676): Beşevler'deki Hacı Bayram Veli yerleşkesi haritada "GAZİ HUKUK" diye geçer.
import { readFileSync as R, writeFileSync as W, existsSync as X } from "node:fs";
const F = "yv/399_328.json", P = [[32.826686, 39.934274], [32.827068, 39.934009], [32.827501, 39.933811], [32.827881, 39.933652], [32.828082, 39.933586], [32.829459, 39.934749], [32.829682, 39.934937], [32.829506, 39.935067], [32.829026, 39.935422], [32.828436, 39.935889], [32.82758, 39.935075], [32.826683, 39.934274]];
const inP = (x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const NAME = "GAZİ HUKUK";
const bad = (a) => { const l = String(a[0] || "").toLocaleLowerCase("tr"); return (/hac[ıi] ?bayram ?vel[iı]/.test(l) && /(iktisad|iibf|idari bilim|a blok|hukuk|beşevler|besevler)/.test(l)) || (inP(a[2], a[1]) && /(bayram|iktisad|iibf|a blok|edebiyat|hukuk|fakülte|üniversite)/.test(l)); };
let n = 0; for (const f of ["yv/399_328.json", "yv/399_327.json", "yv/399_329.json", "yv/398_328.json", "yv/400_328.json", "yv/ek/399_328.json", "yv/ek/399_327.json", "yv/ek/398_328.json"]) { if (!X(f)) continue; const L = JSON.parse(R(f, "utf8")), K = L.filter((a) => !bad(a)); n += L.length - K.length; if (f === F) K.unshift([NAME, 39.9347, 32.8282, 10]); W(f, JSON.stringify(K)); }
console.log("Hukuk Fakültesi düzeltmesi:", n, "eski kayıt kaldırıldı");
