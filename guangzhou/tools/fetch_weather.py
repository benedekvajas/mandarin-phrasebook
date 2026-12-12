"""Forecast for Guangzhou and Shenzhen from Open-Meteo (free, no key) into weather.json: daily summary + hourly detail for the trip days."""
import json, urllib.request, datetime
UA = {"User-Agent": "gz-guide-weather/1.1 (https://github.com/benedekvajas/mandarin-phrasebook)"}
DAYS = {"2026-12-%02d" % d for d in range(12, 20)}
H = "temperature_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m,wind_gusts_10m,uv_index,relative_humidity_2m"
D = "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max,wind_gusts_10m_max,uv_index_max,sunrise,sunset"
out = {"updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "places": {}, "hourly": {}}
for name, lat, lon in (("gz", 23.13, 113.32), ("sz", 22.54, 114.06)):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&timezone=Asia%%2FShanghai&forecast_days=10&wind_speed_unit=kmh&daily=%s&hourly=%s" % (lat, lon, D, H))
    j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())
    d = j["daily"]; h = j["hourly"]
    out["places"][name] = {t: {"code": d["weather_code"][i], "max": d["temperature_2m_max"][i], "min": d["temperature_2m_min"][i],
        "pop": d["precipitation_probability_max"][i], "mm": d["precipitation_sum"][i], "wind": d["wind_speed_10m_max"][i],
        "gust": d["wind_gusts_10m_max"][i], "uv": d["uv_index_max"][i], "rise": d["sunrise"][i][-5:], "set": d["sunset"][i][-5:]}
        for i, t in enumerate(d["time"])}
    hr = {}
    for i, t in enumerate(h["time"]):
        day, hh = t[:10], int(t[11:13])
        if day not in DAYS or hh < 7 or hh > 23: continue
        hr.setdefault(day, []).append([hh, round(h["temperature_2m"][i]), round(h["apparent_temperature"][i]), h["precipitation_probability"][i],
            h["precipitation"][i], h["weather_code"][i], round(h["wind_speed_10m"][i]), round(h["wind_gusts_10m"][i]), h["uv_index"][i], h["relative_humidity_2m"][i]])
    out["hourly"][name] = hr
json.dump(out, open("guangzhou/weather.json", "w"), separators=(",", ":"))
print(out["updated"], {k: len(v) for k, v in out["hourly"]["gz"].items()})
