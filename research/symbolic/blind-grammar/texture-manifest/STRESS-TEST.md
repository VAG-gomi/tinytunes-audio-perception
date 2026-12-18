# Design A texture blind exam — separate adversarial stress test

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `f188ab5082aa33c0cfb68c1f142dac0a412f0a181f7b269fbb1fdd5e6ce809e5`
· **Interpretations:** T-I1…T-I10 · Twin: Modder v4 governs,
v5 crucible shadow. All bars must pass, no rescue.
**This stress changed no manifest byte, downloaded no audio, took
no seed/draw, trained nothing, pushed/released nothing, upgraded
no claim.** Proof stays `tuned-on-known / calibrated-on-fixtures`;
blind kind naming stays FAIL-known; grammar gate unchanged.

## Verdict

**Score 34/60. Design direction is sound and honestly bounded;
this hash is NOT approvable as the final binding manifest.**
Owner gate may proceed to (a) rule D1-direction/D2/D3 and
(b) authorize the **T-d metadata-only probe** (no audio) once the
M1–M4 amendments below are folded into an amended manifest.
**Pool audio acquisition and seed: NO** until every must-change
is in the amended hash the owner approves at T-e. The exam's
honesty machinery (STOP skeleton, mapping-proxy bound, no-rescue
bars, piano≠pad refusal) survives attack; its weak points are
attainability of specific strata against the candidate's actual
rule order, two arithmetic/screen contradictions, deferred ear
scoring, and blindness gaps between pool freeze and prediction.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `f188ab50…809e5` — matches task.
- `build_manifest.py --check` → `CHECK PASS byte-identical`
  (exit 0). Hash is reproducible from current pinned sources.
- `programme.py --smoke` → PASS, exit 0 — but **14 checks, not
  the 13/13 claimed** in STAGE-REPORT.md and STATUS.md (S1).
- `programme.py pool` → STOP, exit 2. Skeleton refuses as claimed.
- All 7 candidate pinned files re-hashed by hand: all match
  `candidate-pin.json` today. But `build_manifest.py` itself
  verifies only `ministries/naming.py`; the other 6 hashes are
  copied from the pin unverified (M6).
- Burned registry: 115 unique IDs, 70 unique uploaders — counts
  exact. ESC-known uploaders: 6, only 1 (`toiletrolltube`) is in
  the burned 70 (M3).
- Candidate rule order read in `ministries/naming.py`
  `name_from_features` (lines 560–691) + antiphase override in
  `naming_audio_file`: all 16 names are reachable routes, not
  dead strings. Vocabulary accounting 10+1+5=16 is exact.

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 6 | Exact 16-name accounting, grouped pairs disclosed; but family proposals contradict screens/rules (M2, M4) |
| 2 | Bars + attainability | 4 | Bars coherent as bars; ≥14/20 floors on ≥3 strata are structurally near-unattainable vs rule order (M4); provenance mislabelled (M5) |
| 3 | Pool minima / burned / fingerprint | 5 | Minima+STOP rule right; calibration arithmetic short (M1), ESC uploaders dropped (M3), fingerprint collision consequence undefined (M7) |
| 4 | Ear protocol | 4 | Before/after + loudness + echo-back right; scoring rule deferred, short-list free naming, balanced-base-rate priming (M8) |
| 5 | Prediction hash / candidate pin / blindness | 6 | Hash-before-ear/reveal right; frozen-script hashes, anonymized-list hash, full pin verification missing (M6, M9) |
| 6 | Claim bounds / CORA / burden / failure | 9 | T-I1…T-I10 tight, CORA option 1 correct; attempt budget + clean-pool bound missing (M10, S3) |
| | **Total** | **34/60** | |

## Must-changes (amended hash required; none lowers a bar)

**M1 — Pool minima arithmetic is short by the calibration clips.**
Minima are "40 clips (A20+B20)" per stratum, but calibration is
1 further separate, disjoint, burned clip per stratum. A pool at
exactly 40 cannot fill A+B+calibration. Minima must be ≥41
selectable per stratum after all screens, with A/B
uploader-disjointness and ≤5/uploader/set proved as a feasible
partition (not just pool totals: 16 uploaders could still leave
no legal A/B split after duration/fingerprint attrition), and
the cross-strata uploader allocation algorithm pinned
deterministically (kind probe used sorted order; order starves
later strata — that choice must be predeclared, not discovered).

