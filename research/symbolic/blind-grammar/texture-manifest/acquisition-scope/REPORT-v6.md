# Acquisition scope recount v6 (X5/X6) — counted, metadata only

Deterministic capped pool: **738 initial clips** (cap 96/stratum) + 48 controls + 24 burned-missing = **810 initial acquisition clips**; reserve 336 not downloaded unless backfill (max 384); hard cumulative byte cap **10605168000 B** (10.61 GB), per-file HEAD max 10584000 B.

| Stratum | Eligible alloc | Capped | Capped up | Capped cap2 | Reserve | Alloc lost |
|---|---:|---:|---:|---:|---:|---:|
| sustained_tonal_bed_pad | 66 | 66 | 35 | 48 | 0 | 0 |
| sparse_events | 264 | 96 | 96 | 96 | 48 | 1 |
| dense_bass_heavy | 406 | 96 | 96 | 96 | 48 | 18 |
| noise_like_no_stable_pitch | 561 | 96 | 96 | 96 | 48 | 98 |
| high_frequency_above_core | 252 | 96 | 96 | 96 | 48 | 235 |
| tonal_layered_rhythmic | 949 | 96 | 96 | 96 | 48 | 266 |
| sustained_pitched_voice_like | 332 | 96 | 96 | 96 | 48 | 487 |
| percussive_rhythmic_hits | 645 | 96 | 96 | 96 | 48 | 612 |

Fingerprint control sources (X5): sustained_tonal_bed_pad pool=42 (burned 0, excluded 42, lost/reserve 0) meets16=True; noise_like_no_stable_pitch pool=351 (burned 0, excluded 205, lost/reserve 146) meets16=True; sparse_events pool=567 (burned 63, excluded 455, lost/reserve 49) meets16=True.
Burned audio local (filename existence only): 91/115 present, 24 missing (ESC-50 IDs).
Route: HEAD-verify all initial URLs before any GET; scarcest-first; partial = STOP-incomplete, no freeze/retry. No audio/seed/draw in this recount.
