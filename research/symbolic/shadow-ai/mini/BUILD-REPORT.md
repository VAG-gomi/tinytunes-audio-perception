# TinyTunes mini-AI hybrid programme — build report (2026-12-16)

CODE ONLY. No draw, no training, no holdout, no admission scoring was run.
Smoke tests used synthetic fixtures only. Workspace only; no repo change,
no commit/push/release. Proof stays `tuned-on-known`; identity forced
UNKNOWN-identity (D2 story-only).

Owner-approved manifest: `MINI-MANIFEST.json` SHA-256
`baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18`
+ interpretations M-I1..M-I10. Muse-picked seed **91** declared.

## Deviations / bounds first

- **Seed deviation (declared, not hidden):** owner delegated seed picking;
  Muse-picked seed 91. Owner-independent seed proof is weakened — do not
  claim owner-seed independence. Manifest-hash-before-seed, sealed
  holdout, no tuning after scoring, burned exclusion still hold.
  `FREEZE.json` pins seed 91; the programme stops on any other seed.
- **Run9 dependency is live.** Run9 seed-19 programme is running
  separately; no run9 admission evidence was read or assumed here.
  The programme checks the dependency gate **before any draw**
  (conservative strengthening): absent/failed evidence, run9 manifest
  mismatch, no admitted gate, or hunt-fix regression not evidenced =>
  STOP, seed unused, holdout unspent, channels excluded by rule are
  never substituted, rules-only/laws-only arms NOT ESTABLISHED without
  an admitted gate. Verified by smoke + a gate-stop CLI run (no cases
  generated; its REPORT/cache outputs were deleted after verification).
- **Law witness thresholds are code-frozen interpretations.** The manifest
  froze law mechanisms/jurisdictions, not numeric witnesses. Witnesses in
  `programme.py` use structural channel semantics carried from run9
  fixlib vetoes (clusters/lat2/bed_present) and declared anchors
  (formant_move<0.03, onset_reg<0.70, pad_frac>=0.08, |mel_flow|>=200
  cents + flat<0.30, env_cv>0.30), hashed with the code in FREEZE.json
  before any draw. They were not fitted to admission material (none
  exists yet). Changing any = amendment + rehash before seed use.
- **Law-pair boundary ranges** = the gap between sweep and holdout
  mechanism ranges (disjoint from calibration), implemented by temporarily
  patching run9 `base.MANJ` ranges in memory during pair production
  (generator reused, not copied; ranges restored after). Families 8 and
  10 have no gap; their sweep range is reused (bound). Law F forbidden
  side splits swept/tonal-high 16+16 with shapes 0-1 only (bound).
- **Other-jurisdiction degradation** is computed on admission half1 as a
  truth-struck rate scaled to /32 (manifest froze the bar, not the
  denominator material). **Law ablation scorer** at admission time is the
  admitted run9 rules gate restricted to the allowed set (mini does not
  exist yet at that stage); admission criterion (c) and ablation are one
  test, not two evidences.
- **NLL temperature** fitted on the calibration split post-masking on the
  final admitted law set (in-sample bound, as manifest specifies
  calibration-split fitting). Confidence cap 0.55+0.34*coverage, max
  0.89; confidence=None path is not emitted post-fit.
- **Gate-score inputs** are max/margin summaries, not 16 per-family gate
  scores, to fit the 32-input budget. Strike/silence record and gate
  veto record are report-only, never inputs (V2-M4). Generic shadow
  group excluded entirely (never a vote). Echo dropped in the shadow
  worker; never veto/demotion/training/input.
- **Runtime split:** system python3 has scipy (generator) but no
  onnxruntime; `~/workspace/venvs/shadow-ai` python has onnxruntime but
  no scipy. Programme runs under system python3 and spawns the shadow
  worker (same file, `--shadow-worker`) under the shadow venv, 2 workers.
- **Arbiter thresholds** carried: top prob <0.18 or margin <0.05 or
  defining gate score <0.5 => UNKNOWN (base/fixlib constants).
- **Memory cap** 2 GB/process is reported (peak RSS in REPORT.json), not
  hard-enforced on bundle subprocesses; per-case 10 s cap is enforced on
  generation time and mean bundle time; total 4 h deadline enforced
  between cases/stages. Exceedance = stop-and-report incomplete.
- Sensor n/spread: programme re-measures formant/independence on the
  calibration split and reports n/mean/sd before law admission scoring.
- Burned registry: assembled at draw time from named record files
  (recon-manifest, shadow results, probe results, run8/run9 REPORT/
  PROBE/FREEZE/EAR-SEALED where present); every 64-hex string registered;
  audio-SHA or parameter-hash collision => excluded, scored miss.
  At build time the mechanism assembled 47 hashes from 10 present files
  (run9 REPORT/PROBE/EAR-SEALED not yet present — run9 still running).

## What was built (`shadow-ai/mini/`)

