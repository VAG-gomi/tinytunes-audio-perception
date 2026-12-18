# Merged B+ + E + F programme report (seed 22)

Verdict: **STOP**
Manifest: `6cdba11f9ed8928719e27379786f4fe90ff3cce3e85abd0970584c8248025944`
Seed: 22 (owner-given after hash)
Proof state: tuned-on-known; identity UNKNOWN

## Deviations / bounds
- implementation choices frozen in FREEZE.json before draw
- temperature fitted on combiner subpartition (in-sample bound)
- conformal exchangeability void on holdout extrapolation; coverage measured only
- distilled predicates may encode generator artefacts; no-distill arm prices it
- rules-only arm weak evidence: run9 gate already failed 48/256
- gate-score features use thresholds derived on train split
- echo excluded everywhere; identity forced UNKNOWN

## STOP
admission locks failed: candidate direction not shown vs pair_mini_only on admission (500 vs 506); candidate direction not shown vs global_mini_only on admission (500 vs 508); candidate direction not shown vs no_conformal on admission (500 vs 505); STOP holdout unspent, admission material burned for selection
Holdout unspent unless stated otherwise.

## calibration_self_check
```json
{
 "score": 183,
 "denominator": 256,
 "lock": 144,
 "pass_": true,
 "floor_a": {
  "admitted": {
   "1": [
    {
     "channel": "formant_move",
     "sign": -1,
     "worst_half_auc": 0.8497395833333333
    },
    {
     "channel": "bass",
     "sign": 1,
     "worst_half_auc": 0.8356770833333333
    },
    {
     "channel": "onset_reg",
     "sign": -1,
     "worst_half_auc": 0.7875
    },
    {
     "channel": "clusters",
     "sign": 1,
     "worst_half_auc": 0.7365885416666667
    }
   ],
   "2": [
    {
     "channel": "phase_coh",
     "sign": -1,
     "worst_half_auc": 0.9567708333333333
    },
    {
     "channel": "fing_pitch",
     "sign": -1,
     "worst_half_auc": 0.7854166666666667
    },
    {
     "channel": "flux",
     "sign": -1,
     "worst_half_auc": 0.7630208333333334
    },
    {
     "channel": "stereo_width",
     "sign": 1,
     "worst_half_auc": 0.7572916666666667
    }
   ],
   "3": [
    {
     "channel": "fing_move",
     "sign": 1,
     "worst_half_auc": 1.0
    },
    {
     "channel": "mel_cv",
     "sign": 1,
     "worst_half_auc": 0.9979166666666667
    },
    {
     "channel": "formant_move",
     "sign": 1,
     "worst_half_auc": 0.91796875
    },
    {
     "channel": "peakbin_std",
     "sign": 1,
     "worst_half_auc": 0.8773437499999999
    }
   ],
   "4": [
    {
     "channel": "lat1",
     "sign": -1,
     "worst_half_auc": 0.8127604166666667
    },
    {
     "channel": "balance",
     "sign": 1,
     "worst_half_auc": 0.7841145833333334
    },
    {
     "channel": "lat2",
     "sign": -1,
     "worst_half_auc": 0.7276041666666666
    }
   ],
   "5": [
    {
     "channel": "flux",
     "sign": 1,
     "worst_half_auc": 1.0
    },
    {
     "channel": "holding_std",
     "sign": 1,
     "worst_half_auc": 0.96015625
    },
    {
     "channel": "phase_coh",
     "sign": 1,
     "worst_half_auc": 0.8779947916666666
    },
    {
     "channel": "lat1",
     "sign": 1,
     "worst_half_auc": 0.853515625
    }
   ],
   "6": [
    {
     "channel": "onset_reg",
     "sign": 1,
     "worst_half_auc": 0.86796875
    },
    {
     "channel": "onset_rate",
     "sign": 1,
     "worst_half_auc": 0.8140624999999999
    },
    {
     "channel": "balance",
     "sign": 1,
     "worst_half_auc": 0.796875
    },
    {
     "channel": "holding_std",
     "sign": 1,
     "worst_half_auc": 0.7747395833333333
    }
   ],
   "7": [
    {
     "channel": "quiet_frac",
     "sign": 1,
     "worst_half_auc": 0.9997395833333333
    },
    {
     "channel": "env_cv",
     "sign": 1,
     "worst_half_auc": 0.9864583333333332
    },
    {
     "channel": "crest",
     "sign": 1,
     "worst_half_auc": 0.9606770833333333
    },
    {
     "channel": "peakbin_med",
     "sign": -1,
     "worst_half_auc": 0.9235677083333333
    }
   ],
   "8": [
    {
     "channel": "formant_move",
     "sign": 1,
     "worst_half_auc": 0.8971354166666666
    },
    {
     "channel": "onset_rate",
     "sign": 1,
     "worst_half_auc": 0.865234375
    },
    {
     "channel": "mel_cv",
     "sign": 1,
     "worst_half_auc": 0.7833333333333333
    },
    {
     "channel": "peakbin_std",
     "sign": 1,
     "worst_half_auc": 0.7627604166666666
    }
   ],
   "9": [
    {
     "channel": "stereo_width",
     "sign": -1,
     "worst_half_auc": 0.8805989583333333
    },
    {
     "channel": "onset_reg",
     "sign": 1,
     "worst_half_auc": 0.8385416666666666
    },
    {
     "channel": "bed",
     "sign": 1,
     "worst_half_auc": 0.7921875
    },
    {
     "channel": "clusters",
     "sign": 1,
     "worst_half_auc": 0.7729166666666666
    }
   ],
   "10": [
    {
     "channel": "formant_move",
     "sign": -1,
     "worst_half_auc": 0.9713541666666667
    },
    {
     "channel": "flux",
     "sign": -1,
     "worst_half_auc": 0.9643229166666666
    },
    {
     "channel": "mid",
     "sign": 1,
     "worst_half_auc": 0.96171875
    },
    {
     "channel": "lat1",
     "sign": -1,
     "worst_half_auc": 0.8588541666666667
    }
   ],
   "11": [
    {
     "channel": "phase_coh",
     "sign": 1,
     "worst_half_auc": 0.96953125
    },
    {
     "channel": "crest",
     "sign": 1,
     "worst_half_auc": 0.9473958333333333
    },
    {
     "channel": "env_cv",
     "sign": 1,
     "worst_half_auc": 0.9468749999999999
    },
    {
     "channel": "onset_rate",
     "sign": 1,
     "worst_half_auc": 0.9305989583333333
    }
   ],
   "12": [
    {
     "channel": "active_frac",
     "sign": 1,
     "worst_half_auc": 0.993359375
    },
    {
     "channel": "balance",
     "sign": 1,
     "worst_half_auc": 0.99296875
    },
    {
     "channel": "lat1",
     "sign": 1,
     "worst_half_auc": 0.9260416666666667
    },
    {
     "channel": "flux",
     "sign": -1,
     "worst_half_auc": 0.85390625
    }
   ],
   "13": [
    {
     "channel": "stereo_width",
     "sign": 1,
     "worst_half_auc": 0.9962239583333333
    },
    {
     "channel": "pitch_conf",
     "sign": -1,
     "worst_half_auc": 0.9227864583333334
    },
    {
     "channel": "holding",
     "sign": -1,
     "worst_half_auc": 0.9022135416666667
    },
    {
     "channel": "partial_frac",
     "sign": -1,
     "worst_half_auc": 0.891796875
    }
   ],
   "14": [
    {
     "channel": "formant_peak",
     "sign": 1,
     "worst_half_auc": 1.0
    },
    {
     "channel": "treble",
     "sign": 1,
     "worst_half_auc": 1.0
    },
    {
     "channel": "fing_pitch",
     "sign": 1,
     "worst_half_auc": 0.9833333333333333
    },
    {
     "channel": "centroid",
     "sign": 1,
     "worst_half_auc": 0.9822916666666667
    }
   ],
   "15": [
    {
     "channel": "stereo_width",
     "sign": 1,
     "worst_half_auc": 0.9247395833333334
    },
    {
     "channel": "onset_rate",
     "sign": 1,
     "worst_half_auc": 0.8563802083333334
    },
    {
     "channel": "mid",
     "sign": 1,
     "worst_half_auc": 0.7888020833333333
    },
    {
     "channel": "lat1",
     "sign": 1,
     "worst_half_auc": 0.7865885416666667
```

