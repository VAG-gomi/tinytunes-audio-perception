# Story-fix seed 11 report

Manifest `1f68f6def9dcc7905cf83faf6f2075af5e1cca2ae27b92568a4bc652a40c819e` SF-I1..SF-I11, owner seed 11 fresh after hash.
Overall: **STOP at admission locks; holdout unspent**

Modder twin: v4 governs, v5 crucible shadow (journal sealed pre-draw; v5 alone failed default bars, overhead named).

## Self-checks
- producer-sanity {'teacher_B': 125, 'lock': 96, 'pass_': True}
- ensemble-proxy {'score_B': 128, 'lock': 96, 'pass_': True}
- floor budget B {'pre_truth_struck': 0, 'pre_empty': 0, 'per_family_truth_struck': {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0, '6': 0, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0, '13': 0, '14': 0, '15': 0, '16': 0}, 'per_surface_truth_struck': {'clean': 0, 'room': 0, 'padded-codec': 0, 'lossy': 0}, 'wrong_strikes_pre': 111, 'mean_allowed_pre': 15.1328125, 'triggers': [], 'disabled': [], 'post_truth_struck': 0, 'post_empty': 0, 'partial': False, 'pass_': True}
- floor AUC B {'per_family_mean': {'1': 0.8104166666666666, '2': 0.8545138888888889, '3': 0.9627604166666667, '4': 0.6937500000000001, '5': 0.94921875, '6': 0.8188802083333333, '7': 0.973046875, '8': 0.759375, '9': 0.7895833333333333, '10': 0.8256510416666667, '11': 0.9677083333333333, '12': 0.894140625, '13': 0.9151041666666666, '14': 0.9750000000000001, '15': 0.8753472222222222, '16': 0.8134114583333334}, 'median_admitted': 0.9119791666666667, 'pass_': True}
- floor fail False
- alpha audit select64 {'0.02': {'story': 64, 'unknown': 0, 'singleton_n': 64, 'singleton_error': 0.0, 'unknown_rate': 0.0, 'feasible': True}, '0.05': {'story': 64, 'unknown': 0, 'singleton_n': 64, 'singleton_error': 0.0, 'unknown_rate': 0.0, 'feasible': True}, '0.1': {'story': 64, 'unknown': 0, 'singleton_n': 64, 'singleton_error': 0.0, 'unknown_rate': 0.0, 'feasible': True}}
- candidate {'arch': 'mlp', 'alpha': 0.02, 'dominance': 0.5, 'temperature': 1.5, 'qhat': {'0.02': 0.9750942195467129, '0.05': 0.6968797672910143, '0.1': 0.26519712145978847}, 'global_params': 408, 'specialist_params': [255, 255, 255, 255, 255, 255, 255, 255]}

