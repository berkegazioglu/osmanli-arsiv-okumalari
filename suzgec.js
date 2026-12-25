// table.ara üstüne arama kutusu ve sütun seçicileri koyar. Aramada şapka ve büyük-küçük harf farkı gözetilmez.
document.querySelectorAll("table.ara").forEach((tablo) => {
  const sade = (s) => s.toLocaleLowerCase("tr").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i").replace(/[’']/g, "'");
  const satirlar = [...tablo.tBodies[0].rows].map((tr) => ({ tr, metin: sade([...tr.cells].map((h) => h.textContent).join(" ")) }));
  const kutu = document.createElement("form"), sayac = document.createElement("output"), secimler = [];
  const etiket = (ad, oge) => { const e = document.createElement("label"); e.append(ad, oge); kutu.append(e); return oge; };
  kutu.className = "suzgec";
  kutu.addEventListener("submit", (e) => e.preventDefault());
  const ara = etiket("Ara", Object.assign(document.createElement("input"), { type: "search", placeholder: tablo.dataset.ornek || "" }));
  [...tablo.tHead.rows[0].cells].forEach((th, i) => {
    if (!th.hasAttribute("data-secim")) return;
    const sec = etiket(th.textContent.trim(), document.createElement("select"));
    sec.append(new Option("Hepsi", ""));
    new Set(satirlar.map(({ tr }) => tr.cells[i].textContent)).forEach((d) => d && sec.append(new Option(d)));
    secimler.push([i, sec]);
  });
  kutu.append(sayac);
  const uygula = () => {
    const sozler = sade(ara.value).split(/\s+/).filter(Boolean);
    let n = 0;
    satirlar.forEach(({ tr, metin }) => {
      const var_ = sozler.every((s) => metin.includes(s)) && secimler.every(([i, s]) => !s.value || tr.cells[i].textContent === s.value);
      tr.hidden = !var_;
      n += var_;
    });
    sayac.textContent = `${n} kayıt`;
  };
  kutu.addEventListener("input", uygula);
  tablo.closest(".tw").before(kutu);
  uygula();
});