- `programme.py` (1728 lines, sha256
  `d40fed823b832911444281d5576302b86ac60da23f42c8dbdc990db4e5a32bd3`) —
  full programme: gates -> disjoint calibration 2048 / admission 512
  (half1 laws, half2 selection) / law pairs 384 / holdout 512 sealed /
  ear 16, sub-seeds `sha256(manifest||seed||label)`; burned registry;
  laws A-F admission pooled (refusal >=24/32, legal-keep >=28/32,
  truth-struck <=3/64, empty <=2/64, breadth <=2.0, ablation >=4,
  degradation <=2/32) + split-half (each half refusal >=12/16,
  legal-keep >=14/16), cap <=4, mirrored pairs {A,B}/{C,D} with
  non-redundancy gain, worst-half lexicographic margin, tie-at-cutoff
  disables all tied; logistic floor + MLP(32-8-16, params 408 <= 512)
  masked training on known generator truth + planted tick/zizz artefact
  augmentation (512 calibration copies, echo never planted); NLL
  temperature + confidence cap; channel selection <=32 on half2
  (AUC>=0.70, coverage>=0.5, greedy with>=without, decisions counted);
  shadow label-group features (resemblance/voice-supporting/identity
  mean/max/patch-fraction, churn), artefact tick/zizz, embedding
  1024-d PCA-projected to 8 on calibration as a candidate group;
  admission locks (144/256 each half, bark/bass >=8/16, padded >=40/64,
  inseparable <7, monotonicity >=80%, hybrid direction vs all arms,
  all-laws-fail stop) with holdout unspent on failure; holdout scored
  once, bars 1-12, ablation arms rules/YAMNet/laws-only/mini-only with
  separate margins (+32/+32/+16/+16) and discordant pairs, per-law and
  per-channel-group ablation (decoration leaves), gain/padding stability
  (+-6 dB, 2 s silence-append through bundle+shadow), ear package
  (owner names first, sealed hashed narration, 101%+limiter no EQ,
  UNKNOWN narration <=0.5 credit), checkpoint/resume per case with
  feature cache, REPORT.json + REPORT.md with attribution.
  Reuse: run9 `base.py` generator/bundle (incl. mechanical SR=44100
  repair — base.py hash differs from run9 manifest by that repair),
  run9 `programme.py` make_channels, run9 `fixlib.py` gate, shadow.py
  prepare/artefact/aggregation/decide. No ministries copied.
- `test_mini.py` (247 lines, sha256
  `803864a92e04686e68ab3809096eee43aae230cbf8e37b9bd2fe0c86ff1528bf`) —
  35/35 smoke tests pass, synthetic fixtures only (law witnesses,
  admission stats, cap/tie-disable, masked training, determinism,
  temperature, channel selection, dependency gate absent/failed/pass,
  burned registry, split arithmetic, shadow worker on a synthetic wav
  with echo dropped + embedding 1024, CLI gate stop). Smoke is not proof.
  Smoke caught one real bug: confidence cap float overshoot
  0.8900000000000001 — fixed to hard-min 0.89 and retested.
- `FREEZE.json` — code/manifest/seed freeze hashes.
- `BUILD-REPORT.md` — this file.

## Runtime estimate (when later run)

Basis: run9 bundle ~798 ms CPU/8 s case, ~10 min producer wall/1024
cases at 2 workers; shadow ~0.31 s/case. Main material 3456 cases:
bundle ~34 min, shadow (2 workers) ~9 min. Gain/padding probes
1536 extra cases: ~20 min. Artefact augmentation 512 shadow-only: ~3 min.
Training measured on fixtures: ~2.6 s logistic / ~3.1 s MLP per
300-epoch train on 2560x32; greedy channel selection up to ~40 logistic
trains ~2 min; all arms/ablations reuse cached features (no recompute).
**Estimate ~1.1-1.4 h machine wall**, inside the 4 h cap; ear ~30 min
owner time additional. Estimate only, not a promise.

## Exact run command (later, only with run9 admission evidence)

```
cd ~/workspace/tinytunes-symbolic/shadow-ai/mini
python3 programme.py --seed 91 \
  --approved-manifest-sha256 baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18 \
  --run9-evidence /path/to/run9-admission-evidence.json
```

Ear scoring after owner listening + reveal (no redraw, no rescore):
same command plus `--ear-judgments judgments.json`
(`{"1":"agree","2":"partial",...}` per family).

## Run9 admission evidence input format (JSON)

```json
{
  "run9_manifest_sha256": "66a83b08e5ea828bc3ba10a0da88aaf1ed921f7964e090f7cfe4421fbdb5f064",
  "run9_seed": "19",
  "admission": {"score": 0, "denominator": 256,
                "per_family": {"5": 0, "12": 0},
                "padded_codec": 0, "inseparable_families": 0,
                "balance_monotonicity_rate": 0.0, "locks_pass": true},
  "admitted_channels": ["movement", "balance"],
  "admitted_gate": true,
  "gate_thresholds": {"1:onset_reg": {"thr": 0.0, "scale": 1.0}},
  "gate_temperature": 1.0,
  "hunt_fix_regression": {"pass": true, "evidence": "path-or-note"},
  "report_sha256": "hex of run9 REPORT.json"
}
```

`admitted_channels` lists run9 channel names and/or GROUPS names
(balance/movement/onset/formant/independence/split/phase/stereo/
spectral); derived channels inherit parent-group admission
(abs_flow->movement, bed_present/pad_frac_est->balance,
quiet_frac->onset). Anything not listed is excluded by rule, never
substituted. Admission locks are re-checked from the numbers
(score>=144, bark/bass>=8, padded>=40, inseparable<7,
monotonicity>=0.80), not trusted from `locks_pass` alone.

## NOT authorized / next gate

No draw/training/holdout until run9 admission evidence exists and passes
the dependency gate. Then the run command above executes the manifest
once; admission-lock failure stops with holdout unspent and admission
material burned for selection (new selection needs new manifest + owner
ruling). Promotion into the gate needs fresh-holdout bars pass + owner
review of disagreement/law-strike log + owner ruling in own words.
No identity/real/blind/CORA claim from any pass.
