# TinyTunes Connection Blueprint — symbolic + mouse sub-tool

Owner order 2026-12-16: connections first, blueprint before design, so no
useful file is thrown away. Architecture correction (owner): symbolic +
mouse trace are **sub-tools treating TinyTunes as another tool**. Real mouse:
many desk snapshots → what moved → voice. TinyTunes has no desk; it has
**pictures**. Picture/eye frames = snapshots; displacement = change between
frames; TinyTunes files/ministries = the missing pieces the sub-tool reads.
The failed stack copied measurements outside (`stack/programme.py`, fast
numpy atoms) and never touched the real pictures — that disconnection is
the named failure cause.

Audit basis: repo `~/workspace/tinytunes-audio-perception`, HEAD `fdf622f`
v0.28.2.0 published; 246 tracked files (research 141, ministries 30,
rust 18, tests 14, docs 12, android 11, app 5, ts 2, root 11). Local
uncommitted FIX3 state distinguished below. No repo change made.

## 1. Blueprint layers (snapshot → displacement → story → proof)

```
L0 SOURCE      audio file
L1 DECODE      decoder.py (+aac/flac/mp3/mp4 tables) / FFmpeg fallback
               -> samples, decoder_report, discards   [the "desk" record]
L2 SNAPSHOT    picture.py 64-bin rows /0.25s  + timeline frames
               + peakiness rows + melody frames /50ms + slice_rms /31.25ms
               + partials tracks + split layers + stereo fields
L3 DISPLACEMENT  *** MISSING CONNECTION — nobody computes frame-to-frame
               movement as a first-class trace yet ***
               candidates: picture row diff, partial track motion,
               melody pitch motion, bed/quiet change, onset appearance,
               separation/timbre change, lattice layer motion
L4 STORY       symbolic sub-tool reads L2+L3 (+naming features, evidence)
               -> causal story / forbidden story / UNKNOWN
L5 RECONSTRUCT NPC (tinytunes_npc.py) from .ttp or picture JSON only;
               partials_data decode; ml_export construction tensors
L6 NAME+PROOF  naming.py routes, evidence.py, confidence.py,
               proof_state.py, discards.py, eye.py, owner ear
```

Sub-tool contract implied by blueprint (not design): input = TinyTunes
outputs (analysis JSON, .ttp, .ttml, naming/evidence fields); never raw
audio re-measurement copied outside; output feeds L4–L6 and is judged by
reconstruction + owner ear + fresh blind material.

## 2. Component inventory

Role key: SNAP snapshot, DISP displacement source, STORY story evidence,
RECON reconstruction, NAME naming, PROOF proof/bounds, SURF surface/desk.
Keep = keep/useful/unknown; nothing marked throw-away without evidence.

### Coordinator and doors
| Component | Input → Output | Connects to | Role | Keep |
|---|---|---|---|---|
| `audio_perception.py` (644 ln) | audio path → analysis JSON (schema v1: source, summary, timeline, picture, beats, sections, arc, melody, separation, timbre, peakiness, self_check, unknowns, confidence) + CLI flags split/partials/lattice/partials-data/stereo/fingerprint/eye/naming/evidence/ml-export/listen; stdio JSON-lines | all ministries below | SNAP hub | keep |
| `api_server.py` (385) | HTTP → analyze_with_options, attaches evidence | coordinator, decoder, fingerprint, ml_export, naming, partials, stereo | door | keep; known gap: some CLI fields API-only asymmetry (docs/examination) |
| `client.py` (291) | typed HTTP client → AudioAnalysis | api_server | door | keep |
| `examples/agent_integration.py` | client demo | client | door | useful |
| `tinytunes_npc.py` (152) | .ttp or analysis JSON only, refuses audio → rebuilt WAV + proof JSON/MD (used/missing) | partials_data, split writer, picture rows | RECON+PROOF | keep — proof boundary |
| `pyproject.toml`, README/CHANGELOG/STATUS/CONTRIBUTING/LICENSE | packaging/docs | all | — | keep |

