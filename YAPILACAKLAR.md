# Eski Denizli: sonraya kalanlar

Bu liste, yapılabilmesi için site sahibinin bir şey yapması (izin, hesap, ayar) gereken ya da sonraya bırakılan işleri tutar.
Her yeni çalışmada önce buraya bakılır.

## Site sahibinin yapması gerekenler (bunlar olmadan çalışmaz)
- [x] **GITHUB_TOKEN** (29 Kasım 2026 eklendi, panel kaydı denendi): github.com → Settings → Developer settings → Fine-grained tokens; yalnız `eskidenizli` deposu, Contents: Read and write.
      Cloudflare Pages → eskidenizli → Settings → Variables and secrets → Secret `GITHUB_TOKEN`.
      Bu olmadan panelde "Kaydet ve yayınla", gelen kutusunda "Onayla", Bilgiler'de "Onayla" ve "Yükle" çalışmaz.
- [x] **Cloudflare Access (e-posta koduyla giriş)** (29 Kasım 2026; takım throbbing-glitter-8a6f, uygulama "Eski Denizli yönetim"): Zero Trust → Access → Applications → Self-hosted; eskidenizli.com/yonetim ve eskidenizli.com/gelen;
      Allow → Emails → sahibin e-postası; One-time PIN. Takım adı ve AUD kodu alınıp Pages'e `ACCESS_TAKIM`, `ACCESS_AUD` olarak eklenecek
      (bunları Claude ekleyebilir; Pages Write izni var). O zamana kadar giriş geçici şifreyle (`YONETICI_SIFRE`).
- [x] **ntfy bildirimleri** (29 Kasım 2026 denendi, çalışıyor): telefonda ntfy uygulaması, konu adı Pages gizli değişkeni `NTFY_KONU` (sahibine söylendi). Bir deneme gönderimiyle doğrulanacak.

## Facebook yorumları → panel (YARIM, 30 Kasım 2026)
- Amaç: sitedeki fotoğrafların Facebook'taki takipçi yorumlarını çekip panelin Bilgiler sekmesine "Facebook yorumu" olarak düşürmek;
  sahip onaylayınca fotoğrafın altında "Facebook'ta bir takipçimiz" adıyla (yazar adı olmadan) yayınlanır. Hiçbir yorum onaysız yayınlanmaz.
- Fotoğraf kimlikleri (data/albumler.json "id") Facebook fotoğraf kimlikleridir: GET /{id}/comments?fields=message,created_time&limit=100.
- Meta uygulaması hazır: "Eski Denizli Arşiv" (App ID 4773396832895267, Development modunda kalacak). İzinler: pages_show_list,
  pages_read_engagement, pages_read_user_content, business_management. Sayfa "Eski Denizli işletmesi" portföyüne bağlı; sahip tam erişimli.
- Anahtar: sahip, süresiz SAYFA anahtarını ortamın Network secrets bölümüne ekleyecek (host graph.facebook.com, Authorization: Bearer).
  Eklendikten sonra YENİ oturumda çekilecek. Yorumlar KV'ye "b:" kaydı olarak (kaynak: facebook) yazılabilir ya da data/fb-yorumlar.json'dan
  panele beslenebilir; çöp yorumlar ("çok güzel", emoji) baştan elenmeli.

## YouTube
- [x] 29 Kasım 2026'da kanala 6 video yüklendi; 3'ü 30 Kasım'da eklendi.
      Kimliği bilinenler: s-BNoZzQNms (1969 TCDD gezisi), lrf1HooncYk (Milli Mücadelede Denizli hareketi, videolar.json'da var),
      _K-4EGgsEcU (Denizlispor–Fenerbahçe 1986-87). Bilinmeyenler: IU2VDG65hBE (1321008388931904), IxSLb0Yij6I, ySEzk3JOJUg (başlık ve açıklama yok).
      YouTube'da başlıkları sayı olarak duruyor; sahip başlık verirse eklenir.

## Sonraya bırakılan geliştirmeler
- [ ] Cloudflare Turnstile (forma görünmez robot denetimi): Turnstile'da site anahtarı oluşturulmalı (sahip).
- [ ] İstatistik sekmesi: Cloudflare Web Analytics açılmalı (sahip), sonra panelde en çok bakılan fotoğraflar.
- [ ] Otomatik aylık yedek (arşiv zip'i → Google Drive): Drive bağlantısı gerekli.
- [ ] Aylık e-posta bülteni ("bu ay eklenenler"): e-posta gönderme hizmeti gerekli.
- [ ] Çoklu yönetici ve roller (yalnız açıklama düzeltebilen editör): Access kuralına e-posta eklemek + panelde rol.
- [ ] Panelde kırpma (döndürme var).
- [ ] Google Search Console kaydı (sahibin Google hesabıyla).
- [ ] Aynı panel acipayam.com ve mustafaunal.tr için.
- [ ] Sesli hatıralar: okurdan gelen ses kayıtları fotoğraf sayfasına.

## "Bir Şehrin Albümü" kitabı
- [ ] Kitap henüz yayımlanmayacak (sahibinin kararı, 29 Kasım 2026): sitede yalnız tanıtım ("hazırlanıyor") var, PDF siteye konmuyor
      (build.py medya/kitap-pdf'i çıkarır). Yayın kararı gelince: build.py'deki rmtree satırı kaldırılır, kitaplik.py'ye indirme düğmesi geri konur.
- [ ] Matbaa: sırt kalınlığı matbaadan öğrenilince `python3 tools/kapak_baski.py <klasör> <sırt_mm>`; ISBN gerekiyorsa barkod alanı.

## Takvime bağlı
- [ ] Aralık 2026 ortası: eski Worker `autumn-wood-87ce` (yedek) silinebilir; sahibinden onay alınacak.
- [ ] mustafaunal.tr: Facebook profil arşivi gelince içe aktarılacak.

## Notlar
- Panel değişiklikleri `data/yonetim.json` (+ geçmiş `data/yonetim-gecmis.json`), okur fotoğrafları `data/gelen-onay.json` + `gelen/`,
  okur bilgileri `data/bilgiler-onay.json`. Panel bunları GitHub'a doğrudan yazar: yerelde çalışmadan önce `git pull`.
- Elle fotoğraf eklerken (tools/grup_aktar.py) numara, gelen-onay.json'daki numaraları da hesaba katar.
- Olası kopya listesi: `python3 tools/benzer_bul.py` → data/benzer.json (yeni fotoğraflar eklenince yeniden çalıştırılmalı).
- Şehrin hafızası sayfaları (Kaybolan Denizli, Zaman çizelgesi, Eski adlar, Çarşı ve esnaf) `data/sehir.json`'dan üretilir.
  Oradaki her bilgi bir fotoğraf açıklamasından alındı; yeni madde eklerken de kaynak bir açıklama ya da onaylı okur bilgisi olmalı.
- "Ailemi bul" (/ailemi-bul/) sahibin isteğiyle menülerden kaldırıldı (site şehre odaklı); sayfalar yalnızca arama motorları için duruyor.
