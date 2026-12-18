# Acquisition route probe — HEAD only (texture manifest v6)

Date: 2026-12-17. Manifest `938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8`
(verified by sha256 of `MANIFEST.json`). Scope given: approved acquisition
810 initial clips (738 capped + 48 controls + 24 burned-missing), byte cap
10,605,168,000 B, per-file HEAD max 10,584,000 B. This probe: **HEAD requests
only, no GET, no download, no whole archive.** No provider returned 403/429,
so no provider stop was triggered. Few samples only (table below).

## Verdict first

- **FSD50K via HF mirror: route established** (incl. 6 of the 24 burned-missing).
- **BSD pad (44 BSD35k-CS + 4 BSD10k of the capped 66) and the other 18
  burned-missing: NO route is established under the manifest wording as
  written.** Every candidate route needs an owner ruling / amended wording
  before any GET, because each either (a) cannot be constructed from local
  metadata, (b) delivers a different rendition than the metadata counts
  assume, or (c) fails the literal HEAD-verify rule. Details §3–§5.
- Literal HEAD-verify mismatch: `counts-v6.json` route says content-type
  `audio/octet-stream`; observed types are `audio/wave` (HF final),
  `audio/mpeg`/`audio/ogg` (Freesound preview), `application/octet-stream`
  (Zenodo zip). `MANIFEST.json` itself only says
  "(200/https/content-length/content-type)". If the counts-file string is
  enforced literally, every per-file route FAILs HEAD-verify. Needs ruling:
  accept `audio/*` (recommended reading) or amend.

## 1. Manifest wording that governs routes

`pool.acquisition_scope_route_X6` (verbatim, abridged): "HEAD-verify every
initial/control/burned URL before any GET (200/https/content-length/
content-type), order scarcest-first, FSD50K per-file HF mirror + BSD pad
per-ID never whole archive, direct block/HEAD fail/byte-cap hit/partial =
STOP-incomplete no freeze no retry under this hash".

What it does **not** pin: which rendition "per-ID" means for BSD pad
(BSD cropped WAV vs Freesound preview vs Freesound original), how the
per-ID URL is obtained, any route at all for the 18 burned-missing not in
FSD50K, or any metadata GET (API/page) before the audio HEAD. The manifest's
own `authorization_boundary` still says design-review only / pool download
not authorized; this probe takes the owner's later acquisition approval as
given by the tasking, but the route gaps below are inside that approval's
wording, not cured by it.

## 2. HEAD probe results (exact)

All requests `HEAD`, redirects not followed except where stated.

| # | URL | Status | Content-Length | Content-Type | Notes |
|---|---|---:|---:|---|---|
| 1 | `https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/dev/146033.wav` (burned, dev) | 302 | 1091 | text/plain | `X-Linked-Size: 1102578`, Location = signed `us.aws.cdn.hf.co` URL, `Accept-Ranges: bytes` |
| 2 | same, followed (HEAD) | 200 | 1102578 | audio/wave | final host `us.aws.cdn.hf.co`, ranges bytes |
| 3 | `https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/eval/82538.wav` (burned, eval) | 302 | 1085 | text/plain | `X-Linked-Size: 129386` |
| 4 | `https://zenodo.org/records/19187100/files/audio.zip?download=1` (BSD35k-CS) | 200 | 35091942026 | application/octet-stream | ETag `"md5:d47968c99ad4e93a081f380b2d273acd"`, no `Accept-Ranges` |
| 5 | `https://zenodo.org/api/records/19187100/files/audio.zip/content` | 200 | 35091942026 | application/octet-stream | same object via API path |
| 6 | `https://zenodo.org/records/17233905/files/audio.zip?download=1` (BSD10k) | 200 | 7899576911 | application/octet-stream | ETag `"md5:4ddf08edfeb65b1e59b2d07fdea415ea"`, no `Accept-Ranges` |
| 7 | #4 and #6 with `Range: bytes=-22` on HEAD | 200 | full zip length | application/octet-stream | Range **ignored on HEAD**, no `Content-Range`. GET-range support NOT established by this probe (HEAD-only bound) |
| 8 | `https://cdn.freesound.org/previews/371/371222_2758720-hq.mp3` (known example from Freesound API docs/search) | 200 | 23136011 | audio/mpeg | ranges bytes; length > per-file cap (long original) |
| 9 | `https://cdn.freesound.org/previews/371/371222_2758720-hq.ogg` | 200 | 21429676 | audio/ogg | ranges bytes |
| 10 | `https://cdn.freesound.org/previews/813/813599_9900733-hq.mp3` (capped BSD35k pad clip 813599, uploader `deleted_user_9900733` — numeric user id visible in username) | 200 | 1140256 | audio/mpeg | ranges bytes |
| 11 | `https://cdn.freesound.org/previews/813/813599_9900733-hq.ogg` | 200 | 1163800 | audio/ogg | ranges bytes |
| 12 | `https://freesound.org/apiv2/sounds/23222/` (burned, no token) | 401 | 58 | application/json | API token required |
| 13 | `https://freesound.org/apiv2/sounds/23222/download/` (no auth) | 401 | 58 | application/json | original download needs OAuth2 (docs) |
| 14 | `https://freesound.org/s/23222/` | 302 | 0 | text/html | Location `/people/Erdie/sounds/23222/` |
| 15 | `https://freesound.org/s/827940/` (capped BSD35k pad) | 302 | 0 | text/html | Location `/people/AudioPapkin/sounds/827940/` (matches local metadata uploader) |
| 16 | `https://freesound.org/s/270720/` (capped BSD10k pad) | 302 | 0 | text/html | Location `/people/bcnlab/sounds/270720/` (matches local metadata) |
| 17 | `https://raw.githubusercontent.com/karolpiczak/ESC-50/master/meta/esc50.csv` | 200 | 93742 | text/plain | ranges bytes; mapping file exists per-file (not fetched) |