**M2 — Modifier screen kills two strata's own families.**
Screen excludes `synth`/`layered`/`loop` keywords, while
`sustained_tonal_bed_pad` proposes "synthesizer pad" and
`tonal_layered_rhythmic` is the layered stratum. As written, T-d
must either stop the pad stratum by construction or silently
waive the screen — both bad. Re-derive the modifier screen per
texture family (what it must exclude: imitation/echo/cartoon
fakes; what it must not: the stratum's canonical material) and
pin it before the metadata probe, or the probe measures the
screen, not the pool.

**M3 — ESC-known uploaders dropped from the burned screen.**
Kind pool probe excluded 6 ESC-known uploaders; only 1 is inside
the burned 70. Manifest screens say "burned uploader exclusion
(70 uploaders)" — a regression that re-admits 5 uploaders whose
material was already heard in corpus-blind work. Screen must be
70 + ESC-known 6 (75 unique), re-verified at T-b.

**M4 — Attainability: rule order steals three strata; family
proposals contain canonical counterexamples.** A FAIL is a
legitimate verdict, but G-a's own logic ("not credibly
attainable → do not spend seed/ear/burn") applies here in part.
Floors are ≥14/20 on every stratum; binomially, even a true
70%-per-stratum candidate passes all 8 floors only ~1.9% of the
time, and headline ≥128/160 needs true accuracy ≈80%+ on every
stratum at once. Against the actual rule order
(sparse → HF → noise → percussive → voice-like → pad →
voice-like-range → bass → layered → mixed):
- *dense_bass_heavy*: a steady engine idle (pitch 70–500 Hz,
  partial_frac>0.9, onset<1/s) is captured earlier by
  voice-like-range. Bass fires only if it escapes both voice
  routes first.
- *sustained_tonal_bed_pad*: needs partial_frac>0.98 **and**
  pitch_confidence<0.6, after voice-like. Organ/choir sustained
  tones have confident pitch → voice-like/range/layered. The
  stratum may be near-empty as a candidate output on real
  families, independent of pool size.
- *sustained_pitched_voice_like*: voice-like needs pitch ≤200 Hz
  (excludes most female speech) onset<2/s; range needs onset<1/s.
  Normal syllabic speech onsets run faster; speech may fall to
  layered/mixed/percussive.
- *high_frequency_above_core*: needs majority power or centroid
  ≥8 kHz. Bird song (fundamental ~2–6 kHz) and alarm beeps
  (~1–3 kHz) canonically sit below; both are proposed families.
- *sparse_events*: woodpecker drumming bursts have onset rate
  ≫3/s → percussive, not sparse. Continuous barking likewise
  breaks quiet_fraction≥0.5 / onset≤3.
Required amendment is **not** lower bars. It is: (i) remove/
replace canonical-counterexample families before T-d (woodpecker,
alarm-beep as HF evidence), (ii) state per-stratum attainability
risk from rule order in the manifest (today only pool-size risk
is stated; pad/HF risk is understated as feasibility when it is
also routing), (iii) owner explicitly accepts spending
seed+ear+burn knowing floors may be structurally out of reach —
or rules 10-strata/redesign first. Spending the one attempt
unknowingly is the failure mode G-a already taught.

**M5 — Bar provenance mislabelled.** Roadmap §4 tags per-kind
floor, UNKNOWN ≤15%, and both ear bars **[proposal]**; manifest
labels floor/UNKNOWN-cap/ear bars "[inherited]". Owner would
approve proposal bars believing them inherited. Correct
provenance per bar in amended manifest (values unchanged);
per-stratum UNKNOWN ≤6/20 is new here and must say so.

**M6 — Candidate pin is asserted, not verified, and incomplete.**
Build verifies only naming.py; other 6 pinned files unchecked
(a decoder.py change would leave `--check` green and hash
unchanged). Pin also omits: which output field is scored
(whole-file `name` vs timeline segments — manifest never says),
decode path/FFmpeg fallback behaviour (unknown-discards cap),
max_seconds, and the other 32 dirty files in the tree.
Amended manifest: build verifies every pinned file; scored
field + decode config pinned; producer fingerprint defined.

**M7 — Fingerprint screen has no collision rule and thin
controls.** Controls are 16 burned real-bark (sparse) clips;
threshold 0.10 fitted on them; "fresh controls at pool freeze"
has no source, size, or pass bar (fresh = pool clips means
inspecting pool audio pre-seed). Within-pool pairwise screening
of ~328 clips is ~54k pairs; 0/120 false-fire bounds per-pair
rate only below ~2.5%, so false collisions at pool scale are
expected — yet consequence of a collision (exclude one? both?
stratum STOP?) is undefined, inviting discretionary clip
selection after seeing labels. Pin: control source/bars,
collision disposition, and fingerprint-vs-burned audio
availability (115 burned clips' audio retained?) before
acquisition.

**M8 — Ear scoring is deferred past the approval it gates.**
Owner-vs-machine agreement rule is "[proposal] pinned before
ear" in a future amended manifest; free naming (EN/Bangla) is
scored against short acceptable lists with no stated
exact-vs-semantic matching rule and no named judge — "কুকুর
ডাকছে" vs listed "কুকুরের ঘেউ ঘেউ" is currently a coin flip,
and list entries overlap across strata ("knock" sparse vs
percussive hits; "typing" percussive vs sparse events).
Calibration (1/stratum, answers shown) + owner-approved
manifest disclose the 8 categories and balanced 3/stratum base
rate: scored ear is primed and countable. Amend: frozen
semantic-equivalence rule + judge + overlap disposition in the
hash owner approves; randomize order, state priming bound in
T-I wording; ear lists either expanded pre-seed or the
18/24 bar explicitly accepted as partly a vocabulary-list test.

**M9 — Blindness gap between pool freeze and prediction.**
Prediction hash before ear/reveal is correct but insufficient:
builder screens pool audio (duration/privacy/fingerprint),
knows every label, and no frozen draw/predict/score script
hashes or anonymized clip-list hash are required (roadmap §2.2/
§2.3 require both). Discretionary exclusions at audio stage are
exactly where favourable selection could enter undetectably.
Amended manifest must pin script hashes + anonymized-list hash
stage + no-manual-inspection-after-freeze rule before seed.

**M10 — Attempt budget and reserve-B reuse not pinned.**
T-I5 forbids B rescuing a failed A verdict, but nothing forbids
re-running the **same unchanged candidate** on B as a "fresh
attempt" after A FAIL — partition-level seed searching.
Roadmap §2.2: one attempt per frozen candidate; new attempt =
changed candidate + fresh manifest + fresh partition + owner
ruling. Import that sentence verbatim; state B's blindness bound
(builder knows B pool; A-informed design disclosed at re-test).

## Should-changes

- **S1.** Fix smoke count 13/13 → 14/14 in STAGE-REPORT/STATUS;
  note smoke checks are manifest self-consistency only.
- **S2.** Confidence bar sits under "all must pass" yet is
  "non-gating for texture naming" — contradiction in terms.
  Split verdicts explicitly: naming verdict vs confidence
  verdict (roadmap §4.3), pin bin edges + high-confidence-miss
  reporting, keep CORA gating.
- **S3.** T-I1 claim bound should name the clean pool: Tier-A
  single-family, CC0/CC-BY, 2–30 s, modifier-screened clips
  only. PASS says nothing about mixed real-world audio — say so
  in the PASS sentence itself, not only T-I2.
- **S4.** Duration is a stratum confound (2 s bark vs 30 s
  speech; quiet_fraction/onset are duration-sensitive). Pin
  duration rule (proposal today) and report per-stratum duration
  distribution at pool freeze.
- **S5.** CORA option 2 wording ("PASS items enter pool") must
  define items = correctly named only, with confidence gating —
  as written it could admit the ≤32 misses as known-answer
  texture tokens. Option 1 recommendation stands.
- **S6.** Ear burden 35–50 min is optimistic: 32 clips up to
  30 s + naming + echo-back + loudness checks, calibration in a
  separate session. Re-estimate honestly; keep ≤25 min sessions.
  Candidate runtime ~0.7 s per audio-second (whole+timeline):
  set A alone ≈20–55 min compute depending on durations — fine,
  but state it so it is not discovered mid-run.
- **S7.** Grouped pairs: acceptable-set size 2 on 40/160 clips
  inflates headline vs 10-strata design (chance level 12.5%
  either way — small). D2 owner ruling already offered; keep,
  but record chosen option in amended hash, not stage report.
- **S8.** STAGE-REPORT/STATUS/TWIN-JOURNAL are unpinned; owner
  approves manifest hash only. Any interpretation living only
  in the report (D1–D4 wording) should move into the manifest.

## Counterexamples that survived (design holds)

- Piano-as-pad substitution: explicitly forbidden, STOP rule
  predeclared — attack fails, design holds.
- Mixed/gate rewarding: both are misses in UNKNOWN cap —
  non-naming cannot pass. Headline 128 + cap 24 + floors 14
  are mutually coherent (no bar is redundant or contradictory
  in value, only in provenance/confidence labelling).
- Adapter smuggling: no adapter; raw names scored directly —
  G-a failure mode cannot recur inside this exam.
- Synthetic filling, stratum dropping, reserve rescue, bar
  lowering after FAIL: all pre-forbidden with set-burn
  consequence. Claim wording T-I1/T-I2 does not smuggle
  kind/identity/words/universal/confidence.
- Hash reproducibility and STOP skeleton verified by execution
  above, not taken from the report.

## Gate recommendation

1. **Owner may rule now:** D2 (grouped-8 vs 10 strata), D3 CORA
   (option 1 recommended), and design direction D1 — as
   direction, not approval of hash `f188ab50…` as final.
2. **T-d metadata-only probe: proceed after M1–M3 + M5 folded
   into an amended manifest** (probe is how pad/sparse/HF pool
   feasibility is resolved; it needs correct screens/minima to
   measure anything). No audio in the probe.
3. **Pool acquisition: NO** until amended hash also carries
   M4 family fixes + attainability statement, M6 pin
   verification, M7 fingerprint rules, M8 ear scoring, M9
   frozen scripts, M10 attempt budget — and owner approves that
   amended hash (T-e). Seed only after that, per T-a…T-e.
4. Nothing in this stress authorizes seed, draw, download,
   prediction, ear package, training, commit, push, release,
   or claim upgrade. Rollback unchanged: delete
   `texture-manifest/`; this file is additive only.