## Admission
- halves {'1': {'story': 101, 'n': 128, 'unknown': 14, 'named': 114, 'named_errors': 13, 'truth_struck': 0, 'empty_allowed': 0, 'excluded': 0, 'confidence_gap': 0.10855839854784166, 'ece5': 0.05267599531188691, 'cap_mass': 0.6666666666666666, 'high_conf_misses': 6, 'brier': 0.2816708298553986, 'per_family': {'1': 8, '2': 8, '3': 8, '4': 5, '5': 3, '6': 6, '7': 6, '8': 7, '9': 7, '10': 7, '11': 6, '12': 0, '13': 8, '14': 6, '15': 8, '16': 8}, 'per_surface': {'clean': 25, 'room': 26, 'padded-codec': 23, 'lossy': 27}, 'mixture_story': 15, 'mixture_n': 32, 'singleton_error': 0.04878048780487805, 'forbidden': 54, 'forbidden_n': 64, 'legal': 47, 'legal_n': 64, 'unknown_per_family': {'1': 0, '2': 0, '3': 0, '4': 1, '5': 3, '6': 2, '7': 1, '8': 1, '9': 1, '10': 0, '11': 1, '12': 2, '13': 0, '14': 2, '15': 0, '16': 0}, 'truth_struck_per_family': {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0, '6': 0, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0, '13': 0, '14': 0, '15': 0, '16': 0}, 'singleton_named': 82, 'dominant_named': 32, 'dominant_error': 0.28125, 'coverage': 0.8984375, 'pair_false_jurisdiction': {'1': 0.08928571428571429, '2': 0.03571428571428571, '3': 0.0625, '4': 0.044642857142857144, '5': 0.017857142857142856, '6': 0.008928571428571428, '7': 0.008928571428571428, '8': 0.008928571428571428}, 'wrong_strikes': 77, 'mean_allowed': 15.3984375}, '2': {'story': 97, 'n': 128, 'unknown': 12, 'named': 116, 'named_errors': 19, 'truth_struck': 0, 'empty_allowed': 0, 'excluded': 0, 'confidence_gap': 0.09191402905304136, 'ece5': 0.02918213882152339, 'cap_mass': 0.7068965517241379, 'high_conf_misses': 11, 'brier': 0.34350065453724965, 'per_family': {'1': 8, '2': 6, '3': 8, '4': 6, '5': 1, '6': 8, '7': 6, '8': 7, '9': 8, '10': 7, '11': 3, '12': 0, '13': 6, '14': 7, '15': 8, '16': 8}, 'per_surface': {'clean': 25, 'room': 25, 'padded-codec': 22, 'lossy': 25}, 'mixture_story': 17, 'mixture_n': 32, 'singleton_error': 0.10843373493975904, 'forbidden': 48, 'forbidden_n': 64, 'legal': 49, 'legal_n': 64, 'unknown_per_family': {'1': 0, '2': 1, '3': 0, '4': 0, '5': 4, '6': 0, '7': 0, '8': 1, '9': 0, '10': 0, '11': 2, '12': 2, '13': 2, '14': 0, '15': 0, '16': 0}, 'truth_struck_per_family': {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0, '6': 0, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0, '13': 0, '14': 0, '15': 0, '16': 0}, 'singleton_named': 83, 'dominant_named': 33, 'dominant_error': 0.30303030303030304, 'coverage': 0.890625, 'pair_false_jurisdiction': {'1': 0.044642857142857144, '2': 0.008928571428571428, '3': 0.08928571428571429, '4': 0.026785714285714284, '5': 0.017857142857142856, '6': 0.008928571428571428, '7': 0.017857142857142856, '8': 0.026785714285714284}, 'wrong_strikes': 67, 'mean_allowed': 15.4765625}}
- locks {'story_half1>=96': True, 'bark_half1>=5/8': False, 'bass_half1>=5/8': False, 'padded_half1>=20/32': True, 'story_half2>=96': True, 'bark_half2>=5/8': False, 'bass_half2>=5/8': False, 'padded_half2>=20/32': True, 'balance_mono>=0.80': True, 'alpha_feasible': True, 'ensemble_direction': True, 'tradeoff_numeric': False, 'tradeoff_brier': False, 'cap_mass<=0.25': False, 'hunt_fix_regression': True, 'inseparable<7': True}
- balance mono {'rate': 1.0, 'n': 256, 'lock': 0.8} inseparable 1

| arm | story/256 | unknown | truth-struck | brier |
|---|---|---|---|---|
| full-candidate | 198 | 26 | 0 | 0.3125857421963241 |
| ensemble-only | 205 | 6 | 0 | 0.30569049655849856 |
| ensemble+floor-no-conformal | 203 | 6 | 0 | 0.3043465038682844 |
| ensemble+conformal-no-floor | 200 | 19 | 0 | 0.31454406367641885 |
| no-distill-hand-predicates | 198 | 25 | 0 | 0.3111021968329901 |
| simple-average-combiner | 201 | 21 | 0 | 0.30968198685755366 |
| global-mini-only | 195 | 0 | 0 | 0.38937406600837055 |
| pair-mini-only | 203 | 11 | 0 | 0.31732002423926414 |
| extreme-floor-diagnostic | 83 | 134 | 165 | 0.8070986083130685 |
| single-mini+honesty | 184 | 20 | 0 | 0.43314671438835617 |
| no-oversample | 198 | 25 | 0 | 0.32613409276521776 |
| no-jurisdiction | 205 | 6 | 0 | 0.30569049655849856 |
| strict-conformal-no-dominant-multi | 152 | 91 | 0 | 0.42887817006297174 |
| YAMNet-shadow | 33 | 106 | 0 | None |
| rules-only | 42 | 125 | 0 | None |

Timing {} wall 321.5s burned registry `7eb3b0977691a6e7118c0dcb1e28fe5bbc99e2af8b144aa4cbd49d1d7146005f` hunt-fix True

Proof stays tuned-on-known / calibrated-on-fixtures. No blind/real/identity/words/gate-promotion/CORA claim. Repo v0.28.2.0 unchanged. Scored material burned for tuning; unscored splits unspent only if never produced.

Deviation timing: REPORT.json wall/timing are final resume segment
only (321.5s, checkpoint reuse). Total programme wall across first
run 4712.4s + mechanical-repair resumes ~365+295+321s ≈ 95 min.
Mechanical repairs (REPAIR.json): detail_extra None-confidence /
missing row keys crash after admission production, before locks;
resume same seed/checkpoints deterministic self-check reproduced
exactly (teacher125, proxy128, floor truth0), no redraw/tuning.
