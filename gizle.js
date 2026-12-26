// "Gizle" düğmesi: yalnız günümüz Türkçesi metinleri bırakır. "Göster" sayfayı eski hâline getirir.
// Gizleme doğrudan burada yapılır, tarayıcıda eski stil.css kalmış olsa da çalışır.
const kutu = document.querySelector(".gizle"), gizle = kutu.querySelector("button"), aciklama = kutu.querySelector("span");
const kalan = ["geri", "gizle", "belge"];
let sade = false;
kutu.hidden = false;
gizle.addEventListener("click", () => {
  sade = !sade;
  const ogeler = [...document.querySelector("main").children].filter((o) => o.tagName !== "H1" && !kalan.some((s) => o.classList.contains(s)));
  [...ogeler, ...document.querySelectorAll(".harf")].forEach((o) => { o.style.display = sade ? "none" : ""; });
  gizle.textContent = sade ? "Göster" : "Gizle";
  aciklama.textContent = sade ? "Gizlenen bölümleri geri getirir." : "Yalnız günümüz Türkçesi metinler kalır.";
});
