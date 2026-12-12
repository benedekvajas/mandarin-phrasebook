"""Daily forecast for Guangzhou and Shenzhen from Open-Meteo (free, no key) into weather.json."""
import json, urllib.request, datetime
UA = {"User-Agent": "gz-guide-weather/1.0 (https://github.com/benedekvajas/mandarin-phrasebook)"}
out = {"updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "places": {}}
for name, lat, lon in (("gz", 23.13, 113.32), ("sz", 22.54, 114.06)):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&timezone=Asia%%2FShanghai&forecast_days=14"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum" % (lat, lon))
    d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())["daily"]
    out["places"][name] = {t: {"code": d["weather_code"][i], "max": d["temperature_2m_max"][i], "min": d["temperature_2m_min"][i],
                              "pop": d["precipitation_probability_max"][i], "mm": d["precipitation_sum"][i]} for i, t in enumerate(d["time"])}
json.dump(out, open("guangzhou/weather.json", "w"), indent=1)
print(out["places"]["gz"])