### Decoders — the desk record (SURF)
| Component | Input → Output | Connects | Keep |
|---|---|---|---|
| `ministries/decoder.py` (1388) | file → mono/stereo samples 16k core / 44.1k paths, decoder_report, discards, sanitize/antiphase tracking, shared-decode cache | aac, flac, mp3, mp4; coordinator, naming, partials, split, lattice, listening, stereo | keep — surface truth: which decoder, what discarded |
| `ministries/aac.py` (949) + `aac_tables.py` | MP4/AAC-LC frames → samples | mp4, decoder | keep; HE-AAC bound UNKNOWN |
| `ministries/flac.py` (539) | FLAC → samples | decoder | keep |
| `ministries/mp3.py` (1069) + `mp3_tables.py` | MP3 → samples | decoder | keep |
| `ministries/mp4.py` (512) | container → AAC frames | aac, decoder | keep |
| FFmpeg fallback (in decoder/coordinator) | other formats → f32le pipe, sanitised, discards named unknown | coordinator | keep, honestly named ~1% helper |

### Snapshot ministries (SNAP / DISP sources)
| Component | Output | Connects | Displacement value | Keep |
|---|---|---|---|---|
| `ministries/core.py` | SAMPLE_RATE etc constants | bands, lattice, melody, partials, peakiness, picture, rhythm, split, texture | shared clock | keep |
| `ministries/picture.py` (58) | 64 log bins 50–8000 Hz, dB row /0.25 s window, floor −140 | coordinator, structure, texture; Rust port; NPC JSON rebuild; ml picture_db; eye canvas | **primary snapshot**; row-to-row diff = displacement candidate | keep |
| `ministries/peakiness.py` (96) | per window×bin concentration + peak position rows | coordinator | inside-bin movement picture discards | keep |
| `ministries/bands.py` (166) | band shares per window | coordinator timeline | coarse motion | keep |
| `ministries/melody.py` (491) | pitch /50 ms, source yin/ac/interp/none, contested flags, Viterbi line | coordinator; evidence summary | pitch trajectory = displacement | keep |
| `ministries/rhythm.py` (280) | onsets (31.25 ms slices), beats, tempo or null | coordinator, structure | event appearance timing | keep |
| `ministries/texture.py` (173) | separation harmonic fraction/window + timbre centroid/flatness/rolloff from picture | coordinator | holding↔hitting change | keep |
| `ministries/structure.py` (500) | sections (loudness), arc, self_check, unknowns + timeline, join_naming_story | picture, rhythm, discards, coordinator | long-scale movement; unknowns = honest gaps | keep |
| `ministries/split.py` (194) | HPSS holding/hitting layers, sum to original | decoder, lattice, fingerprint, ml_export, partials, partials_data, stereo, NPC writer | layer motion; owner ear strongest verdict | keep |
| `ministries/partials.py` (406) | tracked partials + residual, stereo/adaptive reconstruction | core, decoder, split; lattice, ml_export, stereo, api | **partial tracks = moving points on desk** | keep |
| `ministries/partials_data.py` (387) | .ttp encode/decode partials+residual | partials, split; NPC, coordinator | stored trace, rebuildable | keep |
| `ministries/lattice.py` (143) | harmonic lattice layers from partials+split | core, partials, split, coordinator | grouped motion / one-body evidence | keep |
| `ministries/stereo.py` (94) | stereo fields | partials, split, api, ml | spatial displacement; mono bound elsewhere | keep |
| `ministries/fingerprint.py` (110) | harmonic fingerprint, formant peak, odd/even | naming, split; evidence, api, ml | formant snapshot (static, not track) | keep |
| `ministries/eye.py` (112) | self-contained HTML: picture canvas, arc, naming segments, confidence | discards, coordinator; Rust eye_template | human snapshot view | keep |
| `ministries/listening.py` (59) | volume 101% + limiter render, no EQ | decoder, coordinator | owner-ear delivery | keep |

