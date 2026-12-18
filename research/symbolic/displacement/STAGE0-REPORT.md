# Displacement prototype v8 — stage 0 report (2026-12-16)

Owner confirmed prototype v8 **stage 0 only**. Done: manifest,
generator spec, 9-connection feasibility audit. **No seed, no draw, no
tuning, no sub-tool code, no repo push.** Stop at owner seed gate (§5).

Amendment log:
- 2026-12-16 owner approved the 90x fast path
  (`FASTPATH-BENCHMARK.md` SHA-256 `1b471706…`): manifest v1
  `e8ad5760…` amended to v2 — Rust semantic parity, comparators A/B
  naming-only, candidate C needed bundle with evidence dropped,
  runtime caps replaced with measured-based caps (§1, §3). Bars,
  denominators, ranges, surfaces, and scoring unchanged. Amended
  hash still needs owner approval before any seed.

Artifacts (this directory):
- `MANIFEST.json` v2 — SHA-256
  `7fb891944aeaac1860eb3f857be01e28f6db5fd1562cfc2e95e1947417eb95ea`
- `GENERATOR-SPEC.md` — SHA-256 `b6fa755a…`
- `FASTPATH-BENCHMARK.md` — SHA-256 `1b471706…` (90x basis)
- `STAGE0-AUDIT.json` — SHA-256 `4307ad83…` (raw audit, smoke hashes)
- `stage0_audit.py`, `build_manifest.py` — reproducible builders
- `smoke/` — 4 declared known smoke fixtures (4 s: stereo glide, mono
  silence, two stereo trains, stereo noise), feasibility only, never
  tuning material; `producers/published/` = git-archive of `fdf622f`.

## 1. Feasibility audit: 9 connections × 3 producers

Producers: **A** published v0.28.2.0 `fdf622f`; **B** frozen FIX3
snapshot restored tree (`stack/run/comparator`, snapshot hashes in
manifest); **C** connections-clean candidate branch `connections-v1`
(uncommitted, `--connections=all`, algorithm `e2e10266…`).
Audit command as run (historical feasibility audit, superseded for
programme input production by the amended fast path below):
`--naming --stereo --fingerprint --evidence --ml-export-prefix
--partials-data-prefix` (+`--connections=all` for C).

| # | connection | A published | B FIX3 frozen | C candidate |
|---|---|---|---|---|
|1|formant_track|absent|absent|present 0.05 s, schema-valid|
|2|independence|absent|absent|present 0.25 s, grade measured/unknown|
|3|lattice_track|absent|absent|present 0.05 s|
|4|split_spectra|absent|absent|present 0.25 s, 64 bins|
|5|picture phase carrier|Tier B `.ttml partial_phase_q` present; picture_phase absent|same as A|both: partial_phase_q + picture_phase 0.25 s|
|6|stereo_fine|absent (5 s stereo only)|absent|present 0.25 s; mono ⇒ null coverage 0 reason `mono`|
|7|surface-estimator independence|declared disjoint input sets in manifest (surface: decoder/discards/band-edge/padding; balance: picture floor)|same|same; shared inputs: none declared|
|8|comparator mapping 16|full table in manifest, identical A/B, unmapped=miss|identical|n/a (candidate stories are taxonomy names)|
|9|runtime cap|measured below; caps in manifest|same|same|

Coverage on smoke (C): glide/noise all six fields 1.0; mono silence
all 0.0 with reasons `silence`/`mono` (UNKNOWN never zero); two
trains formant 0.2125, independence/phase/stereo 0.625, lattice
0.475, split 0.9375, reasons `silence`/`low_energy`. All field
objects schema-valid (schema, frame_sec, frames, coverage,
unknown_spans sorted, grade). Tier B `.ttml` (109 KB/4 s) and `.ttp`
present for all producers; `partial_phase_q` verified in .ttml header
for A, B, C. Picture 16 windows/4 s all producers.

Runtime/case (4 s smoke, Python full flags, audit as run):
A 33.6–41.8 s, B 33.7–41.8 s, C 34.4–43.5 s. That path is superseded
by the owner-approved 90x fast path (benchmark measured 1.86 s
producer time on the 4 s glide vs 168 s Python full-flags path;
≈3.72 s per average 8 s case, ≈1.1 h producer time for 1024 cases,
sub-tool/filter time excluded from the estimate). Amended caps:
**30 s/case, 8 h total programme wall including learned training
(cap 2 h), 2 GB/process**, checkpoint per case, exceedance =
stop-and-report incomplete. Caps are ceilings with headroom, not the
estimate.

Amended input production: Rust release binaries for all producers
(built once from the exact manifest trees, binary hashes checked
before first draw); comparators A/B naming-only (label/confidence/
features; full JSON/.ttp/.ttml not produced or consumed); candidate C
needed bundle only (core, connections, naming, stereo, fingerprint,
.ttp, .ttml; evidence dropped, not produced or consumed); NPC
rebuild from candidate .ttp, re-analysis core+naming. Semantic
parity, not byte parity: consumed fields identical to Python oracle
semantics (connections, naming, stereo, fingerprint, picture rows;
.ttp decoded NPC wav bit-identical; .ttml tensor payload
bit-identical given same analysis JSON); only non-consumed
representation may differ (.ttp/.ttml bytes, melody method strings,
evidence strings). Consumed-field mismatch or producer exception =
stop-and-report incomplete, no silent Python fallback.