## 3. Exact URL templates

### FSD50K (7 strata + 18 pad + 6 burned) — ESTABLISHED
```
https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{dev|eval}/{freesound_id}.wav
```
302 → signed CDN → 200 `audio/wave`, length = `X-Linked-Size` on the 302.
Split (dev/eval) is known from local FSD50K metadata. HEAD-verify must
follow the redirect (or accept 302 + X-Linked-Size); manifest says "200",
so follow-redirect HEAD is the compliant reading — ruling worth recording.

Burned-missing in FSD50K (6): dev `146033, 179866, 209833, 221568, 84705`;
eval `82538`. Not in FSD50K (18): `117116, 119647, 121909, 145382, 165791,
170338, 172649, 197454, 198278, 198891, 244933, 250869, 23222, 30344,
39835, 39901, 61221, 185575` (full missing list in `counts-v6.json`
`burned_audio_local.missing_ids`; order here = that list minus the 6).

### Freesound preview (BSD pad + 18 burned candidate) — template known, NOT constructible locally
```
https://cdn.freesound.org/previews/{floor(id/1000)}/{id}_{numeric_user_id}-hq.mp3   (~128 kbps)
https://cdn.freesound.org/previews/{floor(id/1000)}/{id}_{numeric_user_id}-hq.ogg   (~192 kbps)
```
(`-lq.mp3` ~64 kbps / `-lq.ogg` ~80 kbps also exist.) Verified live at
#8–#11. Blocker: **numeric user id is in neither BSD metadata CSV**
(columns: sound_id, class, uploader username, license, title, tags,
[description]) **nor FSD50K metadata**. Only exception: `deleted_user_<n>`
usernames embed it (3 capped pad clips: 813599, 813606, 813601, all
`deleted_user_9900733`). Username alone does not determine it, and HEAD on
the sound page (#14–#16) returns only the username redirect — the preview
URL lives in the page body (GET) or the API response.

Lawful ways to obtain preview URLs, per Freesound API docs
(freesound.org/docs/api/overview.html, resources_apiv2.html): Sound Instance
resource returns `previews` dict; previews need no OAuth2, but the API
itself needs a token (`401` observed #12; token = Freesound account + API
application, API terms non-commercial). Original file:
`GET https://freesound.org/apiv2/sounds/{id}/download/` requires OAuth2
(`401` observed #13). Page-HTML scraping would also expose preview URLs
but is not the documented route and is not pinned in the manifest.

**Rendition mismatch (material):** preview/original = the full Freesound
upload, any duration. BSD metadata counts assume BSD's standardized
rendition: cropped ≤30 s, mono 44.1 kHz/16-bit WAV. Example #10: capped pad
clip 813599 preview is 1,140,256 B MP3 ≈ 71 s at ~128 kbps — it would fail
the 2–30 s duration screen that the BSD crop passes by construction. Pad
has **zero reserve** (66 capped, cap2-selectable 48, minima 41): preview-
route duration attrition is unbounded from local metadata (no duration
field) and can plausibly breach minima → STOP. Lossy MP3/OGG + possible
stereo also differ from every other stratum's WAV rendition. So preview
route ≠ the pool that was counted; adopting it is a design change, not a
route detail.

### Zenodo BSD audio.zip range extraction — exact BSD rendition, wording conflict
```
https://zenodo.org/records/19187100/files/audio.zip?download=1   (BSD35k-CS, 35,091,942,026 B, md5 d47968c9…)
https://zenodo.org/records/17233905/files/audio.zip?download=1   (BSD10k,    7,899,576,911 B, md5 4ddf08ed…)
```
(Concept-record pages 19187099 / 17233904 also exist; version records above
are the ones matching local metadata md5s.) Inside, per dataset README,
audio members are named `{sound_id}.wav` in an `audio` folder (exact member
path prefix inside the zip is NOT established without reading the central
directory). A range route would be: GET tail (EOCD) → GET central directory
(~33,829 / ~10,309 entries, order MBs) → per-ID GET of each member's local
header + compressed data only. That fetches per-ID bytes only — never the
whole archive — and yields exactly the counted BSD rendition. But:
(1) HEAD on the zip returns content-length 35.1 GB / 7.9 GB, far over the
per-file HEAD max 10,584,000 B — literal HEAD-verify FAILs before any GET;
(2) manifest says "never whole archive" without pinning range/CD reads, CD
byte accounting against the 10.61 GB cap, or member-path discovery;
(3) Range support on GET is **not established** by this HEAD-only probe
(HEAD+Range ignored, #7; no `Accept-Ranges` advertised). Public write-ups
suggest Zenodo serves 206 on GET, but that is not evidence here.
This is the only route that preserves the counted pool; it needs explicit
owner wording permitting range central-directory + per-member extraction
and exempting/redefining HEAD-verify for the archive object (e.g. verify
record md5/size + per-member compressed size from CD ≤ cap).

### ESC-50 per-file (18 burned candidate) — exists, not in manifest, licence/rendition issues
ESC-50 audio files are per-file in GitHub:
```
https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{fold}-{freesound_id}-{take}-{target}.wav
```
Filename mapping needs `meta/esc50.csv` (HEAD 200, 93,742 B, #17; not
fetched — GET not authorized in this probe). Rendition = 5 s ESC excerpt
(44.1 kHz mono WAV), which is arguably the actually-burned material, unlike
a full Freesound original/preview. But: route is nowhere in the manifest;
ESC-50 as distributed is CC BY-NC 3.0 (ESC-10 subset CC BY) while manifest
pool licence is CC0/CC-BY only (burned controls are not pool, but the
manifest does not carve this out); and the 6 FSD50K-routed burned clips
would then be a different rendition (FSD crop) than the 18 (ESC excerpt) —
rendition inconsistency inside the burned set either way unless ruled.

## 4. What the manifest wording permits today

- Permitted as written: FSD50K per-file HF GETs after HEAD-verify
  (with the 302→200 and `audio/wave` readings above). That covers
  7 strata capped clips, 18 FSD50K pad clips, 6 burned-missing, and any
  FSD50K-sourced controls.
- Not permitted / not established as written: BSD pad 48, pad controls
  sourced from BSD, burned-missing 18. Any GET for these under a route
  invented at acquisition time would breach "direct block/HEAD fail …
  STOP-incomplete no freeze no retry under this hash" — the correct
  manifest-consistent outcome if acquisition starts scarcest-first (pad
  first) is STOP at pad until ruled. **Do not start GETs and discover this
  mid-acquisition; partial = quarantined, no retry under this hash.**

## 5. Rulings needed (owner, before any non-FSD GET)

1. **BSD pad route**: (a) Zenodo range-CD per-member extraction (preserves
   counted pool; amend HEAD-verify + byte accounting for CD/member ranges;
   first a bounded GET-range test would still be needed to establish 206),
   or (b) Freesound preview via API token (owner creates account/API key;
   accept full-duration lossy rendition + duration attrition on a
   zero-reserve stratum — likely re-count/STOP), or (c) Freesound original
   via OAuth2 (same attrition, plus account), or (d) page scrape for
   preview URLs (undocumented route, same attrition as b).
2. **Burned-missing 18 route + rendition**: Freesound preview/original
   (full upload) vs ESC-50 excerpt per-file (5 s, CC BY-NC as distributed)
   vs Zenodo BSD member if present in BSD sets (not checked — IDs predate
   BSD35k-CS upload window; BSD10k overlap unknown from this probe).
   Also rule rendition consistency vs the 6 FSD50K-routed burned clips.
3. **HEAD-verify literalism**: accept 302→200 follow and `audio/*`
   content-types, or amend counts-file `audio/octet-stream` string.
4. **Metadata GETs**: if API/page route chosen, pin allowed metadata
   requests (token handling, per-ID API GET count) — currently unpinned;
   API token/OAuth credentials are owner-supplied, never in repo/report.

## 6. Bounds of this probe

HEAD only: no body was fetched, so page/API payload contents, ZIP central
directory/member paths, GET Range (206) behaviour, and preview durations
(except bitrate-estimated #10) are NOT ESTABLISHED. Samples: 2 HF, 2 Zenodo
objects (+range-HEAD, +API path), 4 CDN previews, 2 API, 3 pages, 1 ESC
meta. No 403/429 encountered; prior-session Freesound 403 / Openverse 429
were not retried beyond the single HEADs above (Openverse not touched).
Licence note: capped pad clips are CC0/CC-BY per local metadata, so
per-clip use with attribution is licensed; the blockers are route/rendition/
wording, not clip licence.
