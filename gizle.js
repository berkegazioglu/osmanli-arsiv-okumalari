// "Gizle" düğmesi yalnız harfiyen metin bölümlerini gizler, "Göster" geri getirir.
const kutu = document.querySelector(".gizle"), gizle = kutu.querySelector("button"), aciklama = kutu.querySelector("span");
let gizli = false;
kutu.hidden = false;
gizle.addEventListener("click", () => {
  gizli = !gizli;
  document.querySelectorAll(".harf").forEach((o) => { o.style.display = gizli ? "none" : ""; });
  gizle.textContent = gizli ? "Göster" : "Gizle";
  aciklama.textContent = gizli ? "Harfiyen metinleri geri getirir." : "Harfiyen metinleri gizler.";
});
