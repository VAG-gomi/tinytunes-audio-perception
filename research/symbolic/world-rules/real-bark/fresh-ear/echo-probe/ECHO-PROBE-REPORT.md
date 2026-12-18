# Echo mechanical excerpt probe — STOP, yield 1/4, no sealed set

- Date: 2026-12-17. Owner approved D-E1. Twin Modder v4 governs /
  v5 crucible shadow. Bars unchanged >=9/12, >=5/6 positives,
  >=4/6 rivals, all must pass, no rescue. Prior ear-before FAIL
  4/12 stands, seed unspent, after-ear untouched, ear
  before+after every time. No owner listening presented.
- Rule predeclared and hashed BEFORE any waveform analysis,
  excerpting, or listening-selection: `PROBE-RULE.md` sha256
  `b17e5a23b9cf645eba2b53c82080d0b0e79197772289a757efccb255f32769a4`;
  implementation `probe_echo.py` sha256
  `f50e50a942df55681246daf11b5a94b636fa691b9bf7e9cd80982e1525d2ccb9`;
  raw results `probe-results.json`. No listening-selection.
  Freesound-direct (403) / Openverse (429) not retried; all four
  sources were already local (acquisition / top-up candidate
  pools), so no download occurred.
- Claim bound: "excerpted windows of real echo recordings" only.
- **Verdict: STOP — echo yield 1, below the >=2 sealing gate.
  No ear set sealed, no acceptable sets written, no clips
  presented.** Screens were not loosened after seeing results;
  post-hoc threshold tuning would be attempt-shopping.

## Per-source results (fixed 4.0 s window, first passing candidate)

| Source | Licence | Dur | Candidates | Rejections | Verdict |
|---|---|---:|---:|---|---|
| FSD50K 54823 (Satoration, hall/"very fine reverb", no second-event flag) | CC BY 3.0 | 28.73 s | 6 | tonal_sustained 4, active_fraction 1, low_frequency 1 | FAIL |
| FSD50K 183992 (qubodup, hedged own-echo, growl/speech-risk flags) | CC0 | 24.44 s | 7 | tonal_sustained 5, window_out_of_file 2 | FAIL |
| ARCA23K 450180 (kyles, whine flag) | CC0 | 17.31 s | 0 | no onset candidate met detector (floor -36.1 dBFS, threshold -24.1 dBFS; continuous background, no qualifying onset) | FAIL |
| ARCA23K 66620 (GaryBard, cowbell-title flag) | CC BY 3.0 | 17.46 s | 12 | loudness_feasibility 2, then pass | **PASS** |

Passing excerpt (66620): window 3.61–7.61 s (onset 3.86 s),
active fraction 0.275, peak -1.59 dBFS, tonal fraction of active
0.043 (screen <=0.25), clusters 6 (<=6), low-frequency fraction
0.018, WAV -17.28 LUFS / -1.59 dBTP, gain +0.76 dB gain-only
no limiter/EQ, delivered MP3 measured as decoded **-16.78 LUFS
(inside -16 +/-1), -1.09 dBTP (<= -1)**, MP3 sha256
`d24178a979012cac4db4523b704c48be115aa49c5727657bc9e16e7a41366903`.
Attribution with excerpt indicated: `ATTRIBUTION.md` here.
Audio local/private, never MIT repo. The excerpt is unheard and
mechanically selected, so it remains a candidate if a second
echo source is later admitted under a ruled route; alone it
cannot supply calibration + scored (one excerpt per
source/uploader, disjointness).

## Diagnosis (bounded, no rescore, no variant rerun)

- The tonal-sustained screen (spectral flatness <0.05, <=25% of
  active frames) was predeclared but never fixture-validated; it
  rejected every candidate of the cleanest source (54823) and of
  183992. Whether it measures cowbell/whine contamination or
  merely resonant echo tails / narrowband bark harmonics is
  NOT ESTABLISHED. It must not be loosened on this evidence
  alone: a v2 screen needs fixture validation first (known
  tonal vs known bark/echo material), then a fresh predeclared
  hash and owner/parent ruling, because any threshold chosen
  after seeing these FAILs is outcome-informed.
- 450180's zero candidates is a detector bound (continuous
  background floor -36 dBFS), not proof the recording lacks
  bark/echo; its whine flag would still need a contamination
  screen under any v2.
- Irony recorded, not smoothed: the sole PASS carries the
  cowbell title flag; its window passed the tonal proxy, but
  window purity vs cowbell is mechanical-proxy only, not
  ear-verified.

## Combined eligible supply vs one-attempt minima

Existing strict eligible (supply audit, disjoint after+burned)
+ top-up admitted (TOPUP-REPORT.md) + this probe. Minima from
FRESH-EAR-PROTOCOL.md sections 2-5 / SUPPLY-AUDIT.md /
TOPUP-REPORT.md (calibration 8 separate incl. CalA anchor reuse
for one plain; scored 12; 2 disclosed fillers from clap/knock):

| Stratum | Combined eligible | One-attempt need | State |
|---|---:|---:|---|
| positive | 12 | 7 fresh + CalA anchor | met |
| imitation | 5 | 2 | met |
| knock | 4 | 3 (incl. filler) | met |
| clap/drum | 4 | 3 (incl. filler) | met |
| other animal | 4 | 2 | met |
| layered | 2 | 2 | met, one attempt only |
| echo | **1** (excerpted window) | 2 | **short 1** |

Exact shortage: **echo short 1** for one attempt (short 3 for
the two-attempt budget; layered also short 2 for two attempts).
Every other stratum meets one-attempt minima. Sealing now would
require reusing the single echo excerpt for calibration+scored
(breaks disjointness), dropping/replacing echo (claim change),
or loosening screens post-hoc (attempt-shopping) — none taken.

## What was NOT done

No sealed calibration/scored set, no acceptable sets, no owner
listening, no seed, no training, no commit/push/release, no
claim upgrade. Proof stays `tuned-on-known /
calibrated-on-fixtures`; repo v0.28.2.0 unchanged; CORA waits;
after-ear untouched.

## Next owner/parent gate (zero listening burden until sealed)

One of, by ruling: (a) D-E2 BSD35k-CS metadata-only probe
(research R2) for a second echo source; (b) fixture-validated
v2 contamination screen + fresh hashed rule + re-probe of the
same four sources (outcome-informed-threshold risk must be
priced in the ruling; the 66620 excerpt selection stands or is
re-derived under v2 by the ruling, not silently); (c) echo
stratum ruling (drop/replace or distant rename, claim change +
after-ear rebuild, last resort per research section 3F/3C).
Once echo >=2 eligible: M2 seal (hash-rank selection,
calibration 8 separate, scored 12 + 2 fillers, acceptable sets
English+Bangla sealed + SHA-256, achieved loudness on delivered
MP3), then owner ear ~35-45 min split sittings, listen + name
only, one-by-one identity echo-back.

v5 shadow: conversion — "excerpt route" converted from priced
possibility to measured yield 1/4 under a hashed rule; kill
criteria unchanged; correction carry — unvalidated tonal screen
named as the binding unknown, not absorbed by loosening it.
