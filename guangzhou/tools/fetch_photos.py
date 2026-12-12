"""Fetch one freely licensed photo per spot from Wikimedia Commons."""
import json, re, sys, time, urllib.parse, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = {"User-Agent": "gz-guide-photo-fetch/1.0 (GitHub Actions; static travel page)"}
API = "https://commons.wikimedia.org/w/api.php"
def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()
def slug(s):
    return re.sub(r"-+$", "", re.sub(r"[^a-z0-9]+", "-", s.lower()))
def strip(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h or "")).strip()
def search(q):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
         "gsrsearch": "filetype:bitmap " + q, "gsrlimit": "12", "prop": "imageinfo",
         "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "960"}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    pages = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 900 or ii.get("width", 0) < ii.get("height", 0):
            continue
        md = ii.get("extmetadata") or {}
        lic = strip((md.get("LicenseShortName") or {}).get("value"))
        if not lic or "fair use" in lic.lower():
            continue
        return {"thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                "artist": strip((md.get("Artist") or {}).get("value"))[:80] or "unknown", "license": lic,
                "title": pg.get("title")}
    return None
def main():
    spots = json.loads((ROOT / "photos.json").read_text())
    out = ROOT / "img"; out.mkdir(exist_ok=True)
    credits = {}
    for name, queries in spots.items():
        hit = None
        for q in queries:
            try:
                hit = search(q)
            except Exception as e:
                print("search failed", name, q, e)
            if hit: break
            time.sleep(0.5)
        if not hit:
            print("no photo", name); continue
        fn = slug(name) + ".jpg"
        try:
            (out / fn).write_bytes(get(hit["thumb"]))
        except Exception as e:
            print("download failed", name, e); continue
        credits[name] = {"file": "img/" + fn, "credit": f'{hit["artist"]}, {hit["license"]}, Wikimedia Commons', "source": hit["page"], "title": hit["title"]}
        print("ok", name, hit["title"])
        time.sleep(0.5)
    (ROOT / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1))
if __name__ == "__main__":
    main()