### Naming / evidence / proof (NAME / STORY / PROOF)
| Component | Input → Output | Connects | Keep |
|---|---|---|---|
| `ministries/measure.py` (418) **UNTRACKED local FIX3** | samples → naming_features: bands, centroid, flatness, partial/residual frac, env_cv, quiet_fraction, bed_level_db, onset rate, crest, pitch median/conf/presence/movement/bin-share, voice terms vt_* | split; naming, evidence | keep — but local-only, not published; frozen in comparator snapshot |
| `ministries/naming.py` (733) **MODIFIED local FIX3** | features → route_scores, competition, name_from_features, naming_timeline, proof | decoder, discards, measure, proof_state; coordinator, evidence, fingerprint, api | keep; published version differs — distinguish always |
| `ministries/evidence.py` (684) **MODIFIED local** | instrument_evidence, voice_presence, mixture, gate notes | fingerprint, measure, naming; coordinator, api | keep |
| `ministries/confidence.py` (136) | build_confidence from result+discards+proof_state | discards, proof_state, coordinator | keep; fixture-calibrated bound |
| `ministries/proof_state.py` (57) | proof_state_metadata (tuned-on-known etc) | naming, confidence, ml_export | keep — claim ceiling |
| `ministries/discards.py` (195) | discard bounds/unknowns/summary | confidence, eye, naming, structure | keep — what desk ate |
| `ministries/ml_export.py` (247) | .ttml safetensors: picture_db, frequencies, melody_pitch, timeline, naming_label_ids, confidence, stereo, fingerprint_harmonics, construction top-16 partials amp/phase + neighbour quant | partials, proof_state, split; coordinator, api, app | keep — machine-readable snapshot+trace |

### Rust / TS / app / APK (ports and doors, parity-bound)
| Component | Role | Connects | Keep |
|---|---|---|---|
| `rust/tinytunes-core/src/lib.rs` **MODIFIED local** | port core/bands/picture/texture/peakiness/structure/separation/timbre | Python oracle parity | keep |
| `rust/.../step4.rs`, `step6.rs` **step6 MODIFIED local FIX3** | naming/evidence stages port | lib, gates | keep; local ≠ published |
| `rust/.../dec_wav_flac.rs` **MODIFIED**, `dec_mp3.rs`, `dec_aac.rs` | own decoders port | lib | keep |
| `rust/.../ml.rs`, `main.rs`, `eye_template.html`, Cargo.toml/lock | .ttml, CLI, eye | app server stages | keep |
| `rust/gate.py`, `gate_step4/5/6.py`, `record_cases.py`, `cases/cases.jsonl`, `rust/README.md` | parity gates/cases | Python | keep — proof of same hearing |
| `app/src/server.ts`, `app/public/index.html`, `app/package.json`, `app/README.md`, `app/gate_app.py` | local app: core→naming→fingerprint/stereo→ml stages, eye/ml download, full/constructed/ML choice | Rust binary, analysis JSON | keep |
| `ts/src/cli.ts`, `ts/package.json` | TS CLI wrapper | Rust/app | useful |
| `android/` (11 files: MainActivity, Server, manifest, assets/index.html, build-apk.sh, res) | offline APK, downloads to Downloads/TinyTunes | app assets | keep code; **no APK asset on GitHub** (owner ruling) |

### Research, tests, docs — evidence memory, do not throw away
- `research/tools/` 90 prototypes: picture/peakiness/phase channels
  (picture_prototype, hann/interval picture, peakiness/peak_position
  channel, phase_oracle, coherent/harmonic/spread decoders), partials
  (tracked/grouped/channel/wide-stereo, holding_hitting, lattice_linked),
  naming/evidence (naming_fixtures, naming_evidence, evidence_calibration,
  confidence_calibration), gates (verification_gate, run_gate_kinds,
  round_trip, compare_reconstruction, npc_proof_matrix, ml_spec_decoder),
  tempo/onset/melody/timbre prototypes, exam/shield/attempt_engine.
  Role: tried displacement/reconstruction ideas with verdicts in reports.
  Keep all; usefulness per-file UNKNOWN until mapped to verdicts.
- `research/reports/` 50 evidence reports; `research/README.md` bounds.
- `tests/` 14 tracked files, 158 test methods (decoder, aac_mp4, api,
  client, discards, evidence, ml_export, naming_fixtures, npc,
  shared_decode, bugfix/glitch groups) + **untracked local**
  `tests/test_naming_routes.py` (FIX3). Keep.
- `docs/` 12 tracked: blind-naming-protocol, confidence-calibration,
  core-width-decision, evidence-channels, examination-2026-12-13,
  ml-format, npc-proof-matrix, own-decoder-design, picture-phase-ruling,
  reconstruction-from-tinytunes-info, shipping-decisions, size-knee
  + **untracked local** `docs/naming-routing.md`. Keep.
- Untracked local FIX3 also: `research/tools/naming_route_fixtures.py`,
  `naming_route_sweep.py`. Frozen copy:
  `tinytunes-symbolic/stack/comparator-b-fix3-frozen/` (tracked.diff +
  5 untracked, restore-verified).