Deviation named: first candidate audit run failed (exit 2) because
bare `--connections` consumed the wav path as its optional argument;
fixed to `--connections=all`, candidate rerun, A/B results retained.
Manifest input production (amended) uses Rust `--connections=all` in the candidate needed bundle.

Bound named: fields 1–6 exist only in producer C. Candidate advantage
is declared (interpretation I1), absence in A/B is UNKNOWN ceiling,
never scored as comparator failure. Connection admission/ablation
still decides whether any field may satisfy a required gate.

## 2. Manifest contents (hash above)

16 families with disjoint sweep/holdout mechanism ranges (family 10
identical by definition, I2), 4 surfaces crossed with disjoint
surface parameters, denominators 512+512 fixed, calibration/admission
256/256 stratified by replicate, θ frozen (θ_phase 0.6, coverage
gates 0.5/0.8, tie margin 0.05), channel/connection admission AUC
≥0.70 + permutation ablation ≥5 cases, sweep probe stop <144/256 or
≥7 inseparable families, classical Wiener (gain floor 0.1) and
learned MLP 64→32→64 (calibration-half training only) filter specs,
comparator mapping all 16 identical A/B, bars 1–14 as card v7/v8,
narration template, exclusion criteria, planted subsets
(inversion/wrong-story/invented-movement), runtime caps, input
production pinned per producer with per-file hashing.

## 3. Interpretations for owner approval (in manifest)

I1 candidate producer = connections-clean; A/B absence = UNKNOWN.
I2 family 10 range identical sweep/holdout. I3 comparator mapping
generous/overlapping, identical A/B, unmapped = miss. I4 runtime caps
amended: 30 s/case, 8 h total including learned training (cap 2 h),
2 GB/process; producer estimate ≈1.1 h/1024 cases. I5 learned filter
architecture frozen 64→32→64 MLP, calibration-only training.
I6 owner-approved 90x path: Rust semantic parity, comparators
naming-only, candidate evidence dropped; bars unchanged.

## 4. Not authorized / not done

No seed requested or given, no sweep/holdout generated, no generator
or sub-tool code beyond stage-0 artifacts, no tuning on smoke or
burned material, no repo edit/commit/push/release, GitHub main
unchanged v0.28.2.0, live FIX3 tree untouched, proof `tuned-on-known`,
CORA waits. Pass meaning unchanged: replacement-candidate card only,
synthetic-only label.

## 5. Seed gate — STOP

Next step is owner only: approve amended manifest hash `7fb89194…`
and interpretations I1–I6 (or amend → rehash), then give **one
seed**.
Seed timing after hash stops the draw being chosen to suit the
method; no seed is luckier; seed-searching would destroy the proof.

## 6. Amendment 2026-12-16 — bundle built, manifest v3

Owner chose "Build 700x bundle + frame ruling". Bundle built and
parity-gated (`BUNDLE-REPORT.md`, harness `bundle_parity.py`):
core/connections/naming A/B/C/stereo/fingerprint/re-analysis
identical on 4 smoke fixtures; .ttml tensor payloads identical
given declared analysis construction; NPC identical to reference
ttp-decode of bundle .ttp; smoke SNR identical to trial reference.
Frame rule frozen (flux <= 0.01, env_cv <= 0.35, centroid <= 250 Hz
for long): agreement smoke 16/16, declared synthetic 38/40 blocks.
Benchmark actual 798 ms CPU/8 s case warm batch, ~10 min wall/1,024
cases at 2 workers, ~570x wall vs Python baseline — 700x projection
not reached, deviation reported first in BUNDLE-REPORT.md.
Manifest v3: bundle/binary/source hashes, 2 workers, caps 10 s/case
+ 4 h total (learned cap 2 h within), estimate ~0.17 h producer/
1,024 cases; bars/denominators/ranges/scoring unchanged; previous
manifest sha256 `7fb89194…` in amendment log.
Stop gate unchanged: owner approves amended manifest hash +
interpretations I1–I7, then gives one seed. No seed/draw/tuning/
sub-tool programme before that; silence is not confirmation.

## 7. Amendment 2026-12-16 — PLR inventions, manifest v4

Owner approved amending the PLR thinking-audit inventions
(`PLR-THINKING-AUDIT.md` SHA-256 `eeda3622…`) and rehashing.
Manifest v4 adds exact/cache/declare-only execution forms:
planted-inversion core-only producer, invented-movement full
candidate bundle, wrong-story arbiter-only; channel-value cache
(keyed exact, permutation = index shuffle); generator stem
sharing + codec batching only where sample/byte-exact with
fallbacks; numeric learned budget (Adam lr 0.001, batch 256
windows, max 300 epochs, patience 30, restore best-validation,
deterministic seed); sealed holdout overlap pipeline (discarded
unspent if probe stops); lazy jurisdiction with admission-half
full-vs-lazy equality check; quality-adjusted reporting
(S_P/S_L/S_R, programme wall incl/excl ear, S_Q UNKNOWN if
Q_old undefined; producer ~570x never claimed as programme
ratio, audit estimate ~165–230x machine end-to-end).
Caps unchanged: 10 s/case, 4 h total (learned cap 2 h within),
2 GB/process, 2 workers. Bars/denominators/ranges/scoring
unchanged. Previous manifest sha256 `4e28345e…`.
Stop gate unchanged: owner approves manifest v4 hash +
interpretations I1–I8, then gives one seed. No seed/draw/
tuning/sub-tool programme before that; silence is not
confirmation.
