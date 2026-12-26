// "Gizle" düğmesi: yalnız günümüz Türkçesi metinleri bırakır. "Göster" sayfayı eski hâline getirir.
const kutu = document.querySelector(".gizle"), gizle = kutu.querySelector("button"), aciklama = kutu.querySelector("span");
kutu.hidden = false;
gizle.addEventListener("click", () => {
  const sade = document.body.classList.toggle("sade");
  gizle.textContent = sade ? "Göster" : "Gizle";
  aciklama.textContent = sade ? "Gizlenen bölümleri geri getirir." : "Yalnız günümüz Türkçesi metinler kalır.";
});
