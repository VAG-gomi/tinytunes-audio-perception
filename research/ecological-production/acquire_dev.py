#!/usr/bin/env python3
"""Acquire ecological dev material only (60 dev + 48 reserve), FSD50K HF mirror.
HEAD-verify then GET, byte caps, licence already screened CC0/CC-BY exact.
Audio local only, never backed up. Stop on 403/429."""
import hashlib, json, pathlib, urllib.request, urllib.error
HERE = pathlib.Path(__file__).parent
OUT = HERE / "dev-audio"; OUT.mkdir(exist_ok=True)
sel = json.loads((HERE / "dev-selection.json").read_text())["clips"]
CAP_TOTAL, CAP_FILE = 250_000_000, 12_000_000
total, records, failures = 0, [], []
for r in sel:
    url = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{r['split']}/{r['clip_id']}.wav"
    dst = OUT / f"{r['clip_id']}.wav"
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "tinytunes-dev-acquire/1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            size = int(resp.headers.get("Content-Length") or 0)
            ctype = resp.headers.get("Content-Type", "")
        if size <= 0 or size > CAP_FILE or not ctype.startswith("audio/"):
            failures.append({**r, "error": f"HEAD size={size} type={ctype}"}); continue
        if total + size > CAP_TOTAL:
            failures.append({**r, "error": "byte cap"}); break
        if dst.exists() and dst.stat().st_size == size:
            body = dst.read_bytes()
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "tinytunes-dev-acquire/1"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = resp.read(CAP_FILE + 1)
            if len(body) != size:
                failures.append({**r, "error": f"size mismatch {len(body)} vs {size}"}); continue
            dst.write_bytes(body)
        total += size
        records.append({**r, "bytes": size, "sha256": hashlib.sha256(body).hexdigest(), "url": url})
        print(r["cell"], r["clip_id"], size, "total", total, flush=True)
    except urllib.error.HTTPError as e:
        failures.append({**r, "error": f"HTTP {e.code}"})
        if e.code in (403, 429):
            print("PROVIDER STOP", e.code); break
    except Exception as e:
        failures.append({**r, "error": repr(e)})
(HERE / "dev-acquisition.json").write_text(json.dumps(
    {"records": records, "failures": failures, "total_bytes": total}, indent=1) + "\n")
# attribution (local; CC-BY requires it, CC0 courtesy)
lines = ["# Ecological dev material attribution (local only)",
         "Source FSD50K via HF mirror Fhrozen/FSD50k; per-clip licence as listed.", ""]
for r in records:
    lines.append(f"- {r['clip_id']} \"{r['title']}\" by {r['uploader']} — {r['license']} — cell {r['cell']}")
(HERE / "DEV-ATTRIBUTION.md").write_text("\n".join(lines) + "\n")
print("acquired", len(records), "failures", len(failures), "bytes", total)
for f in failures: print("FAIL", f["cell"], f["clip_id"], f["error"])
