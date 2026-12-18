# TinyTunes — limitations + Muse writing-mistakes audit

Date: 2026-12-17. Audit only, no code/doc fixes made (this file + STATUS line only).
Twin: Modder v4 governs, v5 crucible shadow. Owner order: "First search
limitations at whole code based and find your writing mistakes."

Scope: repo `tinytunes-connections-clean` (published fdf622f v0.28.2.0 +
uncommitted connections), `tinytunes-symbolic` programmes (displacement,
shadow-ai, stack, merged-gate-mini/harder/story-fix, world-rules/real-bark),
cards/manifests/reports/STATUS, MEMORY.md + tinytunes-history.md claims.
Generated case trees not individually audited.

**Counts: 65 grouped findings** (repo 24, symbolic 27, memory/status 14;
overlaps noted, grouped items may contain multiple defects).
Severity: High 19, Medium 30, Low 16 (approx by primary label).
Types: code limit / silent wrongness, writing mistake, design/protocol limit
— separated below. Verdict discipline overall honest: STOP/FAIL/NOT
ESTABLISHED generally not rescued, burned sets named, seed deviations declared.

## Top findings (read these first)

1. **Harder music "PASS stage-1" did not score all bars** (symbolic H1).
   Manifest holdout bars include mixture per-class F1, ECE, gap, high-conf
   wrong, shadow margin, stability; code scores subset only
   (`merged-gate-mini/harder/programme.py:1237-1243`); music ear package
   never generated. Correct label: PASS on scored subset, ear/bars
   incomplete. Overall NOT PASS stands.
2. **Confidence floors invent assurance** (repo A1). `ministries/confidence.py:117-130`:
   loudness 1.0 self-check, melody 0.30 with zero frames, sections 0.70
   single section, picture/separation constant 0.86, all labelled
   calibrated-on-fixtures. Verified on empty/silent-shaped result.
3. **Naming confidence partly margin-aware, basis claims all** (repo A2).
   `ministries/naming.py:400-447`: voice-like fixed 0.95, tonal-layered
   0.80; threshold-edge = decisive confidence.
4. **proof_state=measured overstates estimates** (repo A3).
   `ministries/proof_state.py:29-42`, `connections.py:68`: melody,
   fingerprint harmonics, quantized partials, formant/lattice/independence
   heuristics labelled measured, no confidence.
5. **Real-bark registry asserts checks code did not perform** (symbolic H5).
   `acquisition/acquire.py:259,261,265`: route/preview/burned-check
   hardcoded; 4 supplement clips are Freesound previews contradicting
   registry; licence evidence hashes hand-written dict. Licence mix itself
   verifies CC0/CC-BY only.
6. **Ear-before protocol defects** (symbolic H6): calibration+scored one
   sequence (13th-item collision), calibration taught bark/clap only while
   echo/layered modifier naming demanded, peak cap overrode −16 LUFS up to
   12.4 dB, duration 0.82–14.07 s uncontrolled. FAIL stands, no rescore.
7. **Cache/checkpoint keys too weak** (symbolic H7): audio SHA only
   (`merged-gate-mini/programme.py:658-662,614-615`); bundle binary changed
   mid-harder, old/new producer channels can mix undisclosed.
8. **Story-fix repair guard weakened** (symbolic H8):
   `story-fix/programme.py:447-452` any post-freeze code change labelled
   mechanical repair, REPAIR.json overwritten. Actual repair documented;
   mechanism would accept scoring change.
9. **Stack denominators contradict family table** (symbolic H4): bars
   286/364, 260/312 vs table aggregate 416/468 = code count. FAIL unaffected,
   arithmetic never consistent.
10. **STATUS/memory stale** (memory 1-2, symbolic M2): root symbolic
    STATUS stops at superseded ddc60f03, "no manifest authorized"
    (`STATUS.md:4,6,8`); history file ends before world-rules/real-bark;
    append-only STATUS retain contradictory next/no lines unmarked.
11. **MEMORY overreach synthetic ear** (memory 3): "no dog barking in any
    clip" vs Clip01-06 named only, bark-positive NOT ESTABLISHED 0/0.
12. **Decoder fallback not uniformly named** (repo A4): AAC/MP3 decode-time
    bounds raise, `decoder.py:1001-1017` no FFmpeg reroute; truncated WAV
    clamped silent; >2ch discard list replaced, channel bound stripped in
    full reports.
13. **Connections silent wrong-measure** (repo A5): mono/antiphase bounds
    discarded, FFmpeg mono treated stereo, coverage counts 1/64 bins known,
    size cap fails zero-coverage (5,124 vs 2,000 B verified), algorithm_sha
    opaque constant.
14. **NPC proof weaker than wording** (repo A6): extension-only refusal,
    imports own decoder, invented phase, >8kHz alias, silent peak
    normalization, no original-vs-rebuilt comparison in tool.
15. **Ear/universal headline language** (repo B13): README "An ear — and an
    eye", "virtual ear for AI", blind pilot softened to "still open" vs
    2/6 strict FAIL; identity/words UNKNOWN, blind unproven.
