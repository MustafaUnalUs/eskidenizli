#!/usr/bin/env python3
"""Eski Denizli YouTube kanalındaki bütün videoları (kimlik + başlık) listeler.

Kullanım: python3 tools/yt_kanal.py  →  stdout'a JSON: [[video_id, başlık], ...]
YouTube sayfasını okur, "devamını yükle" isteklerini (youtubei/browse) izleyerek hepsini toplar.
"""
import json, re, sys, urllib.request

KANAL = "https://www.youtube.com/@eskidenizli/videos"
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "tr"}


def getir(url, veri=None):
    req = urllib.request.Request(url, data=json.dumps(veri).encode() if veri else None,
                                 headers=dict(UA, **({"Content-Type": "application/json"} if veri else {})))
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")


def topla(o, out, dev):
    if isinstance(o, dict):
        if "lockupViewModel" in o:
            l = o["lockupViewModel"]
            s = json.dumps(l, ensure_ascii=False)
            t = re.search(r'"title":\{"content":"((?:[^"\\]|\\.)*)"', s)
            out.append([l.get("contentId"), json.loads('"' + t.group(1) + '"') if t else ""])
        if "richGridMedia" in o or "videoRenderer" in o:
            v = o.get("videoRenderer") or o["richGridMedia"]
            out.append([v.get("videoId"), "".join(r.get("text", "") for r in v.get("title", {}).get("runs", []))])
        if "continuationCommand" in o:
            dev.append(o["continuationCommand"]["token"])
        for v in o.values():
            topla(v, out, dev)
    elif isinstance(o, list):
        for v in o:
            topla(v, out, dev)


def main():
    t = getir(KANAL)
    d = json.loads(re.search(r"var ytInitialData = (\{.*?\});</script>", t, re.S).group(1))
    surum = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', t).group(1)
    out, dev = [], []
    topla(d, out, dev)
    gorulen = set()
    while dev:
        tok = dev.pop()
        if tok in gorulen:
            continue
        gorulen.add(tok)
        r = json.loads(getir("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                             {"context": {"client": {"clientName": "WEB", "clientVersion": surum, "hl": "tr"}}, "continuation": tok}))
        topla(r, out, dev)
    tekil = list({k: v for k, v in out if k}.items())
    json.dump(tekil, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
