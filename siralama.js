// table.sirala başlıklarına sıralama düğmesi ekler: artan, azalan, ilk sıra.
document.querySelectorAll("table.sirala").forEach((tablo) => {
  const govde = tablo.tBodies[0], ilk = [...govde.rows], basliklar = [...tablo.tHead.rows[0].cells];
  // Hücrenin sıralama değeri. Boş ya da başı okunamayan hücreler null olur ve hep sona gider.
  const deger = (satir, i, sayi) => {
    const s = satir.cells[i].textContent.replace(/\[\?\]/g, "").trim();
    if (!s || s[0] === "[") return null;
    if (!sayi) return s;
    if (s.startsWith("vermemiş")) return 0;
    // 1.6[..] gibi eksik rakamlarda okunamayan basamak sıfır sayılır.
    return parseFloat(s.replace(/\[(\.+)\]/g, (_, n) => "0".repeat(n.length)).replace(/\./g, "").replace("½", ",5").replace(",", "."));
  };
  basliklar.forEach((th, i) => {
    const dugme = document.createElement("button");
    dugme.type = "button";
    dugme.title = "Sırala";
    dugme.append(...th.childNodes);
    th.append(dugme);
    th.setAttribute("aria-sort", "none");
    dugme.addEventListener("click", () => {
      const yeni = { none: "ascending", ascending: "descending", descending: "none" }[th.getAttribute("aria-sort")];
      basliklar.forEach((b) => b.setAttribute("aria-sort", "none"));
      th.setAttribute("aria-sort", yeni);
      const yon = yeni === "descending" ? -1 : 1, sayi = th.hasAttribute("data-sayi");
      const sirali = yeni === "none" ? ilk : [...ilk].sort((a, b) => {
        const x = deger(a, i, sayi), y = deger(b, i, sayi);
        if (x === null || y === null) return (x === null) - (y === null);
        return yon * (sayi ? x - y : x.localeCompare(y, "tr"));
      });
      govde.append(...sirali);
    });
  });
});
