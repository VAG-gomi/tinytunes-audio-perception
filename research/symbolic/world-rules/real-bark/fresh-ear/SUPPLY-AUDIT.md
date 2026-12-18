# Fresh ear set — supply audit (existing pool only) — STOP, shortage

- Date: 2026-12-17. Task B under owner hold-everything parallel
  delegation. Twin: Modder v4 governs / v5 crucible shadow.
- Scope executed: supply check within existing pool/files only
  (`acquisition/registry.json`, pool audio measured mechanically,
  no listening, no selection by ear). **No top-up download, no
  sealed set produced, no owner listening asked, no seed, no
  training, no push/release, no claim.** Bars unchanged:
  agreement ≥9/12, positives ≥5/6, rivals ≥4/6, all must pass.
- Prior verdict untouched: ear-before FAIL 4/12, positives 4/6,
  rivals 0/6, seed unspent, set burned. After-ear reserved set
  untouched and not described here beyond disjointness counting.

## Verdict

**STOP — existing pool cannot supply one fresh attempt** under
`FRESH-EAR-PROTOCOL.md` §2–§5 jointly (calibration 8 separate +
scored 12 + 2 fillers, Tier-A only, 1.0–8.0 s, achieved
−16 LUFS ±1 gain-only no limiter, uploader-disjoint from
after-ear). Shortage is **wider than protocol §7 priced**: §7
counted registry remainder; joint eligibility (duration ×
loudness-feasibility × Tier-A proxy × disjointness) also empties
knock and other, and thins layered/clap below need. Bars never
shrink; no reduced calibration; no stratum dropped.

## Method (mechanical, reproducible)

Script `audit_supply.py`, output `supply-audit.json` (aggregate
counts only; no clip IDs, titles, or uploaders published here, so
nothing sealed or future-selectable is revealed).

- Population: `pool_remainder` only (60 clips). Burned
  before-ear, calibration quarantine, and after-ear reserved
  excluded from supply; their uploaders used only as
  disjointness sets.
- Licence: registry CC0/CC-BY per clip (60/60 remainder pass;
  registry licence-evidence fields remain assertion-not-check
  per acquisition-report correction — licence mix was separately
  audited there).
- File integrity: local file exists and SHA-256 matches registry
  (60/60).
- Duration: 1.0–8.0 s band (§5).
- Loudness feasibility: ffmpeg `loudnorm` BS.1770 integrated +
  true peak on pool WAV; feasible iff gain to −16 LUFS within
  ±18 dB **and** achieved loudness under the −1 dBTP peak cap
  (gain only, no limiter) is ≥ −17 LUFS, i.e. inside −16 ±1.
  Final proof still required on delivered MP3 at sealing (M2);
  this is a pre-seal eligibility screen, with MP3 shift still to
  be verified per clip then.
- Tier-A proxy (upper bound, not Tier-A itself): registry
  labels + title keywords per §4 rules; imitation second line
  from explicit description text recorded in `acquire.py`.
  Registry stores only `description_sha256`, not description
  text, so a full §4 two-line audit **cannot be completed from
  the registry alone** — true Tier-A counts are ≤ proxy counts.
  Top-up registry must store description/tag evidence, not only
  its hash (see TOPUP-PLAN.md).
- Eligible = all above + uploader disjoint from after-ear
  reserved. A stricter column also excludes uploaders heard in
  burned before-ear/calibration.

## Counts (aggregate)

| Stratum | Remainder | In 1–8 s | Loud-feasible | Tier-A proxy | Eligible (disj. after) | Eligible (also disj. burned) | Need / attempt |
|---|---:|---:|---:|---:|---:|---:|---:|
| positive | 36 | 16 | 26 | 36 | 12 | 10 | 7–9 |
| echo | 2 | 1 | 1 | 2 | **0** | 0 | 2 |
| layered | 5 | 3 | 3 | 4 | **1** | 0 | 2 |
| imitation | 2 | 2 | 1 | 2 | **1** | 1 | 2 |
| clap/drum | 6 | 4 | 2 | 6 | **1** | 1 | 2* |
| knock | 5 | 5 | 0 | 5 | **0** | 0 | 2 |
| other animal | 4 | 3 | 3 | 1 | **0** | 0 | 2 |

\* Clap need is 2, not 1: calibration anchor reuse fails §5
(below), so fresh calibration + scored clap are both needed.
Fillers (2) must additionally come from positive/clap/knock.

## Exact shortage, one attempt

- echo: need 2, eligible 0 → **short 2** (the 2 remainder are a
  same-uploader/same-session pair; one is out of duration band,
  the in-band one cannot reach −17 LUFS gain-only under the
  peak cap; pair also carries a second-event contamination in
  its metadata, so clean Tier-A echo is 0 regardless).
- knock: need 2, eligible 0 → **short 2** (0/5 loud-feasible:
  isolated-knock crest factor cannot reach −16 ±1 LUFS
  gain-only under −1 dBTP; top-up must screen for denser/
  repeated knock material, claim stays bounded to normalized
  presentation).
- other animal: need 2, eligible 0 → **short 2** (only 1/4 is
  animal-labelled Tier-A proxy and it is out of band; 3/4 carry
  human-voice/shout labels — not other-animal evidence).
- layered: need 2, eligible 1 → **short 1** (the single
  eligible clip's uploader was heard in the burned set, so
  under strict disjointness short 2; 1/5 is Tier-C by
  human-voice/speech labels).
- imitation: need 2, eligible 1 → **short 1** (zero reserve
  even before loudness; one of two cannot reach tolerance).
- clap/drum: need 2, eligible 1 → **short 1** (see anchor).
- positive: need 7–9, eligible 12 → OK for one attempt
  (10 under strict disjointness); not enough for two attempts
  without top-up or filler strata carrying the fillers.

## Calibration anchors re-measured (delivered MP3, as decoded)

- CalA bark anchor: 4.50 s, −16.78 LUFS, −1.26 dBTP → inside
  −16 ±1; reuse as plain-bark calibration exemplar remains
  §5-valid.
- CalB clap anchor: 2.51 s, −25.07 LUFS, −1.28 dBTP → **fails
  §5 by ~8 LU and cannot be gained up** (peak already at cap).
  Protocol §3 anchor reuse for clap is therefore not available
  under §5; fresh clap calibration clip required. This is a
  protocol-card correction, recorded here, bars unchanged.

## What was NOT done, and why

- No sealed calibration/scored set: sealing a set that cannot
  meet §2–§5 would manufacture a false M2. Acceptable sets were
  not written; nothing to hash yet.
- No external acquisition: this task was bounded to existing
  pool/files. Top-up quantities/funnel are priced in
  `TOPUP-PLAN.md` for the M1 acquisition session.
- No owner listening, no seed, no training, no push/release.
  Proof stays `tuned-on-known / calibrated-on-fixtures`;
  repo v0.28.2.0 unchanged; CORA waits.

## Next gate

M1 top-up acquisition per `TOPUP-PLAN.md` (licence-clear
CC0/CC-BY only, Tier-A evidence stored, loudness-feasibility
screened before admission), then M2 sealing (hash-rank
selection, acceptable sets English+Bangla sealed + SHA-256,
achieved loudness verified on delivered MP3), then owner ear:
Session A calibration 12–18 min, Session B scored 20–30 min
split B1/B2, total ~35–45 min, listen + name only.
