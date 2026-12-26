"""dosyalar/ altındaki metinlerden web sayfalarını üretir. Çalıştırma: python3 yap.py (ek paket gerekmez)"""
import csv, hashlib, html, json, re
from pathlib import Path

KOK = Path(__file__).parent
AD = "Osmanlı Arşivi okumaları"


def isaretle(metin):
    """[?] ve [...] işaretlerini vurgular."""
    if re.search(r"</?[a-z]+>|<\?>", metin):
        raise SystemExit("Okuma metninde HTML etiketi var, düz [?] yazın: " + metin[:80])
    return re.sub(r"\[(\?|\.\.\.)\]", r"<mark>[\1]</mark>", html.escape(metin, quote=False))


def belge(sira, b):
    satirlar = "".join(f"<li>{isaretle(s)}</li>" for s in b["harfiyen"])
    paragraflar = "".join(f"<p>{isaretle(p)}</p>" for p in b["gunumuz"])
    ek = re.sub(r"(?<!<mark>)\[\?\](?!</mark>)", "<mark>[?]</mark>", b.get("ek_html", ""))
    if ek and "<table" not in ek:  # Açıklama ve ek notlar "Gizle" ile gizlenir, çeviri tabloları kalır.
        ek = f'<div class="harf">{ek}</div>'
    return (f'<section class="belge"><h2 id="{b["id"]}">{sira}. {b["baslik"]}</h2><p class="alt">{isaretle(b["kunye"])}</p>'
            f'<div class="harf"><h3>Harfiyen metin</h3><ol class="hm">{satirlar}</ol><p class="im">{isaretle(b["tarih_imza"])}</p></div>'
            f"<h3>Günümüz Türkçesiyle</h3>{paragraflar}{ek}</section>\n")


GIZLE = ('<div class="gizle" hidden><button type="button">Gizle</button>'
         "<span>Yalnız günümüz Türkçesi metinler kalır.</span></div>")


ALTIN = 6.61519 / 100  # 1 kuruşun gram altın karşılığı (1844 lirası)
DUZELTME = 43.94 * 20.67 / 3593.08  # ABD enflasyonu 1845-2026 x ons altın 1845 / ons altın 23.12.2026


def hane_tablosu(yol):
    """haneler.csv dosyasını tabloya çevirir. Eksik okunan ([.]) rakamlar çevrilmez."""
    def gram(s, carpan):
        s = s.replace(" [?]", "").replace(".", "")
        return f"{int(s) * carpan:.1f} g".replace(".", ",") if s.isdigit() else ""
    satir = "".join(
        f'<tr><td>{h["hane"]}</td><td>{isaretle(h["hane_reisi"])}</td><td>{isaretle(h["varlik"])}</td>'
        + "".join(f"<td>{isaretle(h[a])}</td><td>{gram(h[a], ALTIN)}</td><td>{gram(h[a], ALTIN * DUZELTME)}</td>" for a in ("gelir_kurus", "vergi_kurus")) + "</tr>"
        for h in csv.DictReader(yol.open(encoding="utf-8")))
    return ('<div class="tw"><table class="hane sirala"><thead><tr><th data-sayi>Hane</th><th>Hane reisi</th><th>Varlık</th><th data-sayi>Gelir (kuruş)</th>'
            "<th data-sayi>Gelir, altın</th><th data-sayi>Gelir, düzeltilmiş</th><th data-sayi>Vergi (kuruş)</th><th data-sayi>Vergi, altın</th><th data-sayi>Vergi, düzeltilmiş</th>"
            f"</tr></thead><tbody>{satir}</tbody></table></div>")


def koy_tablosu(yol):
    """Birden çok köyü olan defterlerin haneler.csv dosyasını tabloya çevirir."""
    satir = ""
    for h in csv.DictReader(yol.open(encoding="utf-8")):
        s = h["gelir_kurus"].replace(".", "")
        gram = [f"{int(s) * c:.1f} g".replace(".", ",") if s.isdigit() else "" for c in (ALTIN, ALTIN * DUZELTME)]
        satir += "<tr>" + "".join(f"<td>{isaretle(x)}</td>" for x in [*h.values(), *gram]) + "</tr>"
    return ('<div class="tw"><table class="sirala"><thead><tr><th>Köy</th><th data-sayi>Hane</th><th>Hane reisi</th><th>Adı geçen öbür erkekler</th>'
            "<th data-sayi>Gelir (kuruş)</th><th data-sayi>Gelir, altın</th><th data-sayi>Gelir, düzeltilmiş</th></tr></thead>"
            f'<tbody>{satir}</tbody></table></div>')


