# Symbolic v2 stage 0 report — manifest, generator spec, obligation audit

**Date:** 2026-12-15. **Owner order:** confirm v2 bible, start stage 0
parallel with FIX3. **Design:** `../BIBLE-v2-DESIGN.md` SHA-256
`3471e0c3b263c992b6c89770ce9bc1b9971295620706049a09f5ac23bc98919a`
(verified unchanged this stage).

**Stage 0 only.** No implementation, no fixture generation or draw, no
seed chosen, no tuning. Repo untouched: HEAD
`fdf622f2e932dc28dabbce9f97eae14b2b4645d7`, uncommitted diff SHA-256
`c3793154…` preserved. FIX3 manifest verified unchanged:
`f29caa1bbff054101807f94be71f724fb3f8a166e54f57231b69cbaa51bf3b47`.
Parallel and independent gates; neither test tunes the other.

## Deliverables

- `MANIFEST.json` SHA-256
  `8c174acb5e14d6a8e95829ab1c60d7795890ae69dae3196d7906d484ed2553ca`
- `GENERATOR-SPEC.md` SHA-256
  `35a52f3722be27a8802512950b2f19c63a9114e9c9d87736e1946e94941d67a0`
- This report.

Manifest was generated mechanically with assertions: 16 families × 8
= 128 (sweep 64 + holdout 64, 4+4 per family), denominators fixed
128/64/8/4, every sweep/holdout mechanism range disjoint with a stated
gap, forbidden-target cases 28 (families 1,3,5,7,8,13,15), legal-
neighbour cases 24 (families 2,4,6,9,12,14), shape roster and
duration multiset `[6,8,10,12]` s identical per family per half.
Specificity weights computed from the story grammar
(`1 / stories admitting atom`), not fitted: broad atoms earn little
(event_train/pitched_body 0.111, continuous_bed 0.143), unique
predictions earn most (cycle_stability, digital_padding, independence,
room_tone, syllabic 1.0). Atom anchors, complexity costs, strain and
confidence caps, bars, seed derivation, exclusion/replacement rules
are all owner-visible in the manifest.

Failure-neighbourhood coverage is in the holdout ranges, not retreated
from: long bark bursts 0.55–1.10 s, near-zero machine jitter 0–5
cents, majority digital padding 0.60–0.85, loud event bed −18…−10 dB,
wide core-band chirp 1.2–2.0 octaves, bass f0 95–140 Hz in the
voice-range overlap, near-equal independent rates 1.05–1.25.

## Measurement-obligation audit (per law)

Existing feeds are whole-file ministry quantities unless stated;
v2 atoms additionally need 0.25 s window support. "Derivation" = new
code over existing internal frames, audited as its own step before
stage 1; "NEW" = measurement that does not exist in any ministry.

| Law | Obligation | Exists today | Verdict |
|---|---|---|---|
| L1 excitation | excitation atoms + support | crest, onset rate, env_cv whole-file (`measure.py`); 10 ms envelope internal, not exported | PARTIAL — windowed derivation needed |
| L2 decay | per-event decay envelope, stop detection | active/relative quiet fractions whole-file; no decay fit | PARTIAL — decay fit NEW derivation |
| L3 one body | cross-band envelope coherence | band shares whole-file only; `bands.py` per-window filters exist in core | PARTIAL — band-envelope coherence derivation |
| L4 voice breath/phrase | formant-movement track, phrase envelope, pitch variability, breath | vt_formant/vt_breath/pitch_movement/syllabic whole-file; **no formant track, no phrase atom** | **NEW measurement required** (formant track); phrase = envelope derivation |
| L5 machine stability | cycle jitter, periodicity stability over windows | onset_regularity whole-file; onset times internal | PARTIAL — jitter/stability derivation |
| L6 bed taxonomy | bed level/continuity/spectrum, event-bed excitation | bed_level_db, quiet fractions whole-file (strongest existing feed); bed spectrum + continuity under events absent | PARTIAL-STRONG — continuity/spectrum derivation |
| L7 trajectory vs strike | pitch-track continuity, attack sharpness | melody pitch track 50 ms frames but **50–800 Hz only** — core-band chirp above 800 Hz unmeasured; env jumps internal | PARTIAL with named bound — >800 Hz trajectory NEW |
| L8 independence | separate onset sets, envelope decorrelation, separate pitch tracks, async stops | contested-frame marking (melody), pitch_bin_share — hints only, no independence quantity | **NEW — largest obligation**, as design stated; must be built and audited before stage 1 or L8 stories stay UNKNOWN-capped |
| L9 space | reverb tail, direct/reverb proxy, stereo coherence | stereo balance/correlation/width per 5 s window; fixtures mono by spec | BOUNDED — SPACE = UNKNOWN in this suite, never spent; confidence caps apply honestly |
| L10 continuity | window story staging, transition accounting | naming timeline 5 s windows; no transition accounting | PARTIAL — symbolic-side staging, no new acoustics |

Feasibility: no law is infeasible on synthetic material, but L4 and
L8 cannot be judged at all until their measurements exist, and L7 is
bounded above 800 Hz until trajectory measurement extends. These are
stage-1 prerequisites with their own accuracy evidence on disjoint
synthetic calibration material (named in manifest anchors), never
fitted on sweep/holdout outcomes. If independence measurement cannot
separate families 2/14 from 1/13 on calibration material, that is the
pre-stated L8 bound outcome — reported before any seed is spent on
holdout, bars not lowered.

## Interpretations for owner approval (design §9 open decisions)

- **I1** `machine-cycle` admitted as a named story (design recommends).
- **I2** Synthetic-only verdict first; no real-clip arm in this suite
  (design recommends).
- **I3** Story names `sparse-padded`, `swept-tonal`, `stepped-hybrid`
  admitted so families 5/8/10 have a legal home — same principle as
  machine-cycle; a world must give every real process a legal story.
- **I4** Weighted comparator = current uncommitted implementation
  (diff `c3793154…`), symbolic running first per design §7.5. If FIX3
  lands first, manifest must be amended naming the landed commit
  before any seed.

Approving the manifest approves I1–I4. Rejecting any interpretation
means amending the manifest and re-hashing before seed.

## Gate

Stopped at owner gate: approve manifest + interpretations, then give
one seed number. No seed = no draw, no generation, no tuning. FIX3
remains at its own separate approval + seed gate. CORA unchanged.
