#!/usr/bin/env python3
"""Acquire enlarged ecological dev material (180 dev + 36 reserve).
FSD50K HF mirror, HEAD-verify then GET new clips (8 workers), reuse
existing verified files. Licence already screened CC0/CC-BY exact.
Audio local only, never backed up. Stop submitting on 403/429."""
import concurrent.futures, hashlib, json, pathlib, threading
import urllib.request, urllib.error
HERE = pathlib.Path(__file__).parent
OUT = HERE / "dev-audio"; OUT.mkdir(exist_ok=True)
sel = json.loads((HERE / "dev-enlarged-selection.json").read_text())["clips"]
prior = {r["clip_id"]: r for r in
         json.loads((HERE / "dev-acquisition.json").read_text())["records"]}
CAP_TOTAL, CAP_FILE = 400_000_000, 12_000_000
stop = threading.Event()


def fetch(r):
    url = (f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/"
           f"clips/{r['split']}/{r['clip_id']}.wav")
    dst = OUT / f"{r['clip_id']}.wav"
    try:
        if r["clip_id"] in prior and dst.exists():
            body = dst.read_bytes()
            if (len(body) == prior[r["clip_id"]]["bytes"]
                    and hashlib.sha256(body).hexdigest()
                    == prior[r["clip_id"]]["sha256"]):
                return {**r, "bytes": len(body),
                        "sha256": prior[r["clip_id"]]["sha256"],
                        "url": url, "reused_existing": True,
                        "new_bytes": 0}
        if stop.is_set():
            return {**r, "error": "provider stop"}
        req = urllib.request.Request(
            url, method="HEAD",
            headers={"User-Agent": "tinytunes-dev-acquire/1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            size = int(resp.headers.get("Content-Length") or 0)
            ctype = resp.headers.get("Content-Type", "")
        if size <= 0 or size > CAP_FILE or not ctype.startswith("audio/"):
            return {**r, "error": f"HEAD size={size} type={ctype}"}
        if dst.exists() and dst.stat().st_size == size:
            body = dst.read_bytes()
            new_bytes = 0
        else:
            if stop.is_set():
                return {**r, "error": "provider stop"}
            req = urllib.request.Request(
                url, headers={"User-Agent": "tinytunes-dev-acquire/1"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = resp.read(CAP_FILE + 1)
            if len(body) != size:
                return {**r, "error":
                        f"size mismatch {len(body)} vs {size}"}
            dst.write_bytes(body)
            new_bytes = size
        return {**r, "bytes": size,
                "sha256": hashlib.sha256(body).hexdigest(),
                "url": url, "reused_existing": False,
                "new_bytes": new_bytes}
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            stop.set()
        return {**r, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {**r, "error": repr(e)}


results = [None] * len(sel)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(fetch, r): i for i, r in enumerate(sel)}
    done = 0
    for fut in concurrent.futures.as_completed(futs):
        i = futs[fut]
        results[i] = fut.result()
        done += 1
        r = results[i]
        print(done, "/", len(sel), r["cell"], r["tranche"], r["family"],
              r["clip_id"], r.get("bytes", r.get("error")), flush=True)

records = [r for r in results if "error" not in r]
failures = [r for r in results if "error" in r]
total = sum(r["bytes"] for r in records)
new_bytes = sum(r["new_bytes"] for r in records)
if total > CAP_TOTAL:
    raise SystemExit(f"byte cap exceeded {total} > {CAP_TOTAL}")
for r in records:
    r.pop("new_bytes", None)
(HERE / "dev-enlarged-acquisition.json").write_text(json.dumps(
    {"records": records, "failures": failures, "total_bytes": total,
     "new_bytes": new_bytes}, indent=1) + "\n")
lines = ["# Ecological enlarged dev material attribution (local only)",
         "Source FSD50K via HF mirror Fhrozen/FSD50k; per-clip licence "
         "as listed.", ""]
for r in records:
    lines.append(f"- {r['clip_id']} \"{r['title']}\" by {r['uploader']} "
                 f"— {r['license']} — cell {r['cell']} family {r['family']}")
(HERE / "DEV-ENLARGED-ATTRIBUTION.md").write_text("\n".join(lines) + "\n")
print("acquired", len(records), "failures", len(failures),
      "bytes", total, "new_bytes", new_bytes,
      "reused", sum(r["reused_existing"] for r in records))
for f in failures:
    print("FAIL", f["cell"], f["clip_id"], f["error"])
