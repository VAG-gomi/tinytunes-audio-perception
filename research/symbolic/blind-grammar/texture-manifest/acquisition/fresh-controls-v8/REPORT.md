# v8 fresh controls — STOP FAIL (no refit, no freeze, no seed)

Manifest `6f1c22d0c52da752c80a8ce4267c2d76d1cc406d3a9212eca69f69ee45e7a07c` owner-approved. Supply {'noise_like_no_stable_pitch': {'eligible_clips': 301, 'eligible_uploaders': 198}, 'sparse_events': {'eligible_clips': 42, 'eligible_uploaders': 29}, 'sustained_tonal_bed_pad': {'eligible_clips': 313, 'eligible_uploaders': 145, 'sources': {'FSD50K': 48, 'BSD35k-CS': 184, 'BSD10k': 81}}}. Bytes 972384276 -> 972384276 (cap 10605168000).

- sustained_tonal_bed_pad: transform verified 111/112, per-variant {'crop': 16, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 15, 'combined_crop_mp3_gain': 16}, within verified false 0/120, suspect 0/120, landmark-positive 0/120, wave-positive 0/120, pass=False
- noise_like_no_stable_pitch: transform verified 110/112, per-variant {'crop': 16, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 14, 'combined_crop_mp3_gain': 16}, within verified false 0/120, suspect 0/120, landmark-positive 0/120, wave-positive 0/120, pass=True
- sparse_events: transform verified 111/112, per-variant {'crop': 16, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 15, 'combined_crop_mp3_gain': 16}, within verified false 0/120, suspect 0/120, landmark-positive 1/120, wave-positive 0/120, pass=True
- cross verified false 0/768, suspect 0/768

Verdict FAIL solely on pad hard-negative power: wave>=0.40 distinct pad pairs 0/120 (bar >=8) = UNDERPOWERED STOP. Every discrimination bar passed: transform pad111/noise110/sparse111 per 112, per-variant >=14, within verified-false 0/120 each, suspect 0/120 each, cross verified-false 0/768 suspect 0/768 (bar <=12). Metadata shared-token hard-negative ordering did not produce waveform-hard pad pairs; selection never by verifier score, so power was not established.

Controls burned regardless. No threshold refit, no second fresh set/redesign without explicit owner ruling naming it (third-design cap: v8 is third fingerprint design). Pool NOT frozen, seed blocked.

## Selection / acquisition / compute record
- Supply pad313/145 noise301/198 sparse42/29 eligible; 48 controls licence CC0/CC-BY exact, clips+uploaders disjoint v6+v7 controls/pool/burned (noise/sparse also capped+reserve), distinct uploaders all 48, duration 2-30s, skips pad1/noise5/sparse19.
- Pad control-only sustained-tonal definition as v7 (pool screen-pass supply disjoint pool insufficient), greedy shared-specific-token hard-negative ordering.
- Cumulative GET bytes 899,959,329 -> 972,384,276 (+72,424,947; cap 10,605,168,000).
- Equivalence vs frozen fv3.verify + offset_score PASS 33 burned pairs before scoring. Executions interrupted runtime/memory/restart before cross completion; same acquired controls resumed, per-texture summaries reproduced identical twice, cross computed in cross_resume.py from checkpoint summaries. Thresholds/design unchanged.
