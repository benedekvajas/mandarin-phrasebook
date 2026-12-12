"""Fetch a small fixed set of basemap tiles (OpenStreetMap standard tiles) for the
Guangzhou guide's offline location maps. Low volume, one-off, with attribution on the page."""
import json, math, os, time, io, urllib.request
from PIL import Image
REGIONS = json.load(open("guangzhou/tiles_regions.json"))
UA = "mandarin-phrasebook-guide/1.0 (+https://github.com/benedekvajas/mandarin-phrasebook)"
def tx(lon, z): return int((lon + 180) / 360 * 2**z)
def ty(lat, z):
    r = math.radians(lat); return int((1 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2 * 2**z)
out = "guangzhou/tiles"; idx = {}
for reg in REGIONS:
    z = reg["z"]; x0, x1 = tx(reg["lon0"], z), tx(reg["lon1"], z); y0, y1 = ty(reg["lat1"], z), ty(reg["lat0"], z)
    idx[reg["name"]] = {"z": z, "x0": x0, "x1": x1, "y0": y0, "y1": y1}
    os.makedirs(f"{out}/{z}", exist_ok=True)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = f"{out}/{z}/{x}_{y}.jpg"
            if os.path.exists(p): continue
            url = f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"
            for attempt in range(4):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read(); break
                except Exception as e:
                    print("retry", url, e); time.sleep(5 * (attempt + 1))
            else:
                continue
            im = Image.open(io.BytesIO(data)).convert("RGB")
            if im.size[0] < 256: continue
            im.save(p, "JPEG", quality=72, optimize=True)
            time.sleep(0.5)
json.dump(idx, open("guangzhou/tiles.json", "w"), indent=1)
print(idx)
