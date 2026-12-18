# TinyTunes bug + glitch hunt — v0.28.1.0 (main 5a52a15)

Owner order: find bugs and give them category; find glitches, suspected root.
Hunt only, no code changes. Fixes are next job.

## Definitions

- **Bug** = deterministic wrong behaviour, reproducible on demand.
- **Glitch** = transient / intermittent / boundary / race / quantization / seam
  artefact; appears under specific conditions, may vanish when conditions shift.

## Method

Edge-input probe set (24 cases, Python oracle `--naming`): silence, DC,
clipping square, 0.01 s, 0.2 s, empty, one sample, sample rates
8k/11.025k/96k, 20 Hz, 12 kHz, 19 kHz, −80 dB tone, impulse, antiphase
stereo, left-only stereo, seam offsets 0/100/1000/5512/11025 samples,
clicks 30/60/120/180/240/300 BPM. Plus corrupt/truncated/fake/empty files,
float WAV with NaN/Inf/1e30, determinism double-run, Python↔Rust parity on
clicks120, `.ttml` export + spec-decoder round trip + truncated `.ttml`.
Test suite started but killed after >7 min under CPU contention with the
probe set (performance finding P1); CI green is the suite evidence, not
re-proven here.

## Verdict on owner's suspicion

**Glitches are a root, confirmed with evidence.** The deterministic bugs are
mostly at edges (empty, NaN, fake files). The wrong *answers* in normal
range come from glitch-class mechanisms: refractory eating onsets,
first-window envelope transients creating false sections, aliasing above
the 16 kHz mono Nyquist inventing voice-like naming, seam truncation
dropping the tail, and an interpolation floor inventing pitch where none
exists. These vanish or move when conditions shift — the signature of
glitches, and they feed naming/confidence wrong evidence.

## Bugs (deterministic, reproducible)

| ID | Category | Severity | Evidence | Root hypothesis |
|---|---|---|---|---|
| B1 | crash | high | empty `.mp3` → `IndexError` in `ministries/mp3.py hdr_valid` (h[1] on empty) | header probe assumes ≥2 bytes |
| B2 | crash | high | float WAV with NaN or Inf → `AttributeError` in `statistics.pstdev` | non-finite samples not sanitised at decode |
| B3 | crash / honesty-label | medium | fake `.mp3`, nonexistent path → raw Python traceback, no honest-refusal JSON | CLI does not catch decoder errors into structured refusal |
| B4 | wrong-name | high | digital silence, DC offset, antiphase stereo all named "noise-like sound, no stable pitch" | naming has no silence/DC class; noise is the fallthrough |
| B5 | wrong-name | high | 19 kHz constant tone named "tonal ensemble with rhythmic layer"; −80 dB 440 Hz named "sustained tonal bed / pad" | naming runs at 44.1 kHz features while core hears silence; no audibility/band gate |
| B6 | wrong-number | high | melody median 43.65 Hz reported for silence, DC, clicks, antiphase — pitch invented where none exists | interpolation/floor fills pitch_hz instead of null |
| B7 | wrong-number | medium | empty / one-sample / 0.01 s files: self_check **passed**, 0 windows, avg −120 dB invented, named noise-like | empty timeline vacuously passes checks; no minimum-duration honesty |
| B8 | wrong-number | medium | float WAV amplitude 1e30 → avg RMS 600 dB, named noise-like, picture_shape self-check fails yet summary emitted | no range/clipping guard on float input |
| B9 | honesty-label | medium | 0.2 s tone: section story says "naming not run" while `--naming` ran and named it | naming timeline needs ≥5 s window; story text does not distinguish |
| B10 | wrong-name | medium | impulse in silence: melody median 694 Hz | single transient pitch-tracked as melody |
| B11 | format-spec | low | truncated `.ttml` → raw `JSONDecodeError` traceback from spec decoder | spec decoder lacks structured refusal (research tool, lower severity) |
| B12 | performance | medium | 24 probe cases took 293 s (~12 s per 3–10 s file, Python naming path); suite >7 min under contention | pure-Python naming/partials; known, Rust is the answer, still a bug-class cost on phone/Termux |

## Glitches (condition-dependent artefacts)

| ID | Category | Severity | Evidence | Root hypothesis |
|---|---|---|---|---|
| G1 | refractory | high | clicks 180 BPM: 15 onsets for 30 clicks; 240 BPM: 20 for 40; tempo still correct. 300 BPM: tempo 148 (half-rate returns above 240) | onset refractory merges alternate clicks; tempo estimator compensates until it cannot |
| G2 | envelope / seam | high | constant 12 kHz tone and clicks30/60: first section "peak" 0–0.25 s then "quiet" — false section from first window | filter/envelope warm-up transient in first window read as loudness peak |
| G3 | aliasing / platform | high | 12 kHz tone in 16 kHz mono core: avg −98 dB, peak −57 dB, melody 99.7 Hz, named "voice-like range" | downsample without adequate anti-alias/discards bound; alias product measured as content |
| G4 | seam / boundary | medium | seam offset 5512: duration 2.125 s, timeline ends 2.0 s, naming story ends 2.125, section ends 2.0, self_check passed | tail partial window dropped from timeline but kept in duration/story |
| G5 | quantization | medium | silence floor −140 dB in summary but −120 dB for empty/tiny; quiet tone bands share 0.0 while named tonal | inconsistent floors between paths; band shares zeroed below threshold while naming still claims tone |
| G6 | interpolation | medium | 43.65 Hz floor (B6) appears exactly when no pitch; vanishes on real tones | Viterbi/interpolation floor artefact — glitch mechanism, bug symptom |
| G7 | boundary | low | seam offsets 0/100: onset_count 0 for tone start; offset 1000+: onset 1 | onset detector blind to attacks inside first slice(s) |
| G8 | platform | low | antiphase stereo cancels to silence in mono core, named noise, no stereo-cancellation warning in core report | mono downmix bound not surfaced unless `--stereo` requested |

## What held (negative evidence)

- Determinism: double run byte-identical JSON.
- Python↔Rust parity on clicks120: tempo 120 both, beats identical,
  sections count identical.
- Sample rates 8k/11.025k/96k: 440 Hz read correctly, naming correct.
- Clipping square 220 Hz, left-only stereo: correct naming/pitch.
- Truncated WAV/MP3: analysed honestly with duration/discards, no crash.
- `.ttml` round trip via spec-only decoder: works, 441000 samples.

## Counts by category

- Bugs: 12 — crash 3, wrong-name 3, wrong-number 3, honesty-label 1
  (+1 shared), format-spec 1, performance 1.
- Glitches: 8 — refractory 1, envelope/seam 2, aliasing/platform 2,
  quantization 1, interpolation 1, boundary 1.
- Parity bugs found: 0 in tested case. Race/async: not probed live
  (app job polling untested under load — named gap in this hunt).

## Recommended fix order

1. G1 refractory + G3 aliasing + G2 first-window envelope — glitch roots
   feeding wrong evidence into naming/confidence/tempo.
2. B4/B5/B6 naming silence class + pitch null + audibility gate — wrong
   answers a learner (CORA) would absorb as truth.
3. B1/B2/B3 crash → structured honest refusal.
4. G4 seam tail, B7 empty honesty, B9 story text, G5 floors.
5. B8 float range guard, B10 impulse melody, B11 spec-decoder refusal.
6. App/API race probe as its own hunt before wiring ML into app.
