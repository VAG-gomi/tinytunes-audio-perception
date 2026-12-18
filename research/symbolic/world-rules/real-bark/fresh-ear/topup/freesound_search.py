#!/usr/bin/env python3
"""M1 top-up discovery: Freesound public search pages (declared route,
preview-codec surface). Low volume, 1 req/s. Licence filtered to CC0/CC-BY
in query; per-sound page verified later before admission."""
import urllib.request, urllib.parse, re, json, time, pathlib, html
OUT = pathlib.Path(__file__).parent
UA = {"User-Agent": "Mozilla/5.0 (TinyTunes ear top-up research; local private use)"}
QUERIES = {
 "echo": ["dog bark echo", "dog barking reverb", "dog bark hall echo"],
 "imitation": ["imitating dog bark", "human dog bark imitation", "man barking like a dog", "voice imitation dog"],
}
def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")
results = {}
for stratum, qs in QUERIES.items():
    seen = {}
    for q in qs:
        for lic in ['"Creative Commons 0"', '"Attribution"']:
            f = f'license:{lic} duration:[1 TO 8]'
            url = "https://freesound.org/search/?" + urllib.parse.urlencode({"q": q, "f": f})
            try:
                page = fetch(url)
            except Exception as e:
                print(stratum, q, lic, "ERR", e); time.sleep(1); continue
            # sound links: /people/<user>/sounds/<id>/ with title text
            for m in re.finditer(r'href="/people/([^/"]+)/sounds/(\d+)/"[^>]*>(.*?)</a>', page, re.S):
                user, sid, title = m.group(1), m.group(2), re.sub(r"<[^>]+>", "", m.group(3)).strip()
                if sid not in seen and title:
                    seen[sid] = {"id": sid, "uploader": html.unescape(user),
                                 "title": html.unescape(title), "query": q, "license_filter": lic}
            print(stratum, q, lic, "cumulative", len(seen))
            time.sleep(1)
    results[stratum] = list(seen.values())
    for r in results[stratum]:
        print(stratum, r["id"], r["uploader"], r["license_filter"], r["title"][:80])
(OUT / "freesound-candidates.json").write_text(json.dumps(results, indent=1))
print({k: len(v) for k, v in results.items()})
