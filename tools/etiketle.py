#!/usr/bin/env python3
"""Açıklaması olmayan fotoğraflara arama etiketi önerir (CLIP, ONNX; çevrimdışı çalışır).
Etiketler yalnız görünene dairdir (kartpostal, okul, cami, kalabalık…); isim ya da yıl uydurmaz.
Kullanım: <venv>/bin/python tools/etiketle.py <clip-model-klasörü>   →  data/etiketler.json"""
import json, sys
from pathlib import Path
import numpy as np, onnxruntime as ort
from PIL import Image
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
M = Path(sys.argv[1])
ETIKET = {  # Türkçe etiket: İngilizce tarif (CLIP İngilizce anlar)
    "kartpostal": "an old printed postcard of a town", "belge": "an old handwritten or printed document", "gazete": "an old newspaper page",
    "gravür": "an old engraving drawing", "harita": "an old map", "portre": "a portrait photo of one person",
    "toplu fotoğraf": "a group photo of many people posing", "sınıf fotoğrafı": "a school class photo with pupils and a teacher",
    "düğün": "a wedding photo with bride and groom", "tören": "a ceremony or parade with flags and crowd", "asker": "soldiers in military uniform",
    "sokak": "an old town street with buildings", "çarşı": "a market street with shops", "cami": "a mosque with a minaret",
    "okul binası": "a large school building", "resmi bina": "a large official government building", "eski ev": "an old traditional house",
    "şehir manzarası": "a panoramic view over a town", "havadan görünüm": "an aerial view of a town from above",
    "Pamukkale travertenleri": "white travertine terraces with pools at Pamukkale", "antik kent": "ancient ruins with stone columns",
    "tren": "a train or railway station", "otomobil": "an old car", "otobüs": "an old bus or truck", "at arabası": "a horse drawn cart",
    "futbol": "a football team", "çocuklar": "children", "piknik": "people having a picnic outdoors in nature", "köy": "a rural village",
    "tarım": "farmers working in the fields", "kar": "snow covered scene", "havuz": "people at a swimming pool", "park": "a park with trees and benches",
    "saat kulesi": "a clock tower", "köprü": "a bridge over a river", "dağ": "mountains landscape", "kalabalık": "a large crowd of people",
    "esnaf": "a shopkeeper in his shop", "kadınlar": "women posing together", "aile": "a family photo with parents and children",
}
tok = Tokenizer.from_file(str(M / "tokenizer.json")); tok.enable_padding(length=77, pad_id=49407); tok.enable_truncation(77)
tx = ort.InferenceSession(str(M / "text_model_quantized.onnx")); vi = ort.InferenceSession(str(M / "vision_model_quantized.onnx"))
def norm(x): return x / np.linalg.norm(x, axis=-1, keepdims=True)
enc = tok.encode_batch(["a photo of " + v if not v.startswith(("an old", "a ")) else v for v in ETIKET.values()])
ids = np.array([e.ids for e in enc], dtype=np.int64); am = np.array([e.attention_mask for e in enc], dtype=np.int64)
tin = {i.name: (ids if "input" in i.name else am) for i in tx.get_inputs()}
T = norm(tx.run(None, tin)[0 if tx.get_outputs()[0].name.endswith("embeds") else 0])
MEAN, STD = np.array([0.4815, 0.4578, 0.4082]), np.array([0.2686, 0.2613, 0.2758])
def goruntu(p):
    im = Image.open(p).convert("RGB"); w, h = im.size; s = 224 / min(w, h)
    im = im.resize((max(224, round(w * s)), max(224, round(h * s))), Image.BICUBIC); w, h = im.size
    im = im.crop(((w - 224) // 2, (h - 224) // 2, (w - 224) // 2 + 224, (h - 224) // 2 + 224))
    a = (np.asarray(im, dtype=np.float32) / 255 - MEAN) / STD
    return a.transpose(2, 0, 1).astype(np.float32)
def renkli(p):
    """Sepya/sarı tonlu eski baskılar renkli sayılmaz: doygun piksellerin turuncu-sarı dışında da renk taşıması gerekir."""
    a = np.asarray(Image.open(p).convert("HSV").resize((96, 96))).reshape(-1, 3).astype(int)
    doygun = a[(a[:, 1] > 60) & (a[:, 2] > 40)]
    if len(doygun) < 0.12 * len(a): return False
    sepya = (doygun[:, 0] >= 8) & (doygun[:, 0] <= 38)
    return float((~sepya).mean()) > 0.25
spec = __import__("importlib.util").util.spec_from_file_location("b", ROOT / "build.py"); b = __import__("importlib.util").util.module_from_spec(spec)
sys.argv = ["build.py"]; spec.loader.exec_module(b)
hedef = [f for f, a in b.TEKIL if not f["a"].strip()]
adlar = list(ETIKET); out = {}
for i in range(0, len(hedef), 32):
    grup = hedef[i:i + 32]
    X = np.stack([goruntu(ROOT / "medya" / "k" / f"{f['id']}.webp") for f in grup])
    E = norm(vi.run(None, {vi.get_inputs()[0].name: X})[0])
    P = np.exp(100 * E @ T.T); P /= P.sum(1, keepdims=True)
    for f, p in zip(grup, P):
        sira = np.argsort(-p)
        et = [adlar[sira[0]]] + [adlar[j] for j in sira[1:3] if p[j] >= 0.2]
        et.append("renkli" if renkli(ROOT / "medya" / "k" / f"{f['id']}.webp") else "siyah beyaz")
        out[f["id"]] = et
    print(i + len(grup), "/", len(hedef), flush=True)
(ROOT / "data" / "etiketler.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