def mal_tablosu(yol):
    """Gelir yerine mal değeri yazan defterlerin haneler.csv dosyasını tabloya çevirir."""
    satir = "".join("<tr>" + "".join(f"<td>{isaretle(x)}</td>" for x in h.values()) + "</tr>" for h in csv.DictReader(yol.open(encoding="utf-8")))
    return ('<div class="tw"><table class="sirala"><thead><tr><th>Köy</th><th data-sayi>Kayıt</th><th>Defterdeki ad</th><th>Günümüz Türkçesiyle</th>'
            "<th data-sayi>Arazi (kile)</th><th data-sayi>Bağ (dönüm)</th><th>Ayrıca</th><th data-sayi>Değer (kuruş)</th></tr></thead>"
            f'<tbody>{satir}</tbody></table></div>')


def liste_tablosu(yol, sutunlar, ornek):
    """CSV dosyasını aranabilir ve sıralanabilir tabloya çevirir. Sütun: (CSV'deki ad, başlık, özellik, hücre sınıfı)."""
    bas = "".join(f"<th{' ' + o if o else ''}>{b}</th>" for _, b, o, _ in sutunlar)
    satir = "".join("<tr>" + "".join(f'<td{f" class={c}" if c else ""}>{isaretle(h[a])}</td>' for a, _, _, c in sutunlar) + "</tr>"
                    for h in csv.DictReader(yol.open(encoding="utf-8")))
    return (f'<div class="tw"><table class="sirala ara" data-ornek="{ornek}"><thead><tr>{bas}</tr></thead><tbody>{satir}</tbody></table></div>')


def detay_tablosu(yol):
    """Tarlası, hayvanı ve vergisi de çıkarılmış gelir defterleri."""
    return liste_tablosu(yol, [("koy", "Yer", "data-secim", ""), ("hane", "Hane", "data-sayi", ""), ("reis", "Hane reisi", "", "ort"),
                               ("diger", "Öbür erkekler", "", "ort"), ("ekili", "Ekili tarla", "data-sayi", ""), ("ekilmeyen", "Ekilmeyen", "data-sayi", ""),
                               ("cayir", "Çayır", "data-sayi", ""), ("bag", "Bağ", "data-sayi", ""), ("hayvanlar", "Hayvanlar ve notlar", "", "gen"),
                               ("vergi", "Vergi", "data-sayi", ""), ("osur", "Öşür", "data-sayi", ""), ("gelir", "Gelir", "data-sayi", "")], "Ad, köy ya da hayvan")


def kisi_tablosu(yol):
    """Yoklama defterlerindeki kişilerin listesi."""
    return liste_tablosu(yol, [("kisi", "Kişi", "", "ort"), ("yas", "Yaş", "data-sayi", ""), ("yer", "Köy ya da mahalle", "", "ort"), ("olay", "Olay", "data-secim", ""),
                               ("ayrinti", "Ayrıntı", "", "gen"), ("memleket", "Memleket", "", ""), ("din", "Topluluk", "data-secim", ""),
                               ("bolum", "Bölüm", "data-secim", "ort"), ("goruntu", "Görüntü", "data-sayi", ""), ("no", "No.", "data-sayi", "")], "Ad, köy ya da memleket")


def surum(ad):
    """Dosya adına içeriğinin özetini ekler: dosya değişince tarayıcı eski kopyayı kullanmaz."""
    return f"{ad}?v={hashlib.sha256((KOK / ad).read_bytes()).hexdigest()[:8]}"


def sayfa(baslik, ozet, govde):
    # Kodlar sayfanın sonunda, birer kez yüklenir: her tablo işlenir, düğmeler çiftlenmez.
    govde = re.sub(r'<script src="(?:suzgec|siralama)[.]js"></script>', "", govde)
    if "sirala ara" in govde:
        govde += '\n<script src="' + surum("suzgec.js") + '"></script>'
    if re.search(r'<table class="[^"]*sirala', govde):
        govde += '\n<script src="' + surum("siralama.js") + '"></script>'
    b, o = html.escape(baslik), html.escape(ozet)
    return (f'<!DOCTYPE html>\n<html lang="tr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{b}</title>'
            f'<meta name="description" content="{o}"><meta property="og:title" content="{b}">'
            f'<meta property="og:description" content="{o}"><meta name="twitter:card" content="summary">'
            f'<link rel="stylesheet" href="{surum("stil.css")}"></head><body><main>\n{govde}\n</main></body></html>\n')


