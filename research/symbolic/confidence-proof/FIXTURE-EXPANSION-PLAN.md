# Fixture expansion + naming fit-only recalibration — plan fixed before fitting

Date: 2026-12-17. Task A (owner delegated hold-everything parallel
achievement). Twin: Modder v4 governs, v5 crucible shadow (this plan =
sealed bars; kill criteria §6). Local only; no
commit/push/release/seed/training/claim upgrade. Rollback:
`rollback-fixture-expansion/` (tar + sha256 manifest 749 files + git
status, taken before any edit this task). TMPDIR must point under
workspace (`/tmp` tmpfs observed full from unrelated work; not touched).

## 1. Diagnosis (OBSERVED, stereo-split report/log)

Score-half dispositions park for lack of n, not formula failure:
tempo n=4, sections n=4, melody n=5, separation n=5, picture n=6,
naming n=5 with stated 0.776 vs measured 1.00 (outside ±0.15).
Loudness (n=14) and stereo lossless (n=8) already pass score bars.
Shared-fabricated stereo parks unscorable (no encoder truth) — stays.
Producer proof_state stays `uncalibrated` globally regardless.

## 2. Fixture expansion (fixed here; additions only before fit run)

Existing fixtures and their order-parity fit/score assignment are
UNCHANGED (reassigning denominators after seeing score rows would be
tuning on score). New field fixtures carry explicit `split` in truth
and `xfit-`/`xscore-` name prefixes; matched families, disjoint
parameters. Construction identical to existing families (44.1 kHz WAV
through `analyze_audio`; naming through `naming_audio_file`).

- Tones 4 s amp 0.4 (pitch + name_any pitched/tonal/pad; records
  melody, picture, separation, naming, loudness):
  fit Hz 147/247/370/494; score Hz 175/294/415/587.
- Clicks 10 s, same burst construction (tempo + name_any
  percussive/rhythmic/sparse): fit BPM 85/115/150/190;
  score BPM 95/130/170/210.
- Steps 3 s + 3 s (sections=2): fit (Hz,lo,hi) (180,.06,.42)
  (392,.42,.06) (294,.05,.38) (466,.38,.05);
  score (208,.07,.44) (349,.44,.07) (233,.04,.36) (311,.36,.04).
- White noise 6 s amp 0.35 (separation harmonic<0.8 + name_any
  noise): fit seeds 41/42; score seeds 43/44 (own RNG per fixture).

Expected score n after expansion: tempo 8, sections 8, melody 9,
picture 10, separation 11, loudness 28, naming 15, stereo lossless 8.
Fit n naming (overall rows) 17 before kind rows below.

Naming-kind rows (per-name evidence, `naming_kind:<kind>` groups,
score n=8 per kind): generators reused from
`research/tools/naming_fixtures.py` (6 s samples, naming via
`naming_features`+`name_from_features` on samples directly — no WAV
clipping; fixture kind stated as audio-samples). 12 variants per kind,
t=i/11 for i in 0..11, fit indices [0,3,6,9], score the other 8
(matched parameter ranges both halves). Seeds: fit
5000+131*kind_index+17*i, score 9000+131*kind_index+17*i, kind order
rain/frying/drum/scratch/sparse/fan/rumble. Parameters:
rain bed .03+.13t, patter 10+60t, tick .18+.32t (noise-like);
frying bed .02+.07t, pop 3+13t, pop_amp .5+1.1t (noise-like);
drum Hz 75+90t, rate 1.8+4.7t, amp .55+.4t (percussive);
scratch burst 1.5+8.5t, amp .22+.2t (percussive/noise-like);
sparse Hz 440+1100t, gap 1+2t, amp .45+.5t (sparse events);
fan noise .10+.25t, hum 100 (i even)/120 (i odd), hum_amp .02+.06t
(noise-like); rumble Hz 38+34t, amp .24+.2t, noise .06+.14t
(dense bass-heavy). Kind rows are NOT double-recorded into overall
naming. Ranges extend slightly past the 2026-12-14 sweep variants:
harder rows may honestly fail; that is calibration evidence, not a
fixture defect to repair after scoring.

