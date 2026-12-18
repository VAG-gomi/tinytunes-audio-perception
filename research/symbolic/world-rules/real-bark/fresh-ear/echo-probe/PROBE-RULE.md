# Echo excerpt probe — predeclared mechanical rule (hashed before excerpting)

- Date: 2026-12-17. Owner approved D-E1 echo excerpt probe.
  Twin Modder v4 governs / v5 crucible shadow. Bars unchanged
  >=9/12, >=5/6 positives, >=4/6 rivals, all must pass, no rescue.
  Prior ear-before FAIL 4/12 stands, seed unspent, after-ear
  untouched, ear before+after every time.
- This file is written and SHA-256 hashed BEFORE any waveform
  analysis, excerpting, or listening-selection on the four sources.
  No listening-selection at any stage. Freesound-direct (403) and
  Openverse (429) are NOT retried; all four sources are already
  local from prior acquisition/top-up candidate pools.
- Claim bound: "excerpted windows of real echo recordings" only.

## Sources (exactly four, one excerpt per source/uploader, ever)

| ID | Route | Licence | Tier-A evidence (local metadata) | Second-event text flag |
|---|---|---|---|---|
| FSD50K 54823 | acquisition pool | CC BY 3.0 | Bark+Dog labels; title/desc hall + "very fine reverb"; tags barking/dog/hall | none |
| FSD50K 183992 | acquisition pool | CC0 | Bark+Dog labels; desc dog "probably reacts to its own echo" (hedged); tags barking/dog/growling | growl tags; owner-discipline speech risk in text |
| ARCA23K 450180 | topup pool | CC0 | Bark class; title/desc "sled dog bark whine distant echo"; tags bark/dog/echo-text | whine (second vocalisation in text) |
| ARCA23K 66620 | topup pool | CC BY 3.0 | Bark class; desc balcony dog, "Echo caused by a labyrinth of tile-covered buildings"; tags dog-barking | cowbell in title |

Disjointness (checked from registries before excerpting): none of
the four uploaders (Satoration, qubodup, kyles, GaryBard) appears
in burned before-ear, calibration quarantine, after-ear reserved,
or top-up admitted sets. qubodup has one pool-remainder positive;
if 183992 is admitted, that uploader is excluded from every other
calibration/scored/filler slot at sealing.

## Window rule (mechanical, chronological, first passing window)

Decode mono float at native rate. Frame RMS in dBFS, 10 ms frames,
10 ms hop. Noise floor = 20th percentile of frame RMS dB.

- Onset threshold T = max(floor + 12 dB, -55 dBFS).
- Onset candidate: a frame crossing from below T to >= T, preceded
  by >= 0.5 s continuously below T, whose peak frame RMS within
  the next 0.5 s is >= floor + 18 dB (bark-event energy present).
- Window: [onset - 0.25 s, onset - 0.25 s + 4.0 s). Fixed 4.0 s
  length (inside 1.0-8.0 s band; no duration cue). Candidate is
  rejected if onset < 0.25 s or window extends past file end.
- Candidates are tried in chronological order; the FIRST window
  passing every screen below is the excerpt. No later window is
  substituted for quality, no window is chosen by ear. Rejection
  counts per reason are published.

## Screens (every screen must pass; no rescue)

1. Duration exactly 4.0 s excerpt; source licence CC0/CC-BY
   verified per clip in local metadata (above).
2. Active fraction: frames with RMS >= floor + 10 dB are between
   3% and 70% of window frames (rejects near-silence and
   continuous contamination such as music/traffic/speech bed).
3. Peak sample <= -0.5 dBFS in window (no clipping).
4. Tonal-sustained screen (cowbell/whine second-event proxy):
   STFT 2048/512 Hann; a frame is tonal if spectral flatness
   < 0.05 and frame RMS >= floor + 10 dB. Tonal frames must be
   <= 25% of active frames (active = RMS >= floor + 10 dB).
   Bark transients are broadband; sustained cowbell ring / whine
   is narrowband. This is a mechanical proxy, not ear proof:
   residual bound recorded in report.
5. Cluster screen: onset clusters inside the window (crossings
   of T preceded by >= 0.4 s below T) <= 6 (rejects dense
   clatter; repeated barking remains allowed).
6. Low-frequency screen: energy below 100 Hz <= 40% of total
   window energy (traffic/rumble contamination proxy).
7. Privacy text screen: title/description/tags contain none of
   child, children, kid, kids, minor, baby, toddler, schoolchild.
   Second-event text flags (table) do not auto-reject the source;
   they require screens 2/4/5 to pass on the chosen window and
   are carried as a named residual bound. A source whose every
   candidate window fails screens FAILS; no text-only admission.
8. Loudness: gain-only, no limiter, no EQ. Feasibility on the WAV
   excerpt: gain to -16 LUFS integrated (BS.1770 via ffmpeg
   loudnorm) within +/-18 dB and achievable >= -17 LUFS under
   -1 dBTP peak cap. Delivered MP3 (192 kbps) then measured as
   decoded: achieved -16 LUFS +/-1 and true peak <= -1 dBTP
   required. At most 3 mechanical gain iterations (adjust by
   target minus measured, capped so predicted true peak
   <= -1.1 dBTP); final MP3 measurement decides PASS/FAIL.

## Admission and sealing gate

- Echo yield = sources with a passing excerpt. >= 2 required.
- Combined eligible supply must meet one-attempt fresh-ear minima
  (FRESH-EAR-PROTOCOL.md sections 2-5, SUPPLY-AUDIT.md,
  TOPUP-REPORT.md): positive >= 7 fresh (+ CalA bark anchor reuse,
  section 5-valid) with fillers drawn from clap/knock; imitation,
  knock, clap/drum, other, layered, echo each >= 2, plus 1 extra
  clap and 1 extra knock for the 2 disclosed fillers. Calibration
  8 separate (plain x2 incl. anchor, echo, layered, imitation,
  clap, knock, other), scored 12 (6 positive + 1 each rival),
  fillers 2 disclosed unscored.
- Selection within eligible Tier-A by predeclared hash-rank:
  sha256("fresh-ear-v1|<stratum>|<canonical_id>") ascending;
  greedy assignment in order calibration rivals, scored rivals,
  calibration plain, scored positives, fillers; uploader-disjoint
  across calibration/scored/fillers and from after-ear/burned;
  one clip per uploader across the whole delivered set.
  Existing-pool eligible = supply-audit strict set (disjoint
  after+burned) reconstructed by the audit's own joint rules;
  top-up admitted = topup-registry.json; echo = this probe.
- Every delivered clip: gain-only MP3, achieved -16 LUFS +/-1 and
  true peak <= -1 dBTP measured on delivered MP3, duration
  1.0-8.0 s (anchor excepted only as already-delivered CalA,
  re-measured). A clip failing MP3 loudness is replaced by next
  hash-rank in its stratum before sealing; if none, STOP.
- Acceptable sets English+Bangla incl. family rules sealed and
  SHA-256 hashed before any owner listening; public clip list
  carries hashes/counts only, no strata; listening instructions
  one-by-one identity echo-back, no rest default.
- If echo yield < 2 or minima unmet: STOP, no sealed set, exact
  shortage reported. No seed, no training, no commit/push/release,
  no claim upgrade; audio local/private, never MIT repo.