16. **Version/APK contradictions** (repo B14): badge/package 0.29.0 vs
    published 0.28.2.0; README APK in Releases vs STATUS no APK on GitHub.
17. **Words lock impossible by construction** (symbolic H3):
    `harder/programme.py:1323` asr_direction_beaten=False hardcoded.
18. **Shadow lock after holdout scored** (symbolic H2, latent): failure
    would report holdout unspent after production. Actual run passed.
19. **API/app contract drift** (repo A9): unknown top-level options ignored,
    max_seconds unvalidated, no auth/path bounds, app schema semantics differ.
20. **Pool count unreconciled** (memory 10): STATUS 48+36=84 admitted,
    `acquisition/pool/` 220 WAVs; admitted vs candidate not distinguished.

## A. Code limitations / silent wrongness (repo)

A1-A6 above. Plus: ML export tensor [windows,1] vs documented [windows,4],
label IDs per-file incomparable, saturation uncounted (ml_export.py:94,124-179);
stereo/split/lattice plausible numbers for absent content, split sums mono
16k not original (stereo.py:35-75, split.py:165-194, lattice.py:39-42);
resource caps partial (512MB only analyze_audio; O(duration) JSON);
eye HTML injection + silent downsample (eye.py:45-112); Rust silent
rate/channel defaults, TS stale types (main.rs:144-145, cli.ts:13-16).

## B. Code limitations (symbolic)

H2,H3,H5,H7,H8 above. Plus: freeze omits imported modules/binary (M4);
bare except -> zero channels (run9/base.py:172,216); runtime caps per
resume segment (M6); burned registry exact-hash only, near-dup screen weak
(M7); sealed ear truth reconstructible from public durations+registry (M9);
shadow T=1 placeholder, voice/echo bounds (M10); stack comparator restore
unverified (M11); run8 bars partly construction-defective (M12);
acquisition code outside manifest/freeze hash coverage (L7).

## C. Writing mistakes (Muse)

- Headline ear/universal/virtual-ear language above earned proof (B13).
- Blind pilot 2/6 FAIL softened "still open" README:160.
- Version badge 0.29.0, APK availability, stale counts (83 vs 90 research),
  "own decoder not built" stale, architecture omits ministries (B14-B15).
- Partials prose 96 bands/top-128 vs code 48 bands, top-64 short, 40-18kHz
  not full band; "layers sum to original" omits mono-16k (B16).
- STATUS PASS headline vs suite not rerun, parity exceptions, memory bound
  framing (B17). Output-fields PASS omits bounds in MEMORY (memory 7).
- Stale STATUS/history/memory current-order, superseded hashes unmarked,
  truncated hash record, runtime/burden regimes unreconciled (memory 5,6,8,9).
- Manifest stale code/binary hashes, broken relative paths (symbolic M1,M3).
- Diagnosis card two hypothetical scores §1 9/12 vs §5 strict 8/12 (L1).
- Pool licence counts include calibration unlabelled; uploader overlap
  unexplained (L2). Mini cache docstring overclaims (L3). Timing headlines
  final-segment only (L4). "Proven candidate" n=2 (L5).
- Owner decisions in MEMORY without ruling quotes/dates (memory 4).
- Shadow counts subsets unlabelled; version-order confusion; diagnosis
  compression past bounds (memory 12-14).

## D. Design limits (mostly honestly bounded)

Core mono 16k, picture 50-8000Hz, texture naming only, identity/words/
genre/emotion UNKNOWN; 0.25s windows, ~4Hz separation, contested melody;
decoder bounds MP3/AAC-LC only, HE-AAC unowned; reconstruction construction
not identity, NPC 2 PASS/6 BOUND; fixture calibration only; Rust parity
narrow, CI Python only. Ear design: order prefix unbalanced, detector
audit PASS is post-tuning regression (M8); calibration first-in-registry
not hash-ranked (L6).

## Positive checks

Manifest self-hashes verify (merged/harder/story-fix/world-rules/real-bark/
mini/run9); real-bark registry IDs unique, audio hashes verify, attribution
present, before/after uploader-disjoint; burned registries monotonic, no
scored holdout reused fresh; seed discipline declared, no seed searching;
arithmetic spot-checks pass; licence bounds held (ESC-50 private, real
music/words NOT ESTABLISHED, bark pool CC0/CC-BY).

## Owner decisions needed (no fix authorized by this audit)

D1 Relabel harder music PASS -> PASS-on-scored-subset everywhere?
D2 Fix confidence/proof_state labelling before any new claim?
D3 Registry evidence fields: correct or mark assertion-not-check?
D4 STATUS single-source current-state page vs append-only history?
D5 README headline/version/APK corrections as one writing pass?
D6 Freeze/cache key strengthening before next programme run?

Proof stays tuned-on-known / calibrated-on-fixtures; repo v0.28.2.0
unchanged; CORA waits. Ear-before D1-D4 from diagnosis card still pending;
this audit does not answer them.