Algebra change: naming min score n raised 4 -> 8 (task bar; stronger,
never weaker). All other algebra unchanged (score-only disposition,
±0.15, coverage ≥0.80, absent failure blocks field, unscorable parks).

## 3. Naming recalibration — fit half only, one parameter

Parameter: global edge shift δ ∈ {0.00,0.01,...,0.05} applied inside
`scaled(edge,cap,margin)` as edge+δ, cap+δ capped at 0.95 (dense-bass
0.65/0.75 shifts likewise; mixed-generic fixed 0.50 unchanged, no
texture claimed; antiphase gate edge 0.70+δ cap 0.95, Python door).
Margin law preserved for every δ≤0.05: edge ≤0.75, decisive
cap−edge ≥0.10, no value above 0.95, unknown-discards caps unchanged
(0.85 / HF 0.75 applied after). Basis wording updated to name the
fit-half recalibration; proof stays `uncalibrated`, blind test owed.
Python and Rust identical δ and basis.

Fitting rule (fixed here, before any fit run): run ONLY fit-half
naming rows (overall fit fixtures old+new, plus kind fit rows; score
fixtures are not generated-and-named, not inspected) with δ=0 code,
capture each row's name/features/correctness, recompute stated per δ
grid exactly through the margin function. Choose the SMALLEST δ such
that fit stated mean ≥ fit measured − 0.10; if δ=0 already satisfies,
δ=0; if none satisfies, δ=0.05 (cap binds; reported, not extended).
Record δ + fit table in STATUS/log BEFORE implementing δ value and
BEFORE any score run. No other naming constant, threshold, rule order,
or name changes. Field formulas (loudness/tempo/melody/sections/
separation/picture/stereo) are NOT recalibrated this task — expansion
only; their constants were not fitted on these fixtures.

Honest bound named in advance: δ fitted to synthetic correctness can
raise stated confidence while blind real-clip correctness is far lower
(pilot 2/6); δ≤0.05 and edge≤0.75 bound that harm, producer proof
stays uncalibrated, and no blind/real-song claim is earned either way.

## 4. Sequence

1. This plan hashed (sha256 file beside it) before fitting.
2. Implement fixture expansion + δ plumbing (δ=0) + fit script
   (`fit_naming.py`, fit rows only) in confidence-proof.
3. Run fit script once; record δ by §3 rule in STATUS + fit log.
4. Implement δ value Python + Rust (+ antiphase), parity tests with
   hand-computed edge/decisive values at the fitted δ.
5. Run full calibration ONCE (score half first touched here), log kept.
6. Tests: Python targeted (confidence consumers, naming fixtures,
   stereo confidence), cargo test, app gate; full Python suite if
   runtime allows, else exact bound stated. TMPDIR under workspace.
7. Docs: calibration doc expansion table, repo STATUS, this task
   report, confidence-proof STATUS checkpoints.

## 5. Bars — ALL must pass, no rescue

(a) plan hash recorded before fit run; (b) δ from fit half only by §3
rule, recorded before score run, score fixtures untouched before
step 5; (c) every scored field score n≥8 (loudness, tempo, melody,
sections, separation, picture, naming, stereo lossless) and every
naming kind score n=8; (d) disposition per group from score half:
|stated−measured|≤0.15, coverage ≥0.80, absent failures 0 — groups
failing park `uncalibrated` with reason, reported exactly;
(e) margin law at fitted δ (edge ≤0.75, gap ≥0.10, cap ≤0.95)
asserted in tests both languages; (f) Python/Rust naming parity on
hand-computed shapes incl. dense-bass and a cap-0.95 name;
(g) targeted tests + cargo + app gate pass, or exact failures;
(h) docs/STATUS/report updated; producer proof uncalibrated; no
commit/push/release/seed/training/claim upgrade.

## 6. Kill criteria

Score group fails (d) → park that group, do NOT retune δ or fixtures
on score rows, report fail. Parity cannot be held → stop, report.
Fixture construction bug found after score run → report as bound;
fixing it requires a fresh plan + fresh score parameters (score rows
burned). Any bar fail = not done, no rescue wording.

Non-claims: synthetic designer-known fixtures, not blind, not
real-song, not encoder ground truth for shared stereo; naming
tuned-on-known unchanged; published v0.28.2.0 unchanged; CORA waits.
