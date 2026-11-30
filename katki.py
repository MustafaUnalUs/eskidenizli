"""eskidenizli.com: 'Tanıyor musunuz?' (açıklama bekleyen fotoğraflar) ve Denizli vekilleri sayfaları."""
import json

import sayfalar


def build_taniyor(H):
    E, kare, MEDYA, nokta, L = H["E"], H["kare"], H["MEDYA"], H["nokta"], H["L"]
    bos = [(f, a) for f, a in H["TEKIL"] if not f["a"]]
    (H["OUT"] / "veri" / "taniyor.json").write_text(
        json.dumps([[f["no"], f["id"], a["ad"], int(sayfalar.yil_belli(f, a))] for f, a in bos], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    gruplar = {}
    for f, a in bos:
        gruplar.setdefault(a["slug"], (a, []))[1].append(f)
    acilir = "".join(
        f'<details class="tn-album"><summary><b>{E(a["ad"])}</b><span>{len(F)} fotoğraf</span></summary>'
        f'<div class="album-sayfa">{"".join(kare(f, a) for f in F)}</div></details>'
        for a, F in sorted(gruplar.values(), key=lambda x: -len(x[1])))
    body = f"""<header class="sayfa-bas">
  <p class="dosya">Katkı</p>
  <h1>Bunları <em>tanıyor musunuz?</em></h1>
  <p class="giris">Arşivdeki {nokta(len(bos))} fotoğrafın henüz açıklaması yok. Fotoğraflar tek tek gelir: tanıdığınız bir yer, yıl ya da yüz varsa bir cümleyle yazın, tanımıyorsanız geçin. Yazdıklarınız onaylanınca fotoğrafın altında adınızla görünür.</p>
</header>
<section class="bolum ust-yok tanima" id="tanima" data-medya="{MEDYA}" aria-label="Hızlı tanıma">
  <div class="tn-foto"><a class="tn-link" href="/" target="_blank" title="Büyük halini açın"><img alt="Açıklaması olmayan fotoğraf" id="tn-resim"></a><p class="tn-no" id="tn-no"></p></div>
  <form class="hizli-bilgi tn-form" data-sonraki novalidate>
    <label for="tn-metin">Bu fotoğraf hakkında ne biliyorsunuz?</label>
    <textarea id="tn-metin" name="metin" rows="4" maxlength="2000" placeholder="Örn. Delikliçınar, 1960’lar. Soldaki dükkân dedemin berber dükkânıydı."></textarea>
    <input name="ad" maxlength="120" autocomplete="name" placeholder="Adınız (isteğe bağlı, bilginin altında görünür)" aria-label="Adınız">
    <p class="dugmeler"><button class="dugme" type="submit">Gönder, sonrakine geç</button><button class="dugme dugme-cizgi" type="button" id="tn-gec">Tanımıyorum, sonraki</button></p>
    <p class="hb-durum" role="status" aria-live="polite"></p>
    {sayfalar.yil_kutusu("0000").replace('class="yil-oy"', 'class="yil-oy tn-yil" id="tn-yil"')}
    <p class="kucuk" id="tn-sayac"></p>
  </form>
</section>
<section class="bolum">
  <h2 class="onyil-bas">Bugünün soruları</h2>
  <p class="kucuk">Her gün 12 yeni fotoğraf. Başka fotoğraflar için düğmeye basın.</p>
  <div class="album-sayfa" id="tn-gun" data-medya="{MEDYA}"></div>
  <p class="ortala"><button type="button" class="dugme dugme-cizgi" id="tn-baska">12 fotoğraf daha</button></p>
  <h2 class="onyil-bas">Albümlere göre</h2>
  {acilir}
</section>"""
    H["write"]("/taniyor-musunuz/", H["layout"]("/taniyor-musunuz/", "Tanıyor musunuz?", body,
                                                desc=f"Açıklaması olmayan {nokta(len(bos))} eski Denizli fotoğrafı. Yerini, yılını ya da içindekileri tanıyorsanız bize yazın.",
                                                cls="taniyor-s"))
    return len(bos)


def build_vekiller(H):
    p = H["DATA"] / "vekiller.json"
    if not p.exists():
        return 0
    E, MEDYA, nokta = H["E"], H["MEDYA"], H["nokta"]
    V = {v["sira"]: v for v in json.loads(p.read_text(encoding="utf-8"))}
    DZ = json.loads((H["DATA"] / "vekil-duzen.json").read_text(encoding="utf-8"))
    ROMA = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX",
            "XXI", "XXII", "XXIII", "24", "25", "26", "27"]
    YIL = {1: "1920", 2: "1923", 3: "1927", 4: "1931", 5: "1935", 6: "1939", 7: "1943", 8: "1946", 9: "1950", 10: "1954", 11: "1957", 12: "1961",
           13: "1965", 14: "1969", 15: "1973", 16: "1977", 17: "1983", 18: "1987", 19: "1991", 20: "1995", 21: "1999", 22: "2002", 23: "2007",
           24: "2011", 25: "2015", 26: "2015 Kasım", 27: "2018"}
    OZEL = {"kurucu": ("Kurucu Meclis", "1961"), "senato": ("Cumhuriyet Senatosu", "1961–1980"), "danisma": ("Danışma Meclisi", "1981–1983")}
    kisiler = {}
    for o in DZ["kartlar"]:
        v = V.get(o["sira"])
        if not v: continue
        k = kisiler.setdefault(o["kisi"], {"ad": o["kisi"], "donem": set(), "kart": []})
        k["donem"].add(o["donem"]); k["kart"].append((o["donem"], v))
    for ad, ek in DZ.get("ek_donem", {}).items():
        if ad in kisiler: kisiler[ad]["donem"] |= set(ek)
    sayi = lambda d: d if isinstance(d, int) else {"kurucu": 11.5, "senato": 12.5, "danisma": 16.5}[d]  # noqa: E731
    DEVIR = [("Milli Mücadele ve tek parti yılları", "1920–1946", 1, 8), ("Demokrat Parti yılları", "1946–1960", 8, 11.9),
             ("1961 Anayasası dönemi", "1961–1980", 11.9, 16.9), ("1983’ten 2002’ye", "1983–2002", 16.9, 21.9), ("2002’den bugüne", "2002–2023", 21.9, 99)]
    for k in kisiler.values():
        k["ilk"] = min(sayi(d) for d in k["donem"])
        k["kart"].sort(key=lambda x: sayi(x[0]))
        # gösterilecek kart: en son döneme ait olan (bütün dönemleri yazar); yazısı okunamamışsa okunur olanlardan en yenisi
        okunur = [v for d, v in k["kart"] if len(v["ozgecmis"]) > 120]
        k["v"] = (okunur or [v for d, v in k["kart"]])[-1]
    def donem_cip(d):
        if isinstance(d, int):
            return f'<span class="vk-d" title="{YIL[d]}">{ROMA[d]}{"." if d <= 23 else "."} Dönem <small>{YIL[d]}</small></span>'
        a, y = OZEL[d]
        return f'<span class="vk-d vk-d-ozel">{a} <small>{y}</small></span>'
    bolumler, toplam = [], 0
    for baslik, yillar, alt, ust in DEVIR:
        K = sorted([k for k in kisiler.values() if alt <= k["ilk"] < ust], key=lambda k: (k["ilk"], k["ad"]))
        if not K: continue
        kartlar = []
        for k in K:
            v = k["v"]; D = sorted(k["donem"], key=sayi)
            parti = v["parti"].replace("Cumhuriyet Halk Partisi", "CHP").replace("Adalet ve Kalkınma Partisi", "AK Parti").replace("Milliyetçi Hareket Partisi", "MHP")
            ara = " ".join([k["ad"], parti, v["dogum_yeri"], v["ozgecmis"]] + [ROMA[d] + ". Dönem" if isinstance(d, int) else OZEL[d][0] for d in D])
            kartlar.append(f"""<li class="vk" data-ara="{E(ara)}">
  <details><summary>
    <img src="{MEDYA}/v/{v['id']}.jpg" alt="{E(k['ad'])} kartı" loading="lazy" width="{v['w']}" height="{v['h']}">
    <span class="vk-bas"><b>{E(k['ad'])}</b>{f' <i>{E(parti)}</i>' if parti and len(parti) < 12 else ''}</span>
    <span class="vk-donemler">{"".join(donem_cip(d) for d in D)}</span>
  </summary>
  <div class="vk-metin"><p>{E(v['ozgecmis'])}</p>{f"<p class=kucuk>Ölüm tarihi: {E(v['olum'])}</p>" if v['olum'] else ""}</div>
  </details></li>""")
        toplam += len(K)
        bolumler.append(f'<section class="bolum vk-devir"><div class="bolum-bas"><h2>{E(baslik)} <small>{yillar}</small></h2><p>{len(K)} vekil, ilk seçildikleri döneme göre.</p></div><ol class="vk-liste">{"".join(kartlar)}</ol></section>')
    body = f"""<header class="sayfa-bas">
  <p class="dosya"><a href="/fotograflar/">Albüm</a> · Tarih, belge ve basın</p>
  <h1>Denizli’nin vekilleri, <em>1920–2020</em></h1>
  <p class="giris">Yüz yılda Denizli’yi Meclis’te temsil eden {nokta(toplam)} milletvekili; her biri bir kez, ilk seçildiği döneme göre sıralı. Her kartın altında hangi dönemlerde vekillik yaptığı yazıyor. Ad, ilçe, parti ya da dönem yazarak arayın; karta dokununca yazılı hali açılır.</p>
  <form class="foto-ara" role="search" onsubmit="return false"><label for="vq">Vekillerde ara</label>
    <div><input id="vq" type="search" placeholder="Örn. Acıpayam, DP, avukat, IX. Dönem" autocomplete="off"></div></form>
  <p class="sayac" id="vsayac" aria-live="polite">{nokta(toplam)} vekil</p>
</header>
<div id="vliste">{"".join(bolumler)}</div>
<section class="bolum"><p class="kucuk">Kartlar Eski Denizli sayfasında “Denizli’nin 100 yıllık tüm vekilleri ve özgeçmişleri 1920–2020” albümüyle paylaşıldı. Yazılı metinler kartlardan otomatik okunmuştur; küçük okuma hataları olabilir, asıl bilgi kartın kendisidir. Hata görürseniz yazın.</p></section>"""
    H["write"]("/vekiller/", H["layout"]("/vekiller/", "Denizli’nin vekilleri 1920–2020", body,
                                         desc="Denizli milletvekilleri 1920–2020: fotoğrafları, partileri, doğum yerleri, meslekleri ve dönemleri. Aranabilir arşiv.",
                                         cls="vekil-s"))
    return toplam
