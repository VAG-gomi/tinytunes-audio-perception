# 80x fast-path benchmark — smoke fixtures only (2026-12-16)

Owner asked for 80x speed. Benchmark/design only on the 4 declared
4 s smoke fixtures. No seed, no draw, no tuning, no bars change.
**Manifest NOT amended** — reason in §4. Manifest hash remains
`e8ad5760…`.

## 1. Measured (median of 3, glide_stereo unless noted)

Python candidate (connections-clean), incremental flags:
core 4.32 s; +naming 6.86; +stereo/fingerprint/evidence 13.37;
+connections 14.57; +ml-export 17.69; full+partials **42.52 s**.
Connections-only 5.05 s; partials-only 28.11 s; ml-only 7.15 s.
Bottleneck: partials (.ttp) ≈24.8 s incremental (58% of full),
then evidence/stereo/fingerprint ≈6.5 s, core 4.3 s.
Needed-flags-only in Python: 42.5→5.1 s = 8.4x. Not 80x.

Rust candidate binary (release, built once 27 s, excluded):
decode 3 views 0.067 s; core 0.140; naming 0.106; fingerprint
0.048; evidence 0.101; stereo 0.018; connections 0.062;
ttp-encode 0.680; ml-export 0.096; npc 0.187.
All modes + 3 decodes = **1.32 s** vs Python full 42.5 s = 32x
single producer, sequential. Other smoke cases 0.94–1.25 s modes.
FIX3 (B) own Rust naming: 0.084 s, label matches audit.
Parallel: 4 cases bundle sequential 3.19 s vs 4 workers 2.16 s =
**1.48x only** — VM CPU cap is 1.5 shared CPUs (nproc shows 4);
parallelism cannot supply the missing factor here.
Cache/shared: decodes are only 0.067 s; core and connections each
recompute picture rows. A single-process Rust bundle sharing
decode+picture is a design estimate of a further ~10–15%, not
measured, not claimed.

## 2. Output preservation (glide, Rust vs Python)

Semantic exact: connections object identical; naming values
identical; stereo/fingerprint identical; picture rows identical;
.ttp decoded NPC wav **bit-identical** (only zlib stored vs
compressed body differs, 1.08 MB vs 0.77 MB); .ttml tensor payload
**bit-identical** given same analysis JSON (header formatting only).
Not exact: melody frame-count fields/method strings absent in Rust
core; evidence method strings and one melody evidence line differ;
.ttp/.ttml file bytes differ. So byte-exact output preservation
FAILS; consumed-field semantic preservation holds on this fixture.

## 3. End-to-end scenarios (4 s glide, scaled x2 for avg 8 s case)

Baseline manifest path: A 41.8 + B 41.8 + C 43.5 + re-analysis
≈41.3 = 168 s/case (excl. NPC decode) → ≈96 h for 1024 cases.
- All producers Rust full bundle + NPC + re-analysis: 4.69 s =
  **36x**, ≈2.7 h total. Exact-ish, not 80x.
- Comparators Rust naming-only (label+features, the only scored
  comparator output), candidate full Rust, NPC, re-analysis:
  2.27 s = **74x**, ≈1.3 h.
- Comparators naming-only + candidate needed bundle (core,
  connections, naming, stereo, fingerprint, ttp, ml; evidence
  dropped), NPC, re-analysis core+naming: 1.86 s = **90x**,
  ≈1.1 h producer time. Sub-tool/filter time not included
  (not built; manifest caps still govern).
Bottleneck in fast path: ttp-encode 0.68 s = 52% of candidate
bundle. Further speed needs partials optimisation or dropping
Tier B .ttp (bar change — not proposed silently).

## 4. Verdict

80x end-to-end is feasible ONLY under two rulings not yet given:
(1) semantic parity (consumed fields identical; .ttp/.ttml bytes
and method strings may differ) instead of byte-exact producer
outputs; (2) comparators produce naming-only inputs (their full
JSON/.ttp/.ttml are never scored or consumed), candidate drops
evidence ministry. Both preserve bars and scored outputs; neither
preserves every produced file. Per instruction (amend only if
outputs/bars preserved), manifest is **not amended**; owner ruling
on (1)+(2) → amend input-production + runtime caps
(900 s/case, 144 h → measured-based caps) and rehash before seed.
Without those rulings, max honest speedup is 36x all-Rust full
bundle (≈2.7 h), still with semantic-not-byte parity for Tier B.
