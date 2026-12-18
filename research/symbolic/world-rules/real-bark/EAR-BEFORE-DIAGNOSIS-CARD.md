# Real-bark ear-before FAIL — diagnosis card

- Date: 2026-12-17. Card only: no fresh set, no seed, no training.
- Twin v4 governs / v5 crucible shadow.
- Scored verdict stands: agreement 4/12, positives 4/6, rivals 0/6
  vs bars 9/12, 5/6, 4/6 — STOP FAIL, seed unspent, set burned.
  Nothing in this card rescues or rescores that verdict.

## 1. Root ranking

### R1 (primary, protocol): numbering collision — calibration counted in sequence

Owner first replied in counts: "10 dog barking 1 cat 1 slap 1 door
tap tap" (13 items), then positions: "13th is cat 12th is slap 5th
is door knock second is firing". Scored set has only 12 clips; a
13th item exists only if the 2 calibration clips delivered first in
the same message are counted in the listening sequence
(CalA, CalB, Clip01…Clip12 = 14 items).

Under that shifted mapping every exception lands on its truth:

| Owner position | File | Truth | Owner name | Fit |
|---|---|---|---|---|
| 2nd | CalB rival (clap) | clap | firing | percussive, unscored |
| 5th | Clip03 | knock | door knock | exact |
| 12th | Clip10 | clap_drum | slap | exact family |
| 13th | Clip11 | cat | cat | exact |
| rest (10) | incl. all 6 positives | — | dog barking | positives 6/6 |

Hypothetical shifted score (strict sealed acceptable sets):
agreement 8/12, positives 6/6, rivals 2/6 — still FAIL on rival
bar (echo + layered boundary, imitation named dog); 9/12, rivals
3/6 would need post-hoc family widening (see §5). [Writing
correction 2026-12-17: earlier §1 draft said 9/12, rivals 3/6,
contradicting §5 strict 8/12, 2/6.] This is diagnosis evidence only: post-reveal
remapping can never be adopted as the score. The defect is ours:
calibration and scored clips in one numbered delivery, summary-count
reply accepted, "rest dog barking" default confirmed without
per-clip identity check. Owner hearing discriminated cat/slap/door
precisely; the protocol lost the mapping.

### R2 (design): echo/layered rivals demand modifier granularity

2 of 6 rivals (Clip01 echo, Clip07 layered) contain real barking;
plain "dog barking" is correct hearing but scored boundary-unknown
because acceptable sets require naming echo / two dogs. Rival bar
4/6 therefore partly tests modifier-naming, not bark-vs-not.
Calibration taught only bark vs clap — no echo/layered exemplar —
so the demanded distinction was never ear-shown before gating,
against the ear-before law's own purpose.

### R3 (material): label quality uneven

- Clip01 echo: FSD50K labels carry no Bark (Chirp/Bird/Dog/Animal);
  stratum rests on title "barks with reverb.wav" alone.
