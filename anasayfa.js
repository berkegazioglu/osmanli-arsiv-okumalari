// Anasayfa: haftanın dosyası, takvimde bu günler, rastgele dosya ve üst arama kutusu.
{
  const bul = (s) => document.querySelector(s), gun = 864e5, simdi = new Date();
  const hafta = [...bul("#hafta").children], sira = Math.floor(simdi / gun / 7) % hafta.length;
  hafta.forEach((d, i) => { d.hidden = i !== sira; });

  // Yıla bakmadan takvimdeki uzaklık; aynı dosyadan yalnız en yakın belge alınır.
  const uzaklik = (a, g) => { const f = Math.abs(Date.UTC(2000, a - 1, g) - Date.UTC(2000, simdi.getMonth(), simdi.getDate())) / gun; return Math.min(f, 366 - f); };
  const gorulen = new Set();
  const yakin = JSON.parse(bul("#tarihler").textContent).map((t) => ({ ...t, u: uzaklik(t.a, t.g) })).sort((x, y) => x.u - y.u || x.y - y.y)
    .filter((t) => !gorulen.has(t.d) && gorulen.add(t.d)).slice(0, 5);
  yakin.forEach((t) => {
    const li = document.createElement("li"), a = document.createElement("a"), b = document.createElement("b");
    b.textContent = t.t; a.href = `${t.d}.html#${t.b}`; a.textContent = t.k;
    li.append(b, ": ", a, ` (${t.n})`); bul("#takvim ul").append(li);
  });
  bul("#takvim").hidden = !yakin.length;

  const sayfalar = [...document.querySelectorAll("table.ara td:first-child a")].map((a) => a.getAttribute("href"));
  bul("#rastgele").addEventListener("click", (e) => { e.preventDefault(); location.href = sayfalar[Math.floor(Math.random() * sayfalar.length)]; });
  bul("#ustara").addEventListener("submit", (e) => {
    e.preventDefault();
    const kutu = bul(".suzgec input");
    kutu.value = bul("#sozcuk").value;
    kutu.dispatchEvent(new Event("input", { bubbles: true }));
    bul("#dosyalar").scrollIntoView();
  });
}
