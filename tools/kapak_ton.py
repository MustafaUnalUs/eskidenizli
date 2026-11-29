#!/usr/bin/env python3
"""Giriş kapak fotoğraflarının sarısını alıp hafif turkuaz ton verir.
Kullanım: python3 tools/kapak_ton.py <genis-kaynak.jpg> <2000x1250-kaynak.jpg>"""
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance

IMG = Path(__file__).resolve().parent.parent / "static" / "img"

def ton(im, guc=0.55):
    im = im.convert("RGB")
    gri = ImageOps.autocontrast(im.convert("L"), cutoff=0.5)
    # gölgeler lacivert, orta tonlar turkuaza kayık, açıklar kırık beyaz
    tk = ImageOps.colorize(gri, black=(20, 34, 48), mid=(112, 150, 148), white=(244, 247, 244), midpoint=120)
    sonuc = Image.blend(ImageEnhance.Color(im).enhance(0.25), tk, guc)
    return ImageEnhance.Contrast(sonuc).enhance(1.04)

def main():
    genis, orj = Image.open(sys.argv[1]), Image.open(sys.argv[2])
    ton(genis).save(IMG / "giris-catalcesme-g.jpg", quality=84, optimize=True, progressive=True)
    k = ton(orj.crop((0, 78, 2000, 1078)))
    k.save(IMG / "giris-catalcesme.jpg", quality=84, optimize=True, progressive=True)
    k.resize((1000, 500), Image.LANCZOS).save(IMG / "giris-catalcesme-k.jpg", quality=82, optimize=True, progressive=True)

if __name__ == "__main__":
    main()
