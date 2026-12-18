# Harder exam card v2 (identity/words) — stress test (2026-12-16)

Verdict: **CONFIRM WITH AMENDMENTS** after must-changes M13–M22
amended into card §11–§12. Score **31/60**: identity validity
5/10, words validity 5/10, leakage/contamination 5/10,
no-rescue/verdict honesty 6/10, bars/power 5/10, runtime/burden
5/10. Card only; no implementation/training/draw/download.

Core attacks: (1) synthetic bark/meow/TTS passing as real dog/cat/
words; (2) corpus leakage — same source/speaker/session or near-
duplicate across splits, pretrained shadow contamination;
(3) closed-set forced naming hallucinating on OOV; (4) story
500/512 headline rescuing identity/words failure; (5) licence
redistribution; (6) runtime/data burden silently shrinking exam.

Must-changes M13–M22 amended: verdict vector no-rescue; source/
speaker disjoint + fingerprint leakage STOP; mandatory OOV +
false-accept bars; synthetic strata bounded claims; shadow/ASR
comparator-only + licence provenance; reconstruction-only refusal
tests + artefact stability; per-class floors + abstention pricing;
runtime arithmetic vs cap with split branch; ear owner-names-first
separate; D2 supersession scope table, untaught identity zero
tolerance.
Survives: manifest-before-seed, burned registry, denominators,
echo ineligible, tuned-on-known, holdout once per track.