### Workspace symbolic/mouse material (outside repo)
| File | What | Status |
|---|---|---|
| `tinytunes-symbolic/STACK-DESIGN.md` | government of jurisdictions design | design only |
| `MICEMOUSE-DESIGN.md` | trace-first design, Placement A/B | design only |
| `MICEMOUSE-CORRESPONDENCE.md` + skill | mouse↔TinyTunes mapping | verdict: confirm manifest; now superseded in part by owner correction (pictures = snapshots was not connected) |
| `BIBLE-v2-DESIGN.md`, `v2/` manifest+stage reports | symbolic v2 | FAIL stage1, holdout unspent, do not tune |
| `RULES-v1.md`, `symbolic.py`, `SHADOW-REPORT.md`, `run_shadow.py`, `test_symbolic.py`, `shadow-results.json` | symbolic v1 | FAIL falsification, bounded/killed |
| `stack/MANIFEST.json` v3, `GENERATOR-SPEC.md`, `STAGE0-REPORT.md` | 13-seed programme contract | executed, burned |
| `stack/programme.py` | external copied-atom implementation | FAIL 162/832 vs 196, real 3/17; evidence of disconnection, keep as record |
| `stack/run/REPORT.md`, results JSONs, seed dirs, real/ (ESC-50 private, CC BY-NC, never redistribute) | verdict evidence | keep, burned |
| `stack/DIAGNOSIS-CARD.md` | collapse chain | keep |
| `your_files/micemouse-listening/` | 8-case owner listening package, sealed key | awaiting owner ear |

## 3. Connection graph (data flow)

```
audio ─ decoder.py ─┬─ coordinator windows ─ picture/peakiness/bands ─┐
                    │                    ├─ melody/rhythm/texture ────┤
                    │                    └─ structure/sections/arc ───┤
                    ├─ split ─ partials ─ lattice                     ├─ analysis JSON
                    │              ├─ partials_data (.ttp) ─ NPC ─────┤   + confidence
                    │              └─ ml_export (.ttml)               │   + unknowns
                    ├─ measure ─ naming ─ evidence                    │
                    └─ listening render ─ owner ear                   │
eye.html ◀─ JSON+naming        Rust port ═ parity ═ Python oracle     │
app/APK ─ stages over Rust ─ JSON/eye/.ttml downloads                 ┘
SUB-TOOL (symbolic+mouse): reads JSON/.ttp/.ttml/naming/evidence ─▶ story
        ─▶ NPC reconstruction check ─▶ naming/proof ─▶ owner ear
```

Edges that exist: decoder→everyone; picture→texture/structure/NPC/ml/eye;
split→partials/lattice/fingerprint/ml/stereo; partials→lattice/ml/stereo/
.ttp; measure→naming/evidence; naming→evidence/fingerprint/api/app;
discards→confidence/eye/naming/structure; proof_state→naming/confidence/ml.
Edges missing: picture/partials/melody → displacement trace (nobody);
displacement → symbolic story (sub-tool unbuilt on real outputs);
story → NPC consistency (only crude external version, failed admission);
formant track over time (only static fingerprint peak + vt terms);
independence over time (only external symbolic sensors, real but outside);
surface/desk estimate from decoder_report+discards+bed (never assembled);
stereo displacement into naming (stereo fields exist, naming mono);
eye frames as sub-tool input (eye is human view of same picture data).

## 4. Gaps / unknowns explicit
- Displacement definition UNKNOWN: picture diff vs partial motion vs both;
  time bases differ (0.25 s picture, 50 ms melody, 31.25 ms slices,
  partial frames) — alignment contract missing.
- Phase: picture stores magnitude dB only; phase bound 85.18% vs 99% bar;
  partials/.ttml store some phase — which trace carries movement truth
  is UNKNOWN.
- Published vs local: naming/evidence/measure/Rust step6 local FIX3 is
  strongest weighted namer, uncommitted, failed its holdout; blueprint
  must name which version sub-tool reads.
- Research tools per-file verdict mapping incomplete (90 files) — keep
  until mapped; throwing away = losing tried displacement ideas.
- Real-arm ESC-50 burned; fresh blind material still owed; proof remains
  tuned-on-known; identity/words UNKNOWN.
- Listening package verdict pending owner ear.

## 5. No-throw-away rule
Every component above is keep/useful/unknown. Removal requires evidence:
admission/ablation on fresh material under owner seed, or owner ruling.
External copied-atom stack stays as failure record, not as foundation.