- Clip07 layered: labels plain Bark; title "Dogs barking 2" is
  ambiguous (two dogs vs take #2).
- Clip05 imitation: labels Bark/Dog; imitation rests on screening
  text, title "ANGRY DOG BARK SNARL Flat.wav".
- Clip12 positive: title declares distortion ("somedistorted_water");
  heard slap. Clip02 positive: 1.15 s, loudest input (−9.96 LUFS);
  heard firing. Short/distorted positives are percussive-ambiguous.

### R4 (presentation): loudness target not achieved

Peak cap (−1 dBTP) silently overrode −16 LUFS gain on quiet clips.
Achieved loudness shortfall: Clip11 cat −12.4 dB, Clip03 knock
−8.7, Clip07 layered −5.7, Clip08 −4.3, Clip04 −4.1, Clip09 −2.9;
CalB −8.8. Package claimed "−16 LUFS target" while rivals sat up
to 12 dB under positives. Duration also spans 0.82–14.07 s
uncontrolled. No EQ held; gain honesty did not.

### R5 (protocol): priming + default-dog response path

Task framed "real dog bark", calibration 1 bark + 1 clap, then a
summary-count answer let 9/12 default to dog barking with no
per-clip confidence or replay record (both requested, neither
captured). One-by-one naming was offered in earlier gates but not
enforced here.

## 2. Counterexamples kept visible

- Positives heard as dog barking 4/6 as scored (Clip04/06/08/09);
  6/6 under shifted mapping. Real bark material does say bark —
  opposite of synthetic burst failure. Material direction is right.
- Owner exception names (cat, slap, door knock, firing) are all
  percussive/animal-precise, not random: discrimination present,
  mapping/granularity failed.
- Even under best-case remapping rival bar fails (3/6): diagnosis
  does not manufacture a pass.

## 3. Fix design for fresh ear-before set (bars unchanged)

Bars stay 9/12, 5/6, 4/6, all must pass, fail STOP seed unspent.

1. Calibration in a separate message/session, never numbered with
   scored clips; calibration covers every demanded distinction
   (bark, echo, layered, imitation, clap/knock, other animal).
2. Scored clips delivered one by one; owner names clip N before
   clip N+1 is shown; no summary counts, no "rest" default;
   confidence + replay captured per clip. Burden ~15–20 min.
3. Label audit before sealing: echo/layered/imitation strata need
   label+description evidence, not title alone; exclude
   no-Bark-label echo, ambiguous layered titles, distorted
   positives from ear set (pool strata may keep them, ear set may
   not). Fresh clips from remaining pool (36 pos / 24 rival remain
   after before+after reservation) or new acquisition if audit
   thins strata below minima — bars never shrink.
4. Presentation verified achieved: loudness within ±1 dB of
   target measured on delivered MP3, limiter declared if used to
   reach it; duration band declared (e.g. 1–8 s) for ear set.
5. Acceptable sets sealed pre-listening as before, English+Bangla;
   boundary rule decided by owner D2 below before sealing.

## 4. Owner decisions

- D1: accept numbering-collision as primary protocol defect
  (score stands FAIL/burned, no rescore) — or dispute.
- D2: echo/layered stay rivals requiring modifier naming (with
  calibration exemplars), or become positive-context strata and
  rivals are non-bark only. Either way bars unchanged; choice
  changes what symbol claim ear-before grounds.
- D3: fresh set from remaining audited pool vs new acquisition.
- D4: confirm one-by-one protocol + separate calibration.

Proof stays `tuned-on-known`; repo v0.28.2.0 unchanged; CORA waits;
bass frozen partial cannot rescue bark.

## 5. Stress amendments (34/60, M1–M12 — supersede conflicting text)

- M1/M2: R1 is leading hypothesis, not established root. Strict
  hypothetical shifted score 8/12, 6/6, 2/6 (slap/firing outside
  sealed acceptable sets); 9/12, 3/6 needs post-hoc family widening,
  named as such. Summary counts sum 13 vs 14 shifted slots (firing
  omitted in first count — assumption named). Alternatives unweighed:
  led confirmation, attachment/play order, replay/count slip +
  genuine mishearing, label error. Delivery order as delivered in
  chat: CalA, CalB, Clip01–12 in one message.
- M3: D1 reworded neutral — owner records whether calibration was
  counted in his numbering; answer recorded verbatim, no effect on
  FAIL score or on protocol fixes either way.
- M4: R2/R3 jointly ranked; label evidence tiers for
  echo/layered/imitation defined before D2; plainness audit applied
  symmetrically to positives.
- M5: Loudness = presentation confound to fix, not ranked cause of
  this FAIL (quietest rivals named correctly under shifted mapping).
  No limiter-by-default (alters transients under test): gain-reachable
  exclusion or bounded limiter + claim bound; LUFS method stated.
- M6: Remaining pool cannot supply echo/imitation calibration +
  scored disjointly (echo remainder 2, same uploader/session;
  imitation remainder 2). D3 options priced: new acquisition, or
  reduced calibration menu with claim bound. Remaining-pool-only
  as originally written is not viable.
- M7/M8: Fresh manifest/hash gate, predeclared hash-rank selection,
  pool-wide blind label audit with rejection counts, Level-B
  disjointness vs after-ear, burned-registry update, attempt
  budget/stopping rule + consumption arithmetic for repeat FAILs.
- M9: One-by-one protocol fully specified before use: no feedback,
  identity echo-back per clip, order hash, replay rule, mid-set
  stop rule, composition-leak mitigation, claim wording =
  calibrated discrimination, not naive hearing.
- M10: Every ear-set exclusion (distorted/short/duration/loudness)
  narrows claim or applies pool-wide; duration balanced both sides.
- M11: Attainability conditional: rival pass needs ≥1 of 3 hard
  strata (echo/layered/imitation) converting, 2 of 3 if any easy
  rival slips; zero-slack bars. Burden honest 30–45 min, split
  sessions allowed, not 15–20.
- M12: D2 priced: moving echo/layered changes difficulty at same
  bar numbers, pool rival minima 36→25, after-ear rebuild forced,
  imitation presence-vs-source principle must be decided, family
  acceptable-set rules pre-sealed before listening.
