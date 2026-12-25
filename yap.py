"""dosyalar/ altındaki metinlerden web sayfalarını üretir. Çalıştırma: python3 yap.py (ek paket gerekmez)"""
import csv, html, json, re
from pathlib import Path

KOK = Path(__file__).parent
AD = "Osmanlı Arşivi okumaları"


def isaretle(metin):
    """[?] ve [...] işaretlerini vurgular."""
    return re.sub(r"\[(\?|\.\.\.)\]", r"<mark>[\1]</mark>", html.escape(metin, quote=False))


def belge(sira, b):
    satirlar = "".join(f"<li>{isaretle(s)}</li>" for s in b["harfiyen"])
    paragraflar = "".join(f"<p>{isaretle(p)}</p>" for p in b["gunumuz"])
    ek = re.sub(r"(?<!<mark>)\[\?\](?!</mark>)", "<mark>[?]</mark>", b.get("ek_html", ""))
    return (f'<h2 id="{b["id"]}">{sira}. {b["baslik"]}</h2><p class="alt">{isaretle(b["kunye"])}</p>'
            f'<h3>Harfiyen metin</h3><ol class="hm">{satirlar}</ol><p class="im">{isaretle(b["tarih_imza"])}</p>'
            f"<h3>Günümüz Türkçesiyle</h3>{paragraflar}{ek}\n")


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


def sayfa(baslik, ozet, govde):
    # Kodlar sayfanın sonunda, birer kez yüklenir: her tablo işlenir, düğmeler çiftlenmez.
    govde = re.sub(r'<script src="(?:suzgec|siralama)[.]js"></script>', "", govde)
    if "sirala ara" in govde:
        govde += '\n<script src="suzgec.js"></script>'
    if re.search(r'<table class="[^"]*sirala', govde):
        govde += '\n<script src="siralama.js"></script>'
    b, o = html.escape(baslik), html.escape(ozet)
    return (f'<!DOCTYPE html>\n<html lang="tr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{b}</title>'
            f'<meta name="description" content="{o}"><meta property="og:title" content="{b}">'
            f'<meta property="og:description" content="{o}"><meta name="twitter:card" content="summary">'
            f'<link rel="stylesheet" href="stil.css"></head><body><main>\n{govde}\n</main></body></html>\n')


Y = json.loads((KOK / "yazilar" / "yazilar.json").read_text(encoding="utf-8"))
YAZI = {y["dosya"]: (KOK / "yazilar" / f'{y["dosya"]}.html').read_text(encoding="utf-8") for y in Y["yazilar"]}
KONU = {d: k for k, ds in Y["konular"].items() for d in ds}
AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
binlik = lambda n: f"{n:,}".replace(",", ".")
satir_say = lambda yol: sum(1 for _ in csv.DictReader(yol.open(encoding="utf-8"))) if yol.exists() else 0


