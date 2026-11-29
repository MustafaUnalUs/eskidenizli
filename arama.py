"""eskidenizli.com/ara/: bütün arşivde tek arama (fotoğraflar, mekânlar, albümler, vekiller, kitap, şehitler)."""
import json


def build(H, mekanlar):
    E = H["E"]
    D = H["DATA"]
    veri = {
        "m": H["MEDYA"],
        "mekan": [[m["slug"], m["ad"], len(F)] for m, F in mekanlar],
        "album": [[a["slug"], a["ad"], len(a["foto"])] for a in H["ALB"]],
        "vekil": [],
        "kitap": [],
    }
    vp = D / "vekiller.json"
    if vp.exists():
        kisi = {o["sira"]: o["kisi"] for o in json.loads((D / "vekil-duzen.json").read_text(encoding="utf-8"))["kartlar"]}
        gorulen = {}
        for v in json.loads(vp.read_text(encoding="utf-8")):  # aynı vekilin her dönem kartı: aramada bir kez, en son kartıyla
            ad = kisi.get(v["sira"]) or v["ad"]
            if ad: gorulen[ad] = [ad, v["parti"], v["donem"], v["dogum_yeri"], v["ozgecmis"][:400]]
        veri["vekil"] = list(gorulen.values())
    kp = D / "kitap-kucuk-denizli-tarihi.json"
    if kp.exists():
        veri["kitap"] = [["kucuk-denizli-tarihi", "Küçük Denizli Tarihi", s["no"], " ".join(s["metin"])]
                         for s in json.loads(kp.read_text(encoding="utf-8")) if s["metin"]]
    (H["OUT"] / "veri" / "ara.json").write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    body = """<header class="sayfa-bas">
  <p class="dosya">Arama</p>
  <h1>Arşivin <em>tamamında</em> arayın</h1>
  <p class="giris">Bir yer, bir köy, bir ad, bir yıl yazın: fotoğraflar, mekânlar, albümler, şehit kayıtları, vekiller ve kitap sayfaları birlikte gelsin.</p>
  <form class="foto-ara genis" role="search" action="/ara/" onsubmit="return false"><label for="aq">Arayın</label>
    <div><input id="aq" name="q" type="search" placeholder="Örn. Tavas, Delikliçınar, 1938, Akçakoca" autocomplete="off" autofocus></div></form>
  <p class="sayac" id="asayac" aria-live="polite"></p>
</header>
<section class="bolum ust-yok" id="asonuc"></section>"""
    H["write"]("/ara/", H["layout"]("/ara/", "Arama", body, desc="Eski Denizli arşivinde arama: fotoğraflar, mekânlar, şehitler, vekiller, kitaplar.", cls="ara-s"))
