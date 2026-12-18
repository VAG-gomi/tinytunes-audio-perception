# Texture seed/draw/prediction/ear execution plan (pre-seed)

Date: 2026-12-18. Owner approved: generate seed, draw, prediction
hash, ear package. Stop before reveal/score; owner names first.

Verified before seed: manifest v9
a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216;
pool-entry fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c
recomputed; anonymized-list hash
4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92
recomputed, list equal; freeze artefact
6fac5c3c9d3cf92aeb0b290bdf359fb7af8fc59818805ca19cd46db24b4e1301;
frozen scripts + candidate pinned files + 39 dirty files all hash-match;
runtime Python 3.12.3 / numpy 1.26.4 / FFmpeg 8.1.2 matches baseline.

Pre-seed mechanical choices (manifest gaps, fixed before seed):
- Seed: secrets.token_bytes(16) once -> draw.seed_from_entropy_bytes;
  commitment via pool_freeze.seed_commitment. Seed shown in report.
  If draw/quarantine STOPs, seed burned, attempt not consumed, no reseed
  in this run.
- Draw: frozen draw.assign per stratum on frozen pool records
  (clip_id,uploader); A/B/calibration 20/20/1, cap2.
- Quarantine: fp-waveform-v3 drawn328 vs burned115 + within-drawn
  all pairs (91348/round). Verified/suspect vs burned: drawn clip
  excluded. Verified/suspect within drawn: both quarantined.
  Redraw same seed on pool minus quarantined; max 3 comparison
  rounds; collisions in round 3, hub degree >4, suspect pairs
  >5000, or any stratum below 41 cap2-selectable/21 uploaders = STOP.
  IDF corpus = v9 survivors+burned115 landmarks cache (843).
  Fast verifier only if equivalence vs frozen verify passes on
  burned/v9 pairs before seed; collisions re-verified with frozen
  verify directly.
- Sealed labels: {A,B,calibration} anon_id->stratum, anon via
  pool_freeze.anon_id(pool_entry_hash, clip_id); sealed hash via
  pool_freeze.sealed_labels_entry_hash. Local only.
- Prediction: candidate ministries.naming.naming_audio_file(path,
  max_seconds=None) on anonymized copies of A160 original audio
  (anon_id.wav), anonymized-list order = pool_order filtered to A.
  Record {anon_id,name,token,raw,content_confidence,evidence}:
  name=result name; token=name; raw=canonical JSON of result
  without timeline/features (verbatim candidate fields incl.
  evidence/confidence/unknown/method/duration); evidence=
  {evidence_text, unknown, confidence, content_confidence_detail,
  proof_state, duration_sec, timeline_segments} from result.
  Prediction hash via frozen predict.prediction_entry_hash;
  chain artefact with executed-check artefact hashes.
  No scoring/reveal in this run.
- Ear subset: draw.ear_subset per stratum (3 from A); presentation
  order ear.ear_order(prediction_hash, ear anon ids).
- Calibration order: hash-rank sha256(texture-calibration-order-v9:
  seed:anon_id). Category map sealed local file for parent reveal
  after owner naming each clip; not in owner instructions.
- Ear audio: original audio -> MP3, gain-only to -16 LUFS +-1,
  true peak <= -1 dBTP, no limiter/EQ (manifest no-limiter rule);
  if peak cap prevents target, deliver at cap and record achieved
  LUFS/shortfall per clip. Loudness measured on delivered MP3.
  Calibration Clip01-08 and scored Clip01-24 in separate folders,
  identity echo-back, owner names own words first, no rest-default.
- Burden: calibration 8 + scored 24, ~45-70 min split <=25 min.
pair-cache reuse amendment: identical ordered pair+manifest+IDF+verifier rows reused across rounds, new pairs computed
