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

## Facebook yorumları (4 Aralık 2026 yapıldı)
- Sayfa anahtarı ortamda (graph.facebook.com). Bütün gönderiler tarandı; yorumlar sıkı süzgeçle (telefon, link, küfür, siyaset,
  reklam, etiket, dua, sitem, soru, somut ipucu yok) ve elle okunarak eklendi: ~550 fotoğraf bilgisi, 22 video bilgisi
  (data/video-bilgiler.json), arşivde olmayan 57 fotoğraf (No. 3572–3628, gelen-onay.json). Gönderen: "Facebook’ta bir takipçimiz".
- Eşleştirme: gönderi eki target id = albumler.json "id"; olmazsa görüntü dHash'i (fark ≤ 4). Çok fotoğraflı albüm gönderileri alınmadı.
- Dikkat: panelden kalıcı silinmiş fotoğraflar (yonetim.json "sil") aktarımdan hariç tutulmalı.
- Yeni yorumlar: `python3 tools/fb_yorum_cek.py` (önce `--dene`). Süzgeç: tools/fb_suzgec.py. Durum ve gönderi→fotoğraf eşleşmesi:
  data/fb-durum.json. Süzülen yorumlar data/fb-bekleyen.json'a düşer; panelde Bilgiler sekmesinde "Facebook yorumu" olarak onay bekler.
  Her ayın 1'inde zamanlanmış görev çalıştırır (Claude, yeni oturumda). Cloudflare anahtarının KV izni olmadığı için kuyruk KV'de değil depoda.
- Kalan: YouTube'da olmayan 48 Facebook videosu; çok fotoğraflı albüm gönderileri; video yorumları otomatik çekilmiyor.

## YouTube
- [x] 29 Kasım 2026'da kanala 6 video yüklendi; 3'ü 30 Kasım'da eklendi.
      Kimliği bilinenler: s-BNoZzQNms (1969 TCDD gezisi), lrf1HooncYk (Milli Mücadelede Denizli hareketi, videolar.json'da var),
      _K-4EGgsEcU (Denizlispor–Fenerbahçe 1986-87). Bilinmeyenler: IU2VDG65hBE (1321008388931904), IxSLb0Yij6I, ySEzk3JOJUg (başlık ve açıklama yok).
      YouTube'da başlıkları sayı olarak duruyor; sahip başlık verirse eklenir.

## Sonraya bırakılan geliştirmeler
- [ ] Cloudflare Turnstile (forma görünmez robot denetimi): Turnstile'da site anahtarı oluşturulmalı (sahip).
- [~] İstatistik: sahip Analytics'i açtı (5 Aralık 2026). Canlı sayfada Web Analytics betiği görünmüyor; sayfa bazında sayı için
      Cloudflare Web Analytics betiği (site etiketi) siteye eklenmeli. Panelde "en çok bakılan fotoğraflar" için Pages'e
      Account Analytics: Read izinli bir Cloudflare anahtarı (gizli değişken) gerekir.
- [ ] Otomatik aylık yedek (arşiv zip'i → Google Drive): Drive bağlantısı gerekli.
- [ ] Aylık e-posta bülteni ("bu ay eklenenler"): e-posta gönderme hizmeti gerekli.
- [ ] Çoklu yönetici ve roller (yalnız açıklama düzeltebilen editör): Access kuralına e-posta eklemek + panelde rol.
- [ ] Panelde kırpma (döndürme var).
- [x] Google Search Console kaydı (sahip açtı, 5 Aralık 2026).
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

## Yeni oturum için (sahibin koyduğu kurallar)
- Sahip Türkçe, sade ve kısa cevap ister; uzun prosedür istemez.
- Üç site: eskidenizli (bu repo), acipayam.com (MustafaUnalUs/acipayam), mustafaunal.tr (MustafaUnalUs/mustafaunal). Hepsi main'e push edilince Cloudflare Pages'te yayına girer. Panel main'e doğrudan yazar: önce `git pull --rebase`.
- Asla dokunulmaz: y.mustafaunal.tr, silent-flower-f5cb Worker, D1, R2, y-mustafaunal-sistem reposu, Zero Trust'taki "y" uygulaması, GitHub "gece yedeği" token'ı. Worker ya da veritabanı silinmez; eski Worker autumn-wood-87ce yalnız sahibin onayıyla (Aralık ortası) silinir.
- Gerçek e-posta commit'e yazılmaz (noreply kullanılır). Sahipten sohbette gizli anahtar istenmez.
- Gönül Dostu, US'lu Dimağ ve GAMEKS taslağı yayımlanmaz. "Kapattık" (2014) görseli kullanılmaz. Messenger mesajları okunmaz.
- "Eski Denizli: Denizli'nin Ortak Hafızası" kitabı PDF olarak yayımlanmaz; sitede yalnız tanıtım var. Kitap ücretsiz dağıtılacak, satılmayacak.
- Resmi belgelere ve özel koleksiyon/aile albümlerine filigran basılmaz (data/filigransiz.json).
- Denizli Vak'ası (1920) gibi tartışmalı konulara girilmez. Ailemi bul / aile odaklı içerik istenmez; site şehre odaklı.
- Bilgi uydurulmaz: bilinmeyen yer, yıl ya da kişi için "bilen yazsın" denir.
- Tasarımda abartı istenmez: sade, nostaljik, yapay durmayan.

## Durum (2 Aralık 2026)
- Bütün fotoğrafların açıklaması yazıldı; bütün albümlerin tanıtım yazısı var.
- Ana sayfada her açılışta rastgele bir albüm ("49 albümden biri").
- Bekleyenler: Atatürk dosyasının eksik sayfaları (sahip gönderecek), kitabın matbaa sırt kalınlığı, 3 başlıksız YouTube videosu (sitede yok, başlık bekleniyor), YouTube'a yüklenmemiş 35 video, aylık Facebook Insights ile yeni katkıcı adları, elektrik bültenindeki 8 gazete kupürü (sahip karar vermedi).
