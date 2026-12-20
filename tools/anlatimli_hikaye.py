"""Eski Denizli: var olan tek sayfadan, başlık başlık 45 saniyelik Türkçe hikâye.

Meta bağlantısı yok; bu modül yalnız dosya üretir. Altyazı ve geçişler sesin
doğal süresine göre dizilir. Bir ses arızasında sessiz video üretmez.
"""
import bisect
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

W, H, FPS, SURE = 720, 1280, 24, 45
BG, WHITE, RED, INK = "#152233", "#f2eee3", "#a52a32", "#162438"


def temiz(s, uzunluk):
    s = " ".join(s.split()) if isinstance(s, str) else ""
    if len(s) > uzunluk:
        s = s[:uzunluk].rsplit(" ", 1)[0].rstrip(",;: ") + "…"
    return s


def basliklar(b):
    g = b.get("gun") if isinstance(b.get("gun"), dict) else b
    baslik = temiz(b.get("baslik"), 100)
    if not baslik:
        raise ValueError("Manşet yok")
    tarih = temiz(b.get("tarih"), 45)
    acik = temiz(b.get("alt"), 136)
    lis = [("GÜNÜN GAZETESİ", tarih or "Eski Denizli", temiz(b.get("sayi"), 45),
            f"Eski Denizli. {tarih or 'Günün gazete sayfasına göz atalım.'}"),
           ("MANŞET", baslik, acik, baslik.rstrip(" .") + ". " + (acik if acik != "Eski Denizli" else ""))]
    dil = g.get("denizli_agzi") or {}
    if dil.get("url", "").startswith("https://") and dil.get("kaynak") and dil.get("kelime") and dil.get("anlam"):
        kelime, anlam, yore = (temiz(dil.get(s), 65) for s in ("kelime", "anlam", "yore"))
        lis.append(("DENİZLİ AĞZINDAN", kelime, anlam + (f" ({yore})" if yore else ""),
                    f"Denizli ağzından: {kelime}. {anlam}."))
    tk = g.get("tarihte_bugun") or {}
    if tk.get("baslik") and tk.get("metin"):
        metin = temiz(tk.get("metin"), 115)
        # Pazartesi gibi her yeni konu manuel metin gerektirmesin; ancak
        # kesilmiş haber cümlesini seslendirmeden önce başlıkla yetin.
        tb = temiz(tk["baslik"], 90)
        lis.append(("TARİHTE BUGÜN", tb, metin, f"Tarihte bugün, {tb}."))
    dogru = g.get("sag_haber") or {}
    if dogru.get("baslik") and dogru.get("kaynak") and dogru.get("url","").startswith("https://"):
        haber = temiz(dogru["baslik"], 95)
        lis.append(("GÜNCEL HABER", haber, temiz(dogru.get("kaynak"), 55), f"Denizli’den güncel haber. {haber}."))
    lis.append(("SAYFANIN TAMAMI", "EskiDenizli.com", "Bugünün manşeti ve geçmiş sayılar", "Bugünün manşeti ve geçmiş sayılar, Eski Denizli nokta kom."))
    return lis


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
    import wave
    import numpy as np
    from supertonic import TTS
    bot = TTS(model_dir=model_dir, intra_op_num_threads=3, inter_op_num_threads=1)
    ses_stili = bot.get_voice_style("M5")
    sayfa=Image.open(sayfa_yolu).convert("RGB")
    if sayfa.size!=(1080,1680):
        raise ValueError("Yanlış gazete ölçüsü")
    sahneler = basliklar(bilgi)
    R = 44100
    from math import gcd
    from scipy.signal import resample_poly
    def ses(metin):
        # Yazıda normal imla korunur; uzun a için yalnız ses girdisi değişir.
        metin = re.sub(r"(?i)hatıra", lambda m: "Hâtıra" if m[0][0].isupper() else "hâtıra", metin)
        metin = metin.replace("Çâmeli","Çameli")
        a,d = bot.synthesize(metin,ses_stili,total_steps=20,speed=1.04,lang="tr")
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
    if sum(len(t)/R+1.0 for t in tracks)>43:
        del tracks[2:-1]
        sahneler=sahneler[:2]+sahneler[-1:]
    if sum(len(t)/R+1.0 for t in tracks)>43:
        raise ValueError("Anlatım 45 saniyeye doğal hızda sığmıyor")
    temel=[max(5.0,len(t)/R+1.02) for t in tracks]
    if sum(temel)>SURE:
        temel=[len(t)/R+1.0 for t in tracks]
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
        g=bilgi.get("gun") if isinstance(bilgi.get("gun"),dict) else bilgi
        alan=g.get("odak",{})
        dim=Image.blend(sayfa,ImageOps.grayscale(sayfa).convert("RGB"),.85)
        dim=Image.blend(dim,Image.new("RGB",sayfa.size,"#434650"),.37)
        bag={"MANŞET":"manset","DENİZLİ AĞZINDAN":"agiz","TARİHTE BUGÜN":"tarih","GÜNCEL HABER":"guncel"}
        sabitler=[]
        for i,((a,b),t,card) in enumerate(zip(frames,tracks,sahneler)):
            ix=round((a/FPS+.43)*R)
            if ix+len(t)>round((b/FPS)*R):
                raise ValueError("Anlatım sahne süresini aşıyor")
            voice[ix:ix+len(t)]=t
            sabitler.append(_plan(sayfa, alan.get(bag.get(card[0])), dim))
        with wave.open(str(d/"voice.wav"),"wb") as wav:
            wav.setparams((1,2,R,0,"NONE","not compressed"))
            wav.writeframes(np.int16(voice*32767).tobytes())
        bas=[a for a,_ in frames]
        proc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
                               "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(d/"voice.wav"),
                               "-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
                               "-t",str(SURE),"-c:a","aac","-b:a","112k","-movflags","+faststart",
                               str(cikti)],stdin=subprocess.PIPE)
        try:
            key=None
            raw=b""
            for frame in range(SURE*FPS):
                # Glide begins before the new voice cue.
                at=min(frame+round(.32*FPS),SURE*FPS-1)
                i=bisect.bisect_right(bas,at)-1
                p=min(1.,(at-bas[i])/(.75*FPS)) if i else 1.
                key2=(i,at//2 if p<1 else -1)
                if key2!=key:
                    key=key2
                    raw=_kamera(sabitler,i,p*p*(3-2*p)).tobytes()
                proc.stdin.write(raw)
            proc.stdin.close()
            if proc.wait(timeout=30):
                raise RuntimeError("Video üretilemedi")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    return cikti