def icindekiler(govde):
    toc = "".join(f'<li><a href="#{a}">{re.sub(r"^[0-9]+[.] ", "", b)}</a></li>'
                  for a, b in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', govde))
    return govde.replace("<!--TOC-->", f"<nav aria-label=İçindekiler><b>İçindekiler</b><ol>{toc}</ol></nav>")


def ilk_tarih(b):
    """Belgenin miladi günü: önce tarih satırında, sonra başlıkta ve künyede aranır."""
    for alan in (b["tarih_imza"], b["baslik"], b["kunye"]):
        m = re.search(rf"\b(\d{{1,2}}) ({'|'.join(AYLAR)}) (1[789]\d\d)\b", alan)
        if m:
            return int(m[1]), AYLAR.index(m[2]) + 1, int(m[3])


kodlar, satirlar, tarihler, n_belge, n_hane, n_kisi, n_sayfa = {}, "", [], 0, 0, 0, 0
for klasor in sorted(p for p in (KOK / "dosyalar").iterdir() if p.is_dir()):
    oku = lambda ad: (klasor / ad).read_text(encoding="utf-8")
    k, belgeler = json.loads(oku("kunye.json")), json.loads(oku("belgeler.json"))
    govde = oku("sayfa.html").replace("<!--BELGELER-->", "".join(belge(i, b) for i, b in enumerate(belgeler, 1)))
    if (klasor / "haneler.csv").exists():
        ilk = oku("haneler.csv")
        tablo = detay_tablosu if ilk.startswith("koy,hane,reis,") else mal_tablosu if ilk.startswith("koy,kayit,") else koy_tablosu if ilk.startswith("koy,") else hane_tablosu
        govde = govde.replace("<!--HANELER-->", tablo(klasor / "haneler.csv"))
    if (klasor / "kisiler.csv").exists():
        govde = govde.replace("<!--KISILER-->", kisi_tablosu(klasor / "kisiler.csv"))
    gecen = " · ".join(f'<a href="yazi-{y["dosya"]}.html">{y["baslik"]}</a>' for y in Y["yazilar"] if "{{" + klasor.name + "}}" in YAZI[y["dosya"]])
    govde = ('<p class="alt"><a href="index.html">← Anasayfa</a></p>' + icindekiler(govde)
             + (f'<p class="alt">Bu dosyanın geçtiği yazılar: {gecen}</p>' if gecen else ""))
    (KOK / f"{klasor.name}.html").write_text(sayfa(f'{k["kod"]}: {k["baslik"]}', k["ozet"], govde), encoding="utf-8")
    kodlar[klasor.name] = k["kod"]
    if klasor.name not in KONU:
        print("UYARI: yazilar.json içinde konusu yok:", klasor.name)
    satirlar += (f'<tr><td><a href="{klasor.name}.html">{k["kod"]}</a></td><td><b>{k["baslik"]}</b><br>{isaretle(k["ozet"])}</td>'
                 f'<td>{KONU.get(klasor.name, "Öbür")}</td><td>{isaretle(k["tarih"])}</td><td>{len(belgeler)}</td></tr>')
    for b in belgeler:
        if t := ilk_tarih(b):
            ad = re.sub(r"\s*\([^()]*\d{4}[^()]*\)$", "", b["baslik"])
            tarihler.append(dict(d=klasor.name, b=b["id"], g=t[0], a=t[1], y=t[2], t=f"{t[0]} {AYLAR[t[1] - 1]} {t[2]}", k=ad, n=k["kod"]))
    n_sayfa += k["okunan_sayfa"]
    n_belge, n_hane, n_kisi = n_belge + len(belgeler), n_hane + satir_say(klasor / "haneler.csv"), n_kisi + satir_say(klasor / "kisiler.csv")
    print(klasor.name, len(belgeler), "belge")

oran = lambda pay, payda: f"{pay * 100 / payda:.1f}".replace(".", ",")
KOYLER = Y["koyler_1845"]
DOLGU = {
    "<!--KOYGELIR-->": "".join(f"<tr><td>{isaretle(a)}</td><td>{z}</td><td>{h}</td><td>{binlik(g)}</td><td>{binlik(g // h)}</td></tr>" for a, z, h, g, _ in sorted(KOYLER, key=lambda r: -r[3] / r[2])),
    "<!--KOYVERGI-->": "".join(f"<tr><td>{isaretle(a)}</td><td>{z}</td><td>{binlik(g)}</td><td>{binlik(v)}</td><td>{oran(v, g)}</td></tr>" for a, z, _, g, v in sorted(KOYLER, key=lambda r: -r[4] / r[3])),
}
for y in Y["yazilar"]:
    ham = YAZI[y["dosya"]]
    gecen = list(dict.fromkeys(re.findall(r"\{\{([^}]+)\}\}", ham)))
    ham += '<h2 id="belgeler">Bu yazıda kullanılan dosyalar</h2><ul>' + "".join(
        f'<li>{{{{{d}}}}}: {json.loads((KOK / "dosyalar" / d / "kunye.json").read_text(encoding="utf-8"))["baslik"]}</li>' for d in gecen) + "</ul>"
    for isaret, ic in DOLGU.items():
        ham = ham.replace(isaret, ic)
    ham = re.sub(r"\{\{([^}]+)\}\}", lambda m: f'<a href="{m[1]}.html">{kodlar[m[1]]}</a>', ham)
    ham = re.sub(r"(?<!<mark>)\[(\?|\.\.\.)\](?!</mark>)", r"<mark>[\1]</mark>", ham)
    oburleri = " · ".join(f'<a href="yazi-{o["dosya"]}.html">{o["baslik"]}</a>' for o in Y["yazilar"] if o is not y)
    govde = f'<p class="alt"><a href="index.html">← Anasayfa</a></p><h1>{y["baslik"]}</h1>' + icindekiler(ham) + f'<p class="alt">Öbür yazılar: {oburleri}</p>'
    (KOK / f'yazi-{y["dosya"]}.html').write_text(sayfa(y["baslik"], y["ozet"], govde), encoding="utf-8")

ana = (KOK / "anasayfa.html").read_text(encoding="utf-8")
for isaret, ic in {
    "<!--N-DOSYA-->": binlik(len(kodlar)), "<!--N-SAYFA-->": binlik(n_sayfa), "<!--N-BELGE-->": binlik(n_belge), "<!--N-HANE-->": binlik(n_hane), "<!--N-KISI-->": binlik(n_kisi),
    "<!--KONULAR-->": "".join(f'<a href="yazi-{y["dosya"]}.html">{y["baslik"].split(":")[0]}</a>' for y in Y["yazilar"]),
    "<!--DOSYALAR-->": '<div class="tw"><table class="sirala ara" data-ornek="Köy, kişi ya da konu"><thead><tr><th>Dosya</th><th>Konu</th><th data-secim>Alan</th><th>Tarih</th>'
                       f'<th data-sayi>Belge</th></tr></thead><tbody>{satirlar}</tbody></table></div>',
}.items():
    ana = ana.replace(isaret, ic)
ana = sayfa(AD, "Osmanlı Arşivi belgelerinin harfiyen metinleri, günümüz Türkçesi ve belgelerden yazılmış konu yazıları.", ana)
veri = json.dumps(tarihler, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
ana = ana.replace("\n</main>", f'\n<script type="application/json" id="tarihler">{veri}</script>\n<script src="anasayfa.js"></script>\n</main>')
(KOK / "index.html").write_text(ana, encoding="utf-8")
print("anasayfa:", len(kodlar), "dosya,", n_sayfa, "sayfa,", n_belge, "belge,", n_hane, "hane,", n_kisi, "kişi,", len(tarihler), "tarihli belge")
