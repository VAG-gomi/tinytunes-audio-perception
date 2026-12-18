# Acquisition plan v6 — extracted records (metadata only)

Deterministic plan materialised from frozen `pool_freeze.py` + `recount_v6.py` logic. **No network, no download, no audio read** (burned local check = filename existence only), no seed/draw/training. `plan.json` contains uploader/title/tags metadata: **local only, do not publish/share** (description omitted, bound by per-record canonical hash). This report carries aggregates and hashes only.

- Manifest v6 sha256: `938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8`
- counts-v6.json sha256: `b08e216af6a26d791056c488f7a909ae02cf15bd69005a5f4180070c2360c256`
- plan.json sha256: `0ded3231c15f749a03fd2a956bb9c35debeef6249a77441943f9098a30cb83d9`
- Verification vs counts-v6: **183/183 checks pass** (per-stratum eligible/capped/reserve clips, uploaders, cap2, sources, ids_sha256; allocation + lost hash; screen reasons; control pool counts/uploaders/pool hash; burned present/missing/missing IDs; totals; byte cap). Builder fails closed on any mismatch.

## Totals

Capped **738** + controls **48** + burned-missing **24** = **810 initial acquisition clips** (distinct canonical IDs: 810); reserve **336** not downloaded unless backfill; burned **91/115 local, 24 missing** (missing = ESC-50 IDs); hard byte cap 10605168000 B, per-file HEAD max 10584000 B.

| Stratum | Capped | Reserve | Capped sources |
|---|---:|---:|---|
| sustained_tonal_bed_pad | 66 | 0 | {'BSD10k': 4, 'BSD35k-CS': 44, 'FSD50K': 18} |
| sparse_events | 96 | 48 | {'FSD50K': 96} |
| dense_bass_heavy | 96 | 48 | {'FSD50K': 96} |
| noise_like_no_stable_pitch | 96 | 48 | {'FSD50K': 96} |
| high_frequency_above_core | 96 | 48 | {'FSD50K': 96} |
| tonal_layered_rhythmic | 96 | 48 | {'FSD50K': 96} |
| sustained_pitched_voice_like | 96 | 48 | {'FSD50K': 96} |
| percussive_rhythmic_hits | 96 | 48 | {'FSD50K': 96} |

Source split — capped: {'BSD10k': 4, 'BSD35k-CS': 44, 'FSD50K': 690}; reserve: {'FSD50K': 336}; controls selected: {'BSD10k': 1, 'BSD35k-CS': 5, 'FSD50K': 42}; burned-missing: 24 ESC-50/Freesound IDs (metadata absent from FSD50K for 18/24).

## Selection logic (as reproduced)

- **Capped/reserve:** scarcest-first cross-strata uploader allocation, then per-stratum uploader round-robin (uploaders and clips hash-ranked `texture-acq-*-v6`); capped = first 96 (pad all 66), reserve = next 48 (pad 0). Records carry `rank_in_stratum` and scarcest-first `global_acquisition_rank`.
- **Controls:** 16/texture (pad/noise/sparse), priority burned-family > licence/burned/echo/reverb-excluded > allocation-lost/reserve, hash order `texture-control-v6:{texture}:{clip_id}` within pool. `selected_initial` = queue ranks 0–15; full ordered `fallback_queue` exported for later skip-in-hash-order.
- **Burned:** 115 embedded canonical IDs; 91 local by filename, 24 missing flagged `acquisition_needed_missing`.

## Control selection ambiguity (must rule before download)

- **sustained_tonal_bed_pad**: pool {'source1_burned_family': 0, 'source2_licence_burned_echo_reverb_excluded': 42, 'source3_allocation_lost_or_reserve': 0, 'distinct_control_pool': 42}; selected sources {'source2_licence_burned_echo_reverb_excluded': 16}, sources-by-dataset {'BSD10k': 1, 'BSD35k-CS': 5, 'FSD50K': 10}, uploaders 10/16, screen reasons {'excluded keyword: echo*': 1, 'excluded keyword: reverb*': 9, 'licence not exact CC0/CC-BY': 6}, licence-not-exact in selected 6/16. Licence-clean pool 31, 16th licence-clean at queue rank 21, overlap raw-16 vs licence-clean-16 = 10/16.
- **noise_like_no_stable_pitch**: pool {'source1_burned_family': 0, 'source2_licence_burned_echo_reverb_excluded': 205, 'source3_allocation_lost_or_reserve': 146, 'distinct_control_pool': 351}; selected sources {'source2_licence_burned_echo_reverb_excluded': 16}, sources-by-dataset {'FSD50K': 16}, uploaders 13/16, screen reasons {'burned-uploader': 7, 'excluded keyword: echo*': 1, 'excluded keyword: reverb*': 1, 'licence not exact CC0/CC-BY': 7}, licence-not-exact in selected 7/16. Licence-clean pool 233, 16th licence-clean at queue rank 30, overlap raw-16 vs licence-clean-16 = 9/16.
- **sparse_events**: pool {'source1_burned_family': 63, 'source2_licence_burned_echo_reverb_excluded': 455, 'source3_allocation_lost_or_reserve': 49, 'distinct_control_pool': 567}; selected sources {'source1_burned_family': 16}, sources-by-dataset {'FSD50K': 16}, uploaders 14/16, screen reasons {'burned-id': 16}, licence-not-exact in selected 0/16. Licence-clean pool 266, 16th licence-clean at queue rank 15, overlap raw-16 vs licence-clean-16 = 16/16.

Ambiguities, in order of consequence:

1. **Licence skip timing.** Manifest X5 says licence/route HEAD usability is skip-in-hash-order, but does not state whether licence-failing controls are skipped *before* the initial 16 are fixed (licence-clean-16) or only when HEAD/download is attempted (raw-16, replace on failure). The two sets differ wherever selected licence-not-exact > 0 (above). This plan exports raw-16 + full queue + licence flags so either ruling is executable without re-derivation; it does not choose.
2. **HEAD/duration usability unknown.** Duration is absent from metadata (`duration_s: null` everywhere); a too-short, oversize, or route-blocked control can only be skipped at acquisition time, walking `fallback_queue` in order. Queue exhaustion = STOP (manifest), not silent substitution.
3. **No uploader cap/diversity rule for controls** (unlike capped round-robin): selected uploaders per texture are reported above; any diversity requirement would be a new ruling, not in v6.
4. **Source-3 reserve burn risk:** if skips exhaust sources 1–2, controls would consume reserve/allocation-lost clips (burned after use, never selectable), shrinking backfill. Selected-16 currently reach source 3 only where shown above.
5. **Overlaps:** capped∩reserve 0, capped∩controls 0, reserve∩controls 0, controls∩burned115 16, controls∩burned-missing 0, capped∩burned 0 — initial 810 distinct IDs = 810 (810 arithmetic holds only if controls∩burned-missing = 0).

## Bounds

- Counts are upper bounds before duration/session/fingerprint/privacy-content/texture audio screens.
- Partial acquisition = STOP-incomplete, no freeze/retry under v6 hash (manifest X6); HEAD-verify before any GET.
- Reproduce: `python3 build_plan.py` in this directory (reads only local metadata zips/registry/filename listing; rewrites plan.json + this report deterministically).
