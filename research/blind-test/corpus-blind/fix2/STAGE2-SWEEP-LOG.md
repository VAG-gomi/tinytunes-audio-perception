# FIX2 stage 2 — sweep log (2026-12-15)

Owner approved stage 1 2026-12-15. Tuning evidence: fresh sweep
half only (stage1-results.json, seed 54). Burned/pilot/old-fixture
sets are regression checks after each accepted change, not sweep
targets; where a regression bar forced a mechanism-level choice
(cap values), that is stated as a deviation in the final report.
Fresh holdout untouched.

## Diagnosis carried into stage 2 (OBSERVED, stage 1)

Fresh sweep under v2: 41/48. Misses: drum pitched-decay x3 ->
bass (margin 0.04-0.13), clap boom x2 -> noise (0.05-0.09),
bark -> layered, chirp -> percussive. Candidate confidence from
stage 1 (0.05+0.70w+0.65m) passes fresh-sweep confidence but
fails burned/pilot regression floors (burned mean match 0.65,
floor share 61%, gap 0.027; pilot mean 0.64): real-audio winners
score ~0.59 with margin ~0.20, fixture winners ~0.79/0.35, so a
winner-weighted formula deflates real matches while caps alone
separate burned misses. Linear formulas grid-searched over
a/b/c + cap values cannot reach burned gap >=0.15 with >=half
matches >=0.75 and clamp <=50% simultaneously (best burned gap
0.107). Margin-ramp formula can: separation saturates at margin
0.20, so fixture wins do not pile at the 0.95 clamp (clamp share
0.0 on every set checked) while real-audio margins ~0.2 earn
full separation evidence.

## Accepted changes (mechanism-named, in scope)

Routes (sparse/percussive/noise only; voice/pad/bass/layered
frozen; weights unchanged, anchors/coefficients only):

1. Percussive hit composite: fast-hit leg coefficient 0.50 ->
   1.0, env anchors 0.60-0.90 -> 0.45-0.75 (boom/crackle claps
   and fast hit trains are full hit evidence, not half);
   rhythmic-bass leg env anchors 0.75-0.90 -> 0.45-0.65
   (pitched-decay drum pulse trains at env ~0.55 are hits).
2. Percussive syllabic term env gate 0.40-0.80 -> 0.30-0.55
   (drum articulation at env ~0.55 counts).
3. Noise: flat-spectrum bed bursting at hit rate discounted
   x(1-0.30*ramp(env,0.70,1.10)*ramp(flatness,0.55,0.70)*
   ramp(onset,3,6)) — boom/crackle event texture, not a steady
   bed. Gated by flatness+onset so pouring water (flat 0.10,
   onset 0.8) and frying (flat 0.50) are untouched.
4. Sparse: side-term onset gate 1.5-3.0 -> 1.0-2.2, and
   regularity/syllabic hit-train discount
   x(1-0.35*ramp(regularity,0.15,0.50)*ramp(syllabic,0.20,0.50)*
   ramp(onset,0.8,1.5)) — slow regular clap trains (holdout
   failure zone onset 1.4-1.8) are percussive, not sparse.
   Rejected during sweep: percussive env-band extension
   (0.85-1.3 -> 1.2-1.9) — fixes nothing on sweep (boom already
   fixed by 1+3) and compresses burned voice margins
   (sheep/rooster) toward near-tie; dropped.

Confidence (cap budget 8 = C1-C6 retained + N1 + N2):

5. Formula: 0.50 + 0.43*ramp(margin, 0, 0.20), clamp
   [0.60,0.95], near-tie cap 0.60, mixed 0.50 carried.
   Monotone in margin; winner score enters through the mixed
   floor and margin definition.
6. Cap values re-swept in [0.60,0.75]: C1 formant/syllabic
   percussive 0.62; C2 bass/low-centroid percussive 0.60;
   C3 pad frequent onsets 0.60; C4 voice burst-rate 0.60;
   C5 bass without harmonic body 0.60; C6 percussive
   continuous bed 0.60; N1 sparse regular syllabic hit train
   (regularity>0.60, syllabic>0.40) 0.62; N2 percussive
   pitched harmonic body without bass body (presence>0.70,
   partials>0.80, bass share<0.30) 0.62. N2's bass test keeps
   pitched-decay drums (bass 0.90) uncapped while chirps
   (bass 0.0) cap. Fired caps named in evidence; basis string
   names counter-evidence alongside margin.

## Regression after accepted changes (OBSERVED, actual code)

- Fresh sweep 46/48 (clap 4/4: slow 2/2, boom 2/2; drum 4/4;
  misses bark->layered 0.74, chirp->percussive 0.62 capped).
  Confidence gap 0.187 (0.867 vs 0.680, 2 misses), high-conf
  misses 0, clamp 0.0, floor 8.7%, ge75 38/46.
- Burned 18/24, floors voice 4/5 bass 2/3 noise 3/4 sparse 2/4
  percussive 4/4 tonal 3/4. Confidence gap 0.153 (0.759 vs
  0.607, 6 misses), high-conf misses 0, mean match 0.759,
  ge75 9/18, clamp 0.0, floor 22.2%.
- Pilot 6/6, mean match confidence 0.838.
- Old-fixture sweep half (cached features) 47/48, gap 0.362.
- Kun/Weight guard + old-96 full regression: pending caches
  (build_regression_caches.py running); must pass before
  stage 3 parity is claimed.

Stop bars: clap sweep 4/4 with 2/2 each sub-shape (bar >=3/4,
>=1/2 each) PASS; drum sweep 4/4. No frozen route touched.

## Regression-forced refinements (stated, mechanism-level)

- Sparse onset gate: broadband-only. Tonal sparse bursts
  (flatness ~0, onset 2.25 from burst edges) flipped to
  voice-range under the plain gate (Rust duty-cycle test);
  gate is max(inv_ramp(onset,1.0,2.2),
  inv_ramp(flatness,0.15,0.45)*inv_ramp(onset,2.5,4.0)) so
  burst-rate pitched calls (onset >4) stay gated.
- Rhythmic-bass leg anchors: onset 3.0-5.0, env 0.42-0.62,
  bass 0.75-0.92. Weight guard window 7 (onset 3.8, env 0.73,
  bass 0.78, music articulation) flipped bass->percussive
  under the first anchors (agreement 32/36, bar >=33);
  bass-dominated pulse-train evidence now requires bass
  share approaching drum levels (0.90). Drum sweep margin
  min 0.043 after refinement.
- Final regression (actual code): fresh sweep 46/48 gap 0.184;
  burned 18/24 gap 0.166 ge75 10/18 floor 16.7%; pilot 6/6
  mean 0.813; old96 95/96 (clap 8/8, tonal 7/8, others 8/8)
  gap 0.248; Kun whole bass 0.91 agree 87/94 share 0.862
  window conf 0.835; Weight whole bass 0.93 agree 33/36
  share 0.750 window conf 0.841; voice flips 0 both.