## law_admission_summary
```json
{
 "active": [],
 "disabled": {
  "A": "failed admission",
  "B": "failed admission",
  "C": "failed admission",
  "D": "failed admission",
  "E": "failed admission",
  "F": "failed admission"
 },
 "eligible": {
  "A": false,
  "B": false,
  "C": false,
  "D": false,
  "E": false,
  "F": false
 }
}
```

## admission
```json
{
 "half1": {
  "story": 249,
  "per_family": {
   "1": 16,
   "2": 12,
   "3": 16,
   "4": 16,
   "5": 16,
   "6": 16,
   "7": 16,
   "8": 16,
   "9": 16,
   "10": 16,
   "11": 16,
   "12": 13,
   "13": 16,
   "14": 16,
   "15": 16,
   "16": 16
  },
  "per_surface": {
   "clean": 62,
   "room": 63,
   "padded-codec": 62,
   "lossy": 62
  },
  "forbidden": 128,
  "legal": 121,
  "unknown": 4,
  "unknown_per_family": {
   "1": 0,
   "2": 3,
   "3": 0,
   "4": 0,
   "5": 0,
   "6": 0,
   "7": 0,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 1,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "confidence_gap": 0.0,
  "unknown_rate_beside_gap": 0.015625,
  "high_conf_misses": 7,
  "named": 252,
  "singleton_error": 0.011904761904761904,
  "truth_struck": 0,
  "truth_struck_per_family": {
   "1": 0,
   "2": 0,
   "3": 0,
   "4": 0,
   "5": 0,
   "6": 0,
   "7": 0,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 0,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "empty_allowed": 0,
  "empty_per_family": {
   "1": 0,
   "2": 0,
   "3": 0,
   "4": 0,
   "5": 0,
   "6": 0,
   "7": 0,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 0,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "excluded": 0
 },
 "half2": {
  "story": 251,
  "per_family": {
   "1": 16,
   "2": 15,
   "3": 16,
   "4": 13,
   "5": 16,
   "6": 16,
   "7": 15,
   "8": 16,
   "9": 16,
   "10": 16,
   "11": 16,
   "12": 16,
   "13": 16,
   "14": 16,
   "15": 16,
   "16": 16
  },
  "per_surface": {
   "clean": 62,
   "room": 62,
   "padded-codec": 64,
   "lossy": 63
  },
  "forbidden": 127,
  "legal": 124,
  "unknown": 5,
  "unknown_per_family": {
   "1": 0,
   "2": 1,
   "3": 0,
   "4": 3,
   "5": 0,
   "6": 0,
   "7": 1,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 0,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "confidence_gap": 0.0,
  "unknown_rate_beside_gap": 0.01953125,
  "high_conf_misses": 5,
  "named": 251,
  "singleton_error": 0.0,
  "truth_struck": 0,
  "truth_struck_per_family": {
   "1": 0,
   "2": 0,
   "3": 0,
   "4": 0,
   "5": 0,
   "6": 0,
   "7": 0,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 0,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "empty_allowed": 0,
  "empty_per_family": {
   "1": 0,
   "2": 0,
   "3": 0,
   "4": 0,
   "5": 0,
   "6": 0,
   "7": 0,
   "8": 0,
   "9": 0,
   "10": 0,
   "11": 0,
   "12": 0,
   "13": 0,
   "14": 0,
   "15": 0,
   "16": 0
  },
  "excluded": 0
 },
 "candidate_total": 500,
 "arm_scores": {
  "pair_mini_only": 506,
  "global_mini_only": 508,
  "laws_floor_only": 306,
  "no_distill": 498,
  "no_conformal": 505,
  "yamnet": 73,
  "rules_only": 75
 },
 "inseparable_families": 0
}
```

## admission_locks
```json
{
 "pass_": false,
 "failures": [
  "candidate direction not shown vs pair_mini_only on admission (500 vs 506)",
  "candidate direction not shown vs global_mini_only on admission (500 vs 508)",
  "candidate direction not shown vs no_conformal on admission (500 vs 505)"
 ],
 "pass": false
}
```

Full machine record: REPORT.json beside this file.
