"""Fetch up to 3 extra freely licensed photos per spot from Wikimedia Commons."""
import json, re, time, urllib.parse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fetch_photos import get, strip, slug, BAD, STOP, API, ROOT
def candidates(q, n=20):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
         "gsrsearch": "filetype:bitmap " + q, "gsrlimit": str(n), "prop": "imageinfo",
         "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "720"}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    pages = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    words = [w for w in re.findall(r"[a-z]+", q.lower()) if w not in STOP]
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]; t = pg.get("title", "")
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 700: continue
        if BAD.search(t) or (words and not any(w in t.lower() for w in words)): continue
        md = ii.get("extmetadata") or {}
        lic = strip((md.get("LicenseShortName") or {}).get("value"))
        if not lic or "fair use" in lic.lower(): continue
        yield {"thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "title": t,
               "credit": f'{strip((md.get("Artist") or {}).get("value"))[:80] or "unknown"}, {lic}, Wikimedia Commons'}
def main():
    spots = json.loads((ROOT / "photos.json").read_text()); spots.pop("_redo", None)
    credits = json.loads((ROOT / "credits.json").read_text())
    ep = ROOT / "extras.json"; extras = json.loads(ep.read_text()) if ep.exists() else {}
    out = ROOT / "img" / "extra"; out.mkdir(parents=True, exist_ok=True)
    for name, main_c in credits.items():
        if name in extras: continue
        seen = {main_c["title"]}; got = []
        for q in spots.get(name, []):
            try:
                for c in candidates(q):
                    if c["title"] in seen: continue
                    seen.add(c["title"])
                    fn = f"{slug(name)}-{len(got)+1}.jpg"
                    try: (out / fn).write_bytes(get(c["thumb"]))
                    except Exception as e: print("dl fail", e); continue
                    got.append({"file": "img/extra/" + fn, "credit": c["credit"], "source": c["page"], "title": c["title"]})
                    time.sleep(2)
                    if len(got) >= 3: break
            except Exception as e:
                print("search fail", name, e)
            if len(got) >= 3: break
            time.sleep(2)
        extras[name] = got; print(name, len(got))
        ep.write_text(json.dumps(extras, ensure_ascii=False, indent=1))
if __name__ == "__main__":
    main()