binlik = lambda n: f"{n:,}".replace(",", ".")
satir_say = lambda yol: sum(1 for _ in csv.DictReader(yol.open(encoding="utf-8"))) if yol.exists() else 0

liste, n_dosya, n_sayfa, n_belge, n_hane, n_kisi = "", 0, 0, 0, 0, 0
# Ana sayfada en son eklenen dosya en üstte durur (kunye.json "eklendi": YYYY-AA-GG SS:DD:ss, UTC)
def eklendi(p):
    return json.loads((p / "kunye.json").read_text(encoding="utf-8"))["eklendi"]


for klasor in sorted((p for p in (KOK / "dosyalar").iterdir() if p.is_dir()), key=eklendi, reverse=True):
    oku = lambda ad: (klasor / ad).read_text(encoding="utf-8")
    k, belgeler = json.loads(oku("kunye.json")), json.loads(oku("belgeler.json"))
    govde = oku("sayfa.html").replace("<!--BELGELER-->", "".join(belge(i, b) for i, b in enumerate(belgeler, 1)))
    if (klasor / "haneler.csv").exists():
        ilk = oku("haneler.csv")
        tablo = detay_tablosu if ilk.startswith("koy,hane,reis,") else mal_tablosu if ilk.startswith("koy,kayit,") else koy_tablosu if ilk.startswith("koy,") else hane_tablosu
        govde = govde.replace("<!--HANELER-->", tablo(klasor / "haneler.csv"))
    if (klasor / "kisiler.csv").exists():
        govde = govde.replace("<!--KISILER-->", kisi_tablosu(klasor / "kisiler.csv"))
    toc = "".join(f'<li><a href="#{a}">{re.sub(r"^[0-9]+[.] ", "", b)}</a></li>'
                  for a, b in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', govde))
    govde = govde.replace("<!--TOC-->", f"<nav aria-label=İçindekiler><b>İçindekiler</b><ol>{toc}</ol></nav>")
    # "Gizle" düğmesi başlığın ve varsa altındaki künye satırının hemen altında durur.
    govde, n = re.subn(r'(</h1>\s*(?:<p class="alt">.*?</p>)?)', lambda m: m[1] + "\n" + GIZLE, govde, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"{klasor.name}: başlık bulunamadı, Gizle düğmesi konamadı")
    govde = '<p class="alt geri"><a href="index.html">← Bütün dosyalar</a></p>' + govde + '\n<script src="' + surum("gizle.js") + '"></script>'
    (KOK / f"{klasor.name}.html").write_text(sayfa(f'{k["kod"]}: {k["baslik"]}', k["ozet"], govde), encoding="utf-8")
    liste += (f'<h2><a href="{klasor.name}.html">{k["kod"]}: {k["baslik"]}</a></h2><p>{k["ozet"]}</p>'
              f'<p class="alt">{k["tarih"]}, {len(belgeler)} belge</p>\n')
    n_dosya, n_sayfa, n_belge = n_dosya + 1, n_sayfa + k["okunan_sayfa"], n_belge + len(belgeler)
    n_hane, n_kisi = n_hane + satir_say(klasor / "haneler.csv"), n_kisi + satir_say(klasor / "kisiler.csv")
    print(klasor.name, len(belgeler), "belge")

giris = (f"<h1>{AD}</h1><p>El yazısı Osmanlı Arşivi belgelerinin satır satır Latin harflerine aktarılmış metinleri "
         "ve günümüz Türkçesiyle çevirileri. Okumalar yapay zekâ yardımıyla yapılmıştır, günümüz Türkçesi çeviriler uzman onayından geçmemiştir. "
         "Emin olunmayan yerler <mark>[?]</mark> ile işaretlidir.</p>\n"
         f'<div class="sayac"><p>Okunan dosya: <b>{binlik(n_dosya)}</b> · Okunan sayfa: <b>{binlik(n_sayfa)}</b></p>'
         f'<p class="alt">{binlik(n_belge)} belge · {binlik(n_hane)} hane ve mal kaydı · {binlik(n_kisi)} nüfus kaydı</p></div>\n')
(KOK / "index.html").write_text(sayfa(AD, "Osmanlı Arşivi belgelerinin harfiyen metinleri ve günümüz Türkçesi.", giris + liste), encoding="utf-8")
