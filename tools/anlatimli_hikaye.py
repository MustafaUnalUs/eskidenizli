"""Eski Denizli: var olan tek sayfadan, başlık başlık 45 saniyelik Türkçe hikâye.

Meta bağlantısı yok; bu modül yalnız dosya üretir. Altyazı ve geçişler sesin
doğal süresine göre dizilir. Bir ses arızasında sessiz video üretmez.
"""
import bisect
import base64
import hashlib
import re
import os
from datetime import date
from urllib.parse import urlparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS, SURE = 720, 1280, 24, 45
BG, WHITE, RED, INK = "#152233", "#f2eee3", "#a52a32", "#162438"


def temiz(s, uzunluk):
    s = " ".join(s.split()) if isinstance(s, str) else ""
    if len(s) > uzunluk:
        s = s[:uzunluk].rsplit(" ", 1)[0].rstrip(",;: ") + "…"
    return s


AYLAR = ("Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık")
GUNLER = ("Pazartesi","Salı","Çarşamba","Perşembe","Cuma","Cumartesi","Pazar")
def _say(n):
    if n==0:return "sıfır"
    birlik=("","bir","iki","üç","dört","beş","altı","yedi","sekiz","dokuz")
    onluk=("","on","yirmi","otuz","kırk","elli","altmış","yetmiş","seksen","doksan")
    x,r=divmod(n,1000); y,z=divmod(r,100)
    return " ".join(v for v in ((birlik[x]+" " if x>1 else "")+"bin" if x else "",
                                (birlik[y]+" " if y>1 else "")+"yüz" if y else "",
                                onluk[z//10],birlik[z%10]) if v)

def _g(b):
    return b["gun"] if isinstance(b.get("gun"),dict) else b

def _gun(b):
    g=_g(b); raw=g.get("iso") or g.get("gun")
    d=date.fromisoformat(raw or "")
    from datetime import datetime
    from zoneinfo import ZoneInfo
    if os.environ.get("ED_HIKAYE_YAYIN")=="1" and d!=datetime.now(ZoneInfo("Europe/Istanbul")).date():
        raise ValueError("Bugünün tarihinden farklı hikâye")
    if b.get("tarih","") != f"{d.day} {AYLAR[d.month-1]} {d.year} {GUNLER[d.weekday()]}":
        raise ValueError("Görünen tarih ve kayıt tarihi uyuşmuyor")
    if not re.fullmatch(r"Yıl \d+ · Sayı [\d.]+",b.get("sayi","")):
        raise ValueError("Sayı bilgisi eksik")
    return d

def _kaynak(url):
    u=urlparse(url or "")
    return u.scheme=="https" and bool(u.hostname) and not u.username and not u.password

def _sutun(g,k):
    v=g.get(k) or {}
    if not (v.get("baslik") and v.get("kaynak") and _kaynak(v.get("url")) and
            v.get("gorsel_turu") in ("haklari_dogrulandi","ozgun_bilgi_karti")):
        raise ValueError(f"{k}: kaynak veya görsel kullanım doğrulaması eksik")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",v.get("yayina_esas_gun","")):
        raise ValueError(f"{k}: gün kanıtı yok")
    if v["yayina_esas_gun"]!=(g.get("iso") or g.get("gun")):
        raise ValueError(f"{k}: eski içerik")
    return v

def basliklar(b):
    d=_gun(b);g=_g(b)
    if g.get("hikaye_sayfa_haklari")!="dogrulandi":
        raise ValueError("Hikâye sayfasının görselleri yayın için doğrulanmadı")
    sol,sag=(_sutun(g,k) for k in ("sol_haber","sag_haber"))
    baslik=temiz(b.get("baslik"),78)
    if not baslik:raise ValueError("Manşet yok")
    tarih=f"{_say(d.day)} {AYLAR[d.month-1]}, {_say(d.year)}. {GUNLER[d.weekday()]}."
    seq=[("GİRİŞ","","",f"Eski Denizli. {tarih}"),
         ("MANŞET",baslik,"",f"Manşet. {baslik.rstrip('.')}." )]
    dil=g.get("denizli_agzi") or {}
    if not (dil.get("kelime") and dil.get("anlam") and dil.get("kaynak") and _kaynak(dil.get("url"))):
        raise ValueError("Denizli ağzı: kaynaklı kelime ve anlam eksik")
    seq.append(("DENİZLİ AĞZINDAN",dil["kelime"],"",f"Denizli ağzından. {temiz(dil['kelime'],45)}. {temiz(dil['anlam'].split(' (')[0],70)}."))
    for label,v in (("ARŞİVDEN BUGÜNE",sol),("GÜNCEL HABERLER",sag)):
        seq.append((label,v["baslik"],"",f"{('Arşivden bugüne' if label == 'ARŞİVDEN BUGÜNE' else 'Güncel haberler')}. {temiz(v.get('ses_metni') or v['baslik'],110).rstrip('.')}."))
    seq.append(("KAPANIŞ","","","Bugünün dijital manşeti ve geçmiş sayılar, Eski Denizli’nin internet sitesinde."))
    return seq

def _tarih_karti(frame,b):
    d=_gun(b)
    layer=Image.new("RGBA",(W,H),(14,24,40,137))
    dr=ImageDraw.Draw(layer)
    dr.rounded_rectangle((57,406,663,829),21,fill="#f3ecdd")
    dr.rounded_rectangle((84,442,636,451),4,fill=RED)
    def yaz(y,s,n,c=INK,bold=True):
        p="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"
        dr.text((W//2,y),s,font=ImageFont.truetype(p,n),fill=c,anchor="mm")
    tr=lambda s:s.replace("i","İ").replace("ı","I").upper()
    yaz(500,"ESKİ DENİZLİ  ·  DİJİTAL MANŞET",27,RED)
    yaz(610,f"{d.day} {tr(AYLAR[d.month-1])}",77)
    yaz(705,f"{d.year} {tr(GUNLER[d.weekday()])}",40)
    yaz(780,tr(b["sayi"]),29,INK,False)
    return Image.alpha_composite(frame.convert("RGBA"),layer).convert("RGB")

def _fon(path,r):
    import numpy as np
    packed=os.environ.get("ED_HIKAYE_FON_B64")
    if packed:
        encrypted=base64.b64decode(packed, validate=True)
        if hashlib.sha256(encrypted).hexdigest()!= "268239c834be3c5671f9d05349ec88f7238e9ce55c5b1511cfe1974243bff6f4":
            raise ValueError("Onaylı gitar özeti değişmiş")
        dat=subprocess.check_output(["ffmpeg","-v","error","-i","pipe:0","-vn","-ac","1","-ar",str(r),"-f","f32le","-"],input=encrypted)
        raw=np.frombuffer(dat,dtype="<f4")
        if raw.size < 5.9*r or raw.size > 6.2*r or np.std(raw)<.008:
            raise ValueError("Onaylı gitar özeti bozuk")
        k=round(.16*r);theta=np.linspace(0,np.pi/2,k)
        x=raw.copy()
        while x.size<r*SURE:
            x=np.r_[x[:-k],x[-k:]*np.cos(theta)+raw[:k]*np.sin(theta),raw[k:]]
        x=x[:r*SURE]
        return x*(.026/np.std(x))
    if not path or not Path(path).is_file():raise ValueError("Onaylı Çameli gitarı yerelde yok")
    dat=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-t","31","-vn","-ac","1","-ar",str(r),"-f","f32le","-"])
    raw=np.frombuffer(dat,dtype="<f4")
    if raw.size < 29.95*r:raise ValueError("Çameli fon referansı eksik")
    cuts=[(4.02,5.77),(10.99,12.35),(18.02,19.86),(24.55,25.84)]
    clips=[raw[round(a*r):round(b*r)] for a,b in cuts]
    if any(np.std(x)<.0001 or np.std(x)>.005 for x in clips):
        raise ValueError("Çameli gitarı beklenen konuşmasız örneklerle eşleşmiyor")
    k=round(.16*r);theta=np.linspace(0,np.pi/2,k)
    def join(a,b):return np.r_[a[:-k],a[-k:]*np.cos(theta)+b[:k]*np.sin(theta),b[k:]]
    loop=clips[0]
    for q in clips[1:]:loop=join(loop,q)
    x=loop.copy()
    while x.size<r*SURE:x=join(x,loop)
    x=x[:r*SURE];return x*(.026/np.std(x))

def _plan(sayfa, dikdortgen, koyu):
    full = (540.,840.,2/3)
    if not isinstance(dikdortgen,list) or len(dikdortgen)!=4:
        return full,sayfa
    x,y,u,v=dikdortgen
    if not (0<=x<u<=1080 and 0<=y<v<=1680 and u-x>20 and v-y>12):
        return full,sayfa
    # Zoom remains bounded; narrow boxes enlarge without reframing the paper into a new card.
    z=max(.77,min(1.42, (W-35)/(u-x), (H-80)/(v-y)))
    dim=Image.new("L",sayfa.size)
    ImageDraw.Draw(dim).rounded_rectangle((x,y,u,v),7,fill=255)
    return ((x+u)/2.,(y+v)/2.,z),Image.composite(sayfa,koyu,dim)


def _kamera(planlar, i, p):
    c,img=planlar[i]
    if i and p<1:
        a,bg=planlar[i-1]
        c=tuple(x+(y-x)*p for x,y in zip(a,c))
        img=Image.blend(bg,img,p)
    cx,cy,z=c
    fw,fh=W/z,H/z
    x=cx-fw/2; y=cy-fh/2
    if fw<=1080:x=min(max(x,0),1080-fw)
    if fh<=1680:y=min(max(y,0),1680-fh)
    return img.transform((W,H),Image.Transform.AFFINE,(1/z,0,x,0,1/z,y),Image.Resampling.BICUBIC,fillcolor=WHITE)



def uret(sayfa_yolu, cikti, logo_yolu, bilgi, model_dir=None):
    sahneler = basliklar(bilgi)
    R = 44100
    fon = _fon(os.environ.get('ED_HIKAYE_FON'), R)
    import wave
    import numpy as np
    from supertonic import TTS
    bot = TTS(model_dir=model_dir, intra_op_num_threads=3, inter_op_num_threads=1)
    ses_stili = bot.get_voice_style("M5")
    sayfa=Image.open(sayfa_yolu).convert("RGB")
    if sayfa.size!=(1080,1680):
        raise ValueError("Yanlış gazete ölçüsü")
    from math import gcd
    from scipy.signal import resample_poly
    def ses(metin):
        # Yazıda normal imla korunur; uzun a için yalnız ses girdisi değişir.
        metin = re.sub(r"(?i)hatıra", lambda m: "Hâtıra" if m[0][0].isupper() else "hâtıra", metin)
        metin = metin.replace("Çâmeli","Çameli")
        a,d = bot.synthesize(metin,ses_stili,total_steps=20,speed=1.06,lang="tr")
        a=a.ravel()[:round(float(d.ravel()[0])*bot.sample_rate)]
        if not len(a): raise RuntimeError("Ses boş")
        wh=np.flatnonzero(np.abs(a)>.006)
        if not len(wh): raise RuntimeError("Ses duyulmuyor")
        a=a[max(0,wh[0]-round(.09*bot.sample_rate)):wh[-1]+round(.17*bot.sample_rate)]
        g=gcd(R,bot.sample_rate)
        a=resample_poly(a,R//g,bot.sample_rate//g)
        rms=np.sqrt(np.mean(a*a))
        return np.tanh(a * min(3.,.113/max(.005,rms)))
    np.random.seed(20)
    tracks=[ses(item[3]) for item in sahneler]
    temel=[max(5.5,len(t)/R+1.05) for t in tracks]
    if sum(temel)>SURE:
        raise ValueError("Anlatım doğal hızla 45 saniyeye sığmıyor; zorunlu bölüm atlanmadı")
    fark=(SURE-sum(temel))/len(temel)
    durations=[v+fark for v in temel]
    frames=[]
    k=0.
    for d in durations:
        start=round(k*FPS); k+=d
        frames.append((start,round(k*FPS)))
    with TemporaryDirectory(prefix="ed-anlatim-") as d:
        d=Path(d)
        voice=np.zeros(R*SURE,dtype="float32")
        duck=np.ones_like(voice)
        g=bilgi.get("gun") if isinstance(bilgi.get("gun"),dict) else bilgi
        alan=g.get("odak",{})
        dim=Image.blend(sayfa,ImageOps.grayscale(sayfa).convert("RGB"),.85)
        dim=Image.blend(dim,Image.new("RGB",sayfa.size,"#434650"),.37)
        bag={"MANŞET":"manset","DENİZLİ AĞZINDAN":"agiz","TARİHTE BUGÜN":"tarih","ARŞİVDEN BUGÜNE":"arsiv","GÜNCEL HABERLER":"guncel"}
        sabitler=[]
        for i,((a,b),t,card) in enumerate(zip(frames,tracks,sahneler)):
            ix=round((a/FPS+.43)*R)
            if ix+len(t)>round((b/FPS)*R):
                raise ValueError("Anlatım sahne süresini aşıyor")
            voice[ix:ix+len(t)]=t
            bit=ix+len(t);rise=min(len(duck),bit+round(.38*R));start=max(0,ix-round(.13*R))
            duck[start:ix]=np.linspace(1,.34,ix-start)
            duck[ix:bit]=.34
            duck[bit:rise]=np.linspace(.34,1,rise-bit)
            if card[0] in ("ARŞİVDEN BUGÜNE","GÜNCEL HABERLER") and not isinstance(alan.get(bag[card[0]]),list):
                raise ValueError("İki sütunun görsel odağı doğrulanmadı")
            sabitler.append(_plan(sayfa, alan.get(bag.get(card[0])), dim))
        fon[:round(.28*R)]*=np.linspace(0,1,round(.28*R))
        fon[-round(.6*R):]*=np.linspace(1,0,round(.6*R))
        voice=np.clip(voice+fon*duck,-.975,.975)
        with wave.open(str(d/"voice.wav"),"wb") as wav:
            wav.setparams((1,2,R,0,"NONE","not compressed"))
            wav.writeframes(np.int16(voice*32767).tobytes())
        bas=[a for a,_ in frames]
        proc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
                               "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(d/"voice.wav"),
                               "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
                               "-t",str(SURE),"-af","pan=stereo|c0=c0|c1=c0,acompressor=threshold=0.13:ratio=3:attack=8:release=120:makeup=1.35,loudnorm=I=-10:TP=-1.5:LRA=5","-ar","48000","-ac","2","-c:a","aac","-b:a","192k","-movflags","+faststart",
                               str(cikti)],stdin=subprocess.PIPE)
        try:
            key=None
            raw=b""
            for frame in range(SURE*FPS):
                # Glide begins before the new voice cue.
                at=min(frame+round(.32*FPS),SURE*FPS-1)
                i=bisect.bisect_right(bas,at)-1
                p=min(1.,(at-bas[i])/(.75*FPS)) if i else 1.
                kart=frame<round(5.1*FPS)
                key2=(i,at//2 if p<1 else -1,kart)
                if key2!=key:
                    key=key2
                    img=_kamera(sabitler,i,p*p*(3-2*p))
                    raw=(_tarih_karti(img,bilgi) if kart else img).tobytes()
                proc.stdin.write(raw)
            proc.stdin.close()
            if proc.wait(timeout=30):
                raise RuntimeError("Video üretilemedi")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    return cikti

