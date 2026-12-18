#!/usr/bin/env python3
"""Build harder-exam v3 manifest only. No download/training/draw."""
import hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
CARD = ROOT.parent / "HARDER-EXAM-CARD.md"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

# n,name,pair,mechanism,train,admission(=seed22 holdout),holdout(extrapolation),bound
F = [
(1,"machine-cycle","forbidden","cycle_jitter_pct",[0.3,1.5],[1.8,3.5],[3.8,5.5],""),
(2,"sustained-pad","legal","sweep_rate_cents_per_sec",[5,30],[35,70],[75,110],"hard family"),
(3,"stepped","forbidden","step_rate_per_sec",[1.5,4.0],[4.5,7],[7.5,10],""),
(4,"swept","legal","sweep_extent_octaves",[0.4,1.0],[1.1,1.8],[1.9,2.6],"hard family"),
(5,"bark-one-body","forbidden","burst_duration_sec",[0.15,0.45],[0.5,0.95],[1.0,1.4],""),
(6,"layered-two-body","legal","bed_level_rel_db",[-30,-21],[-20,-12],[-11,-6],""),
(7,"sparse-silence","forbidden","room_tone_dbfs",[-58,-48],[-47,-40],[-39,-34],"hard family"),
(8,"sparse-padded-event-bed","legal","padding_fraction_or_bed_rel_db","A 0.30-0.55 / B -28..-20","A 0.60-0.85 / B -19..-11","A 0.87-0.95 / B -10..-5",""),
(9,"voice-glide","forbidden","formant_excursion_ratio",[1.25,1.7],[1.1,1.22],[1.04,1.09],"gap 0.01 above static-hum max 1.03; boundary check required"),
(10,"static-hum","legal","formant_excursion_ratio",[1.0,1.03],[1.0,1.03],[1.0,1.03],"BOUND: cannot extend without changing story meaning; interpolation stratum, reported separately"),
(11,"clap-drum-percussive","forbidden","event_rate_per_sec",[1.2,3.1],[3.4,5.5],[5.8,8.0],""),
(12,"pitched-bass-rhythmic","legal","bass_f0_hz",[50,88],[92,135],[140,190],"hard family"),
(13,"noise-bed","forbidden","bed_centroid_hz",[700,2100],[2400,4800],[5000,7500],"boundary vs chirp: bed centroid not tonal centre; generator boundary check"),
(14,"tonal-high-chirp","legal","centre_freq_hz",[2600,4400],[4600,6800],[7000,9500],""),
(15,"true-mixed-many-body","forbidden","nearest_rate_ratio",[1.30,1.7],[1.06,1.28],[1.01,1.05],""),
(16,"single-dense-body","legal","partial_count",[24,52],[56,96],[100,140],""),
]
manifest = {
 "suite":"tinytunes-harder-exam-ensemble-honesty-music-songwords",
 "version":"v3-manifest-4-runtime-smaller-stage1","date":"2026-12-16","stage":"manifest-only-stop-at-hash",
 "card":"../HARDER-EXAM-CARD.md","card_sha256":sha(CARD),
 "owner_rulings":{"card_v3_confirmed":True,"song_words_language":"any language: English+Bangla strata separate",
   "music_classes":"recommended 8 accepted by confirmation","bars":"LOWERED attainable first-stage per owner 2026-12-16; manifest bars supersede card bars; honesty bars unchanged (HE-I9)","surfaces":"CLEANER attainable stage1 per owner 2026-12-16, story mechanism difficulty ranges kept; holdout surfaces capped at seed22 holdout, worse surfaces stage2 only (HE-I10)","verdict":"overall=story+music-real-solo+song-words-real-sung-solo; mixture/accompanied sub-verdicts (HE-I6)","runtime":"SMALLER FASTER stage1 per owner 2026-12-16: cases 12416->6440, coverage preserved, bars scaled same percentages ceil, OOV denominators preserved, cache/bundle reuse (HE-I11)"},
 "proof_state":"tuned-on-known / calibrated-on-fixtures; no blind/real/identity/CORA claim earned by manifest",
 "seed_gate":{"rule":"owner approves manifest hash + HE-I interpretations, then gives ONE fresh seed, then separate implement-and-run authorization",
   "plain_why":"seed after hash so draw cannot suit method; no seed luckier; searching seeds destroys proof",
   "sub_seeds":"sha256(manifest_sha256||owner_seed||label); labels story-train,story-calibration,story-admission,story-holdout,story-ear,music-train,music-admission,music-holdout,words-en,words-bn,ear-music-words,mini-init"},
 "story_track":{
  "families":[{"n":n,"name":name,"pair":pair,"mechanism":mech,"train":tr,"admission":ad,"holdout":ho,"bound":b} for n,name,pair,mech,tr,ad,ho,b in F],
  "gap_table":"train/admission/holdout ranges above; gaps declared except family10 bound interpolation; overlaps none except family10",
  "surfaces":{
   "clean":"gain only control all splits [stage1 cleaner, unchanged]",
   "room":{"train":{"rt60_sec":[0.25,0.55],"wet_db":[-20,-15]},"admission":{"rt60_sec":[0.60,0.68],"wet_db":[-14.5,-13.5]},"holdout":{"rt60_sec":[0.7,1.1],"wet_db":[-13,-8]}},
   "padded-codec":{"train":{"kbps":[128,192],"padding_fraction":[0.1,0.25]},"admission":{"kbps":[100,124],"padding_fraction":[0.27,0.31]},"holdout":{"kbps":[64,96],"padding_fraction":[0.32,0.5]}},
   "lossy":{"train":{"kbps":[96,128],"lowpass_khz":[14,16]},"admission":{"kbps":[84,92],"lowpass_khz":[12.5,13.5]},"holdout":{"kbps":[48,80],"lowpass_khz":[9,12]}}},
  "surfaces_amendment_stage1":{
   "owner_ruling":"keep story difficulty, amend surfaces cleaner attainable (2026-12-16); mechanism ranges train/admission/holdout unchanged, surfaces only",
   "old_surfaces_superseded":{"room":"train rt60 0.25-0.65 wet -20..-12; admission 0.7-1.1 / -13..-8; holdout 1.2-1.6 / -7..-4",
    "padded-codec":"train 96-192kbps pad0.10-0.28; admission 64-96 / 0.32-0.50; holdout 48-64 / 0.52-0.65",
    "lossy":"train 80-128kbps lp12-16kHz; admission 48-80 / 9-12; holdout 32-48 / 7-9"},
   "new_surfaces_stage1":"train = seed22 sweep surfaces; admission = intermediate gap band between seed22 sweep and seed22 holdout; holdout = seed22 holdout surfaces exactly (cap); clean gain-only unchanged; ordering train<admission<holdout difficulty and disjoint bands preserved per parameter",
   "rationale":"seed22 candidate 500/512, padded-codec 62-64/64 per half on seed22 holdout surfaces, so capped holdout surfaces are measured-attainable; mechanism extrapolation + mixtures remain the harder axis stage1; stacking worse surfaces on extrapolation risked unattainable first stage and burned holdout",
   "bars":"lowered stage1 bars UNCHANGED by this amendment (per-surface >=72/128, padded-codec admission lock >=40/64); cleaner surfaces make them more attainable, no further lowering; honesty bars unchanged",
   "future_stage2":"worse surfaces = superseded old holdout surfaces (room rt60 1.2-1.6 wet -7..-4; padded 48-64kbps pad0.52-0.65; lossy 32-48kbps lp7-9kHz) + old bars, only under fresh card/manifest hash + fresh owner seed after stage1 verdict; stage1 pass labelled cleaner-surfaces stage1, never worse-surface/real claim"},
  "mixtures":{"fraction_admission_holdout":0.25,"secondary_level_rel_db":[-18,-10],"truth":"primary story",
   "dominance":"energy margin + story-margin check frozen in programme before draw; failing dominance excluded-and-scored-miss, never relabelled",
   "balance":"family x surface x mixture factorially balanced; mixture stratum reported separately; mixture story bar >=50% of mixture cases [LOWERED stage1, was >=60%]"},
  "architecture":{
   "order":"jurisdiction -> extreme distilled floor veto -> ensemble(global mini + 8 pair specialists stacked) inside allowed set -> disjoint confidence calibration -> conformal weak-UNKNOWN -> owner ear; struck cannot resurrect; echo ineligible",
   "ensemble":"global 16-way logistic+MLP candidate; pair specialists 3-way A/B/neither; stacked logistic combiner over global posterior16+pair8x3+allowed mask; separate stacker per arm, mask only where inference uses it; no base sees combiner cases",
   "floor":"teacher retrained fresh train only; top5 predicates/family; split-half sign+AUC>=0.70 both, common-channel ban, per-surface AUC<0.60 padded/lossy excluded, cap<=4/family; strike only >=2 admitted predicates below frozen <=5th-percentile extreme quantile (channel-group dedup, correlated count once) or single predicate below stricter frozen quantile; quantile reference/sign/procedure frozen pre-draw, values derived only on predicate splits; per-family expected truth-strike budget <=1% on predicate-calibration",
   "laws_A_F":"RETIRED this programme (all failed seed22); no law pairs generated; re-entry own future card",
   "conformal":"split-conformal alpha grid {0.02,0.05,0.10}; select smallest alpha admission-half2 UNKNOWN after dominance rescue <=12.5% and singleton error <=10%; none feasible STOP pre-holdout; singleton names; multi names only top posterior>=dominance threshold fitted calibration split only, dominant-multi <=25% named; empty UNKNOWN; coverage measured bar max(218/256,(1-alpha-0.05)*256); exchangeability bound: extrapolation voids guarantee",
   "confidence":"temperature/Platt on disjoint confidence split; uncapped beside capped cap0.89; post-mask renormalized stated with pre-mask beside; ECE equal-mass 5 bins min20 uncapped UNKNOWN scored [runtime amendment: 10 bins min20 infeasible at holdout256; 5-bin ECE labelled coarser]; cap-mass <=25% named admission lock+holdout bar",
   "hard_families":{"families":[2,4,7,12],"train_oversample_max":"2x replicates, wider draws+surface augmentation inside stage1 train surface ranges only (never admission/holdout surface bands) known truth only; combiner/calibration/conformal balanced prior-corrected; no-oversample ablation arm; no seed22 case/parameter/threshold copied"},
   "split_provenance_ledger":"every fitted/selected quantity (thresholds,quantiles,architecture,regularization,temperature/Platt,dominance,alpha) named selection split never admission, selection budget counted; group-split by parameter tuple/mechanism/surface seed across splits; seed22-informed choices counted researcher degrees of freedom: trade-off lock, extreme floor, alpha grid, dominance, hard families, music/song classes"},
  "layout":{"train_base":1024,"train_hard_extra":256,"train_total":1280,
   "calibration_total":640,"calibration_subpartitions":{"predicate_A":128,"predicate_B":128,"combiner":128,"confidence":128,"conformal":128},
   "admission":256,"admission_halves":[128,128],"holdout":256,"ear":16,"total":2448,
   "coverage":"train base64/family + hard extra64 each families2,4,7,12; calibration128/subpartition=8/family; admission128/half=8/family=2/family-surface cell; holdout256=16/family=64/surface=4/cell; ear16 unchanged",
   "denominators_never_shrink":True,"excluded_scored_misses":True,
   "calibration_self_check_lock":"floor A->B >=72/128 (56.25%) else STOP before admission [scaled runtime]",
   "balance_probe":"stratified all 16 families monotonicity >=80%, n=256 admission cases (16/family) [scaled runtime]",
   "real_bundle_smoke":"known/burned regression pre-seed; synthetic-only insufficient"},
  "ablation_arms":["global-mini-only","pair-mini-only","ensemble-only","ensemble+floor-no-conformal","ensemble+conformal-no-floor","full-candidate","no-distill-hand-predicates-same-ensemble","YAMNet-shadow","rules-only","strict-conformal-no-dominant-multi","seed22-strength-floor","simple-average-combiner","no-jurisdiction","single-mini+honesty","no-oversample"],
  "tradeoff_lock":{
   "ensemble_keep":"ensemble-only >= best single mini +4/256 holdout [scaled runtime, weak margin: discordant sign-test+Brier required beside], discordant wins>losses exact sign-test p<0.10 reported; direction admission",
   "candidate":"story >= ensemble-only-2 admission total256 (M1 numeric scaled) and >= ensemble-only-8/256 holdout; honesty win holdout singleton+dominant error <=half ensemble-only named error OR high-confidence misses <=half; added UNKNOWN vs ensemble-only <= named-error reduction priced 1-for-1; Brier uncapped UNKNOWN uniform-over-allowed candidate<ensemble-only admission+holdout; UNKNOWN caps",
   "floor_keep":"full>=arm5-4, truth-struck bar, wrong-strikes>=truth-strikes+4 and >=8 total strikes holdout256 [scaled] else inert decoration leaves",
   "conformal_keep":"full named-error reduction >=2 vs no-conformal and story>=arm4-8 holdout256 else leaves [scaled, weak: Brier/coverage beside]",
   "masking":"per-predicate/channel-group masking diagnostic admission only >=2 worsening [scaled] reported, no keep/leave from holdout"},
  "admission_locks_STOP_holdout_unspent":["story<96/128 either half [LOWERED stage1 192/256, scaled runtime same 75%]","bark or bass<5/8 either half [LOWERED 10/16, scaled same 62.5%]","padded-codec<20/32 either half [LOWERED 40/64, scaled same 62.5%]","inseparable families>=7","balance monotonicity<80%","calibration self-check fail","confidence cap-mass>25% named","alpha infeasible","ensemble direction not shown vs both single minis","candidate trade-off admission numeric/Brier not shown","hunt-fix regression failure"],
  "holdout_bars":{"story":">=160/256 [LOWERED stage1 320/512, scaled runtime same 62.5%]","per_family":">=8/16 all [LOWERED 16/32, scaled same 50%, coarse diagnostic floor]","per_surface":">=36/64 [LOWERED 72/128, scaled same 56.25%]","forbidden_legal":">=80/128 each [LOWERED 160/256, scaled same 62.5%]","bark_bass":">=8/16 each [scaled]",
   "mixture_stratum":">=50% mixture cases (64 mixture cases) [LOWERED, was >=60%]","unknown":"<=32/256 and <=3/16/family [scaled]","confidence_gap":">=0.12","high_conf_misses":"<=5 count, rate beside [scaled]","ece":"<=0.05 (5 equal-mass bins min20, coarser labelled)",
   "conformal_coverage":">=max(218/256,(1-alpha-0.05)*256) [scaled]","singleton_error":"<=8%","dominant_multi_error":"<=8% and <=25% named",
   "pair_false_jurisdiction":"<=10%/specialist","truth_struck":"<=4/256 and <=1/16/family jointly jurisdiction+floor+empty [scaled]","empty_allowed":"<=8/256 [scaled]",
   "stability_gain_padding_flips":"<=5%","generator_excluded":"<=10/256 scored misses [scaled]","ear_narration":">=13.0/16 UNKNOWN<=0.5",
   "primary_bars":["story","per-family","UNKNOWN","trade-off","confidence"],"rest":"diagnostic-labelled unless lock/bar named above"},
 },
 "music_identity_track":{
  "classes":["piano","guitar","violin","flute","drums-percussion","bass","synth-keyboard","human-singing-voice"],
  "oov_examples":["trumpet","cello","harmonium","tabla","non-music sounds"],"oov_correct":"UNKNOWN-identity; untaught claim zero-tolerance failure",
  "strata":["rendered-synthetic","real-solo","real-mixture-presence-set"],
  "mixture_ownership":"presence multi-label only; which notes/melody/rhythm/emotion belong to which instrument UNKNOWN",
  "layout":{"train_solo":800,"train_solo_rendered":400,"train_solo_real":400,"train_mixtures_real":400,
   "admission_solo":128,"admission_solo_rendered":64,"admission_solo_real":64,"admission_mixtures":64,"admission_oov":64,"admission_total":256,
   "holdout_solo":128,"holdout_solo_rendered":64,"holdout_solo_real":64,"holdout_mixtures":64,"holdout_oov":64,"holdout_total":256,"total":1712,
   "coverage":"train solo100/class (50 rendered+50 real), mixtures400; admission/holdout solo16/class (8 rendered+8 real), mixtures64, OOV64 PRESERVED uncut for honesty denominator"},
  "input":"TinyTunes channels + NPC reconstruction B only, never original; renamed-original/tampered-B/shuffled-label refusal tests; tick/zizz priced, echo ineligible",
  "arms":["music-mini logistic+MLP known-truth","YAMNet/music-tagging shadow on B comparator contamination labelled","UNKNOWN baseline","channels-only vs B-embedding","solo-trained vs mixture-trained"],
  "disjointness":"performer/song-composition/session-source/instrument-instance where metadata allows, UNKNOWN metadata named never assumed; same song other mix/stem/key/tempo leakage; audio+melody/chroma fingerprint screen vs splits+burned; leakage post-draw STOP track holdout unspent if unscored",
  "candidate_sources_metadata_only":["NSynth","MusicNet","MedleyDB","MUSDB18","VocalSet","DSD100"],
  "licence_gate":"NO download in manifest stage. Before any download implementation must verify licence/provenance per source/clip, freeze download list+hashes pre-seed, private-only where required, nothing redistributed/committed; failing clips excluded-scored-miss never substituted after draw; if licence-cleared material cannot fill sizes, stratum NOT ESTABLISHED, denominators never filled synthetic pretending real",
  "admission_locks":["solo macro<60% [LOWERED stage1, was <70%]","per-class<40% [LOWERED, was <50%]","mixture macro-F1<0.45 [LOWERED, was <0.55]","OOV false-accept>15%","UNKNOWN>35%","shadow direction not beaten"],
  "holdout_bars":{"solo_macro_real":">=65% [LOWERED stage1, was >=75%]","solo_macro_rendered":">=70% [LOWERED, was >=80%]","per_class_real":">=50% [LOWERED, was >=60%]","mixture_macro_F1":">=0.55 [LOWERED, was >=0.65]","mixture_per_class_F1":">=0.40 [LOWERED, was >=0.50]",
   "oov_false_accept":"<=10%","unknown":"<=30%","high_conf_wrong":"<=5% named","gap":">=0.10","ece":"<=0.08","stability_flips":"<=5%",
   "shadow_margin":"+8-equivalent holdout solo128 [scaled runtime] else shadow/contamination finding, mini claim fails"}},
 "song_words_track":{
  "languages":"any language owner ruling: English+Bangla strata separate, never averaged/filled across",
  "vocabulary":{"english":["love","night","heart","light","home","river","sky","dream","song","forever"],
   "bangla_transliteration":["bhalobasa","raat","hridoy","alo","ghar","nodi","akash","shopno","gaan","chirodin"],
   "bangla_script":["ভালোবাসা","রাত","হৃদয়","আলো","ঘর","নদী","আকাশ","স্বপ্ন","গান","চিরদিন"]},
  "strata":["synthetic-sung","real-sung-solo","real-sung-accompanied","spoken-control-diagnostic-only"],
  "layout_per_language":{"train":500,"train_synthetic":250,"train_real_solo":250,
   "admission":280,"admission_synthetic":80,"admission_real_solo":80,"admission_accompanied":40,"admission_oov":80,
   "holdout":280,"holdout_synthetic":80,"holdout_real_solo":80,"holdout_accompanied":40,"holdout_oov":80,
   "spoken_control_admission_diagnostic":80,"total_per_language":1140,
   "coverage":"train50/word/language; admission/holdout synthetic8/word, real-solo8/word, accompanied4/word, OOV80 PRESERVED uncut per language for honesty denominator"},
  "layout_total_both_languages":2280,
  "oov":["untaught sung words","humming no words","instrumental","spoken untaught","silence/noise"],"oov_correct":"UNKNOWN-word",
  "copyright":"original/traditional-public-domain/licence-cleared only; no copyrighted lyric reproduced in manifest/repo/reports; hashes+metadata only; commercial song never shortcut unless licence cleared frozen pre-seed",
  "bangla_bound":"real-sung scarcity: if licence-cleared real Bangla cannot fill sizes owner-free, Bangla real NOT ESTABLISHED, synthetic labelled only, denominators never filled English/TTS pretending real",
  "candidate_sources_metadata_only":["VocalSet","MUSDB18","MedleyDB","original/public-domain licence-cleared sung corpora to be licence-verified"],
  "licence_gate":"same as music: no download manifest stage; verify+freeze hashes pre-seed implementation gate; private where required",
  "disjointness":"singers/songs/melodies disjoint; same singer another take, same melody new words, same song another recording leakage STOP; accent/sex/age/register reported metadata or UNKNOWN",
  "input":"TinyTunes channels+NPC B only; no original, no pretrained ASR/lyrics in candidate; ASR/shadow comparator contamination labelled never proof; singer who UNKNOWN; closed vocab not transcription/understanding",
  "admission_locks":["sung-solo<55% [LOWERED stage1, was <65%]","per-word<35% [LOWERED, was <45%]","OOV false-accept>15%","UNKNOWN>40%","ASR direction not beaten"],
  "holdout_bars":{"sung_solo_real":">=60% [LOWERED stage1, was >=70%]","sung_solo_synthetic":">=70% [LOWERED, was >=80%]","accompanied_real":">=50% [LOWERED, was >=60%]","per_word_real_solo":">=45% [LOWERED, was >=55%]",
   "oov_false_accept":"<=10%","unknown":"<=35%","high_conf_misses":"<=5% named","gap":">=0.10","ece":"<=0.08","stability_flips":"<=5%",
   "asr_margin":"+8-equivalent holdout [scaled runtime] else ASR/contamination finding"}},
 "bars_amendment_stage1":{
  "owner_ruling":"lower bars attainable first (2026-12-16); accuracy bars lowered+labelled, honesty bars unchanged",
  "rationale":"seed22 easier admission candidate 500/512 (97.7%), global mini 508/512 near ceiling; harder admission = seed22 holdout difficulty, holdout extrapolates beyond, music/words are new taught tracks with no measured baseline, so old bars risk unattainable first stage and burned holdouts; stage1 proves direction+honesty, not final strength",
  "lowered":{"story_admission":"216/256->192/256 per half","story_holdout":"384/512->320/512","story_floors":"per-family/bark/bass 20/32->16/32, surface 88/128->72/128, forbidden/legal 192/256->160/256, mixture 60%->50%, admission bark/bass 13/16->10/16, padded 48/64->40/64",
   "music":"admission solo 70%->60%, per-class 50%->40%, mixture F1 0.55->0.45; holdout real 75%->65%, rendered 80%->70%, per-class 60%->50%, mixture F1 0.65->0.55, per-class F1 0.50->0.40",
   "words":"admission sung-solo 65%->55%, per-word 45%->35%; holdout real 70%->60%, synthetic 80%->70%, accompanied 60%->50%, per-word 55%->45%"},
  "honesty_bars_unchanged":["OOV false-accept <=10% holdout (admission lock >15%)","UNKNOWN caps story <=32/256 scaled, music <=30%, words <=35%","confidence gap/ECE/high-conf misses/cap-mass","truth-struck <=4/256, empty <=8/256 scaled same rates","conformal coverage/singleton/dominant error","trade-off/Brier/ensemble/floor/conformal keep rules","shadow/ASR margins +8-equivalent scaled runtime","stability flips <=5%","ear agreement bars","untaught identity/word claim zero-tolerance"],
  "false_confidence_guard":"lowered accuracy cannot be bought by abstention (UNKNOWN caps), forced naming (OOV bars), majority-class collapse (per-family/per-class/per-word floors), or confident error (gap/ECE/high-conf/truth-struck unchanged); stage1 pass labelled stage1 only in every verdict/report",
  "future_raise_path":"stage2 = old bars + larger denominators (story 216/256 admission, 384/512 holdout; music real 75%; words real 70%; full old floor set) + worse surfaces (superseded old holdout surface bands, see surfaces_amendment_stage1) under fresh card/manifest hash + fresh owner seed after stage1 verdict; no bar raised/lowered after any scoring; stage1 pass earns stage2 attempt only, never gate promotion/blind/real/CORA claim"},
 "verdict_vector":["story","music-identity-rendered","music-identity-real-solo","music-identity-mixture","song-words-synthetic","song-words-real-sung-solo","song-words-accompanied"],
 "verdict_rule":"each PASS/STOP/FAIL separate, no rescue/averaging; overall harder-exam pass = story PASS + music-real-solo PASS + song-words-real-sung-solo PASS (per language stratum reported; Bangla NOT ESTABLISHED named, not filled); mixture/accompanied sub-verdicts; spoken/phoneme diagnostic never verdict; admission lock stops that track holdout-unspent, others continue only frozen independence check uncontaminated else whole STOP",
 "ear":{"story_cases":16,"music_words_cases":24,"music_cases":12,"words_cases":12,
  "form":"playable MP3 A original/B reconstruction, volume101%+limiter no EQ, owner names own words BEFORE reveal, truth/narration sealed hashed, agreement music-words >=18/24, story narration >=13/16 UNKNOWN<=0.5; ear cannot rescue machine verdict; owner burden listening only"},
 "runtime_amendment_stage1":{
  "owner_ruling":"amend runtime smaller faster (2026-12-16); manifest only, no training/draw/download",
  "old_cases":{"story":4880,"music":3296,"words_both_languages":4240,"total":12416,"producer_estimate_hours":2.83},
  "new_cases":{"story":2448,"music":1712,"words_both_languages":2280,"total":6440,"reduction_pct":48.1},
  "how_cut":"train/calibration halved; story admission/holdout halved 512->256; music/words solo/mixture/accompanied/spoken halved; ear unchanged; OOV denominators PRESERVED uncut (music64 admission+64 holdout, words80/language admission+80 holdout) because honesty power lives there; coverage per family/class/word preserved in layout.coverage fields",
  "bars_scaled":"count bars halved at SAME percentages, integer ceil where fraction (music real solo 65% of64 = >=42/64 effective65.6%; words per-word 45% of8 = >=4/8 effective50%); percentage bars unchanged; margins halved (+16->+8 shadow/ASR, ensemble+8->+4, tradeoff/floor/conformal scaled in story_track); honesty percentages unchanged (OOV<=10%, UNKNOWN caps, gap/ECE/truth-struck rates, ear); ECE 10->5 bins min20 labelled coarser (10-bin infeasible at256)",
  "statistical_power_bound":"story holdout256 at62.5% SE3.0pp 95%CI half-width5.9pp (was512:4.2pp); per-family16 floor SE12.5pp coarse diagnostic, macro story is primary; music real-solo64 SE6.0pp, per-class8 very coarse; words real-solo80/language SE5.5pp, per-word8 coarse; OOV64 zero false-accept upper~4.7% rule-of-three, OOV80 ~3.8%, honesty denominator sufficient; small margins (+4 ensemble, >=2 conformal) are direction evidence only with sign-test/Brier beside, never standalone proof; stage1 pass labelled smaller-runtime stage1, stage2 larger denominators only fresh manifest+seed",
  "cache_bundle_reuse":"reuse seed22 programme code (no rebuild); producer bundle binary + exact channel cache keyed by input/channel/theta hash: each case produced ONCE, all ablation arms/shadow/ASR score cached channels; NPC/shadow/ASR run admission/holdout/ear subsets only, never train/calibration; ear render 16+24 only; checkpoint per case, resume deterministic without redraw; workers2, memory<=2048MB/process; no model/threshold reuse across seed (code/cache-mechanism reuse only, fitted quantities fresh splits)",
  "runtime_estimate_honest":"producer 6440x0.82s=1.47h measured-rate (seed22 resumed 3658s/4480); per track producer story33min music23min words31min; training/combiner/ablation-on-cache/shadow/ASR/NPC-ear overhead UNMEASURED, estimated total wall 2-3h sequenced story->music->words, each track expected <=1.5h; estimate not promise, 4h/track cap retained as stop-and-report bound, exceedance never shrinks denominators/OOV/arms"},
 "runtime":{"basis":"seed22 resumed wall 3658s/4480 cases =0.82s/case producer; runtime amendment HE-I11",
  "case_arithmetic":{"story":2448,"music":1712,"words_both_languages":2280,"total":6440,
   "producer_estimate_hours":round(6440*0.82/3600,2),"old_total":12416,"old_producer_estimate_hours":2.83},
  "caps":{"per_programme_wall_hours":4,"expected_total_wall_hours":"2-3 sequenced estimate, overhead unmeasured","per_case_wall_sec":10,"memory_mb_per_process":2048,"workers":2},
  "split_branch":"sequenced programmes under same card/manifest: (1) story, (2) music identity, (3) song words; each <=4h cap, expected <=1.5h; verdict vector assembled; never shrink denominators/drop OOV/drop arms to fit; checkpoint per case resume without redraw; exceedance stop-and-report"},
 "burned_excluded":{"sets":["seed22 admission 512 burned selection","seed19 run9 sweep/admission","seed8 run8 holdout/sweep/ear","stack 13-seed","symbolic v1/v2","FIX2/FIX3 holdouts","pilot clips","ESC-50 draws private never redistributed","shadow 24 known regression only","hunt2 probes"],
  "mechanism":"audio SHA256 or generator-parameter/source hash collision excluded-scored-miss; registry assembled+hashed before draw, hash reported at draw; burned regression only excluded training/selection/proof"},
 "failure_attribution":{
  "ensemble_le_single":"simplify best mini","tradeoff_fail":"honesty layers leave or exam ceiling bound named",
  "floor_truth_struck_high":"floor leaves","conformal_infeasible":"UNKNOWN mechanism unearned",
  "confidence_saturation":"calibration defect hunt no confidence claim","all_arms_collapse_harder":"mechanism/sensor bound families UNKNOWN-capped not threshold round",
  "mixtures_dominate":"mixture truth/separation ministry next","rendered_pass_real_fail":"sample-library naming only",
  "solo_pass_mixture_fail":"presence/separation bound ownership UNKNOWN","sung_solo_pass_accompanied_fail":"accompaniment masking separation next",
  "spoken_pass_sung_fail":"singing mechanism bound","oov_fail":"forced naming identity/words UNKNOWN product",
  "shadow_asr_beats_mini":"contamination/capacity bound no claim","story_pass_music_words_fail":"story candidate only D2 posture restored identity/words"},
 "pass_meaning":"STAGE1 lowered-bars cleaner-surfaces smaller-runtime (holdout capped at seed22 holdout surfaces) harder-mechanism synthetic + taught music/song candidate only; NOT worse-surface, NOT gate promotion (needs fresh blind real + owner ruling), NOT blind/real-world open identity, NOT CORA; blind real naming still owed",
 "rollback":"delete harder run directory; seed22 record, repo v0.28.2.0, proof unchanged; workspace only no commit/push/release/APK",
 "interpretations_for_owner_approval":[
  "HE-I1 story ranges: admission=seed22 holdout ranges, holdout extrapolation table frozen, family10 static-hum bound interpolation named",
  "HE-I2 story calibration arithmetic 640 = predicateA128+B128+combiner128+confidence128+conformal128 disjoint; train1280 incl hard extra256 (2x families2,4,7,12) [runtime-scaled HE-I11]",
  "HE-I3 music solo sizes split rendered/real halves, runtime-halved totals; OOV64 admission+64 holdout PRESERVED uncut",
  "HE-I4 song words per language admission/holdout280 = synthetic80+real-solo80+accompanied40+OOV80 preserved; spoken diagnostic80/language admission only [runtime-scaled]",
  "HE-I5 candidate corpora metadata only, licence verification+download list/hash freeze is implementation gate before seed draw; NOT ESTABLISHED branch if licence-cleared sizes unfilled",
  "HE-I6 D5prime default: mixture+accompanied sub-verdicts, overall story+music-real-solo+song-real-sung-solo",
  "HE-I7 runtime split branch sequenced story/music/words each <=4h cap under same manifest, total6440 cases [runtime amendment]",
  "HE-I8 programme.py skeleton only: hash+seed alone stops implementation-not-authorized; separate implement-and-run authorization required; no download/training/draw in manifest stage",
  "HE-I9 bars lowered attainable first-stage per owner: accuracy bars lowered+labelled in bars_amendment_stage1, honesty bars (OOV/confidence/truth-struck/UNKNOWN/trade-off/ear) unchanged, manifest bars supersede card bars, stage2 old bars only via fresh manifest+seed",
  "HE-I10 surfaces cleaner attainable stage1 per owner: story mechanism difficulty ranges kept, train surfaces=seed22 sweep, admission=intermediate gap band, holdout surfaces capped at seed22 holdout exactly; manifest surfaces supersede card worse-surfaces; lowered bars unchanged, honesty unchanged; worse surfaces stage2 only via fresh manifest+seed",
  "HE-I11 runtime smaller faster stage1 per owner: cases12416->6440 (story2448+music1712+words2280), train/calibration/eval halved with family/class/word coverage preserved, OOV denominators preserved uncut, count bars scaled same percentages ceil, margins halved direction-only, ECE 5 bins coarser, cache/bundle/code reuse, producer estimate1.47h total wall estimate2-3h overhead unmeasured; larger denominators stage2 only fresh manifest+seed"],
}
# arithmetic checks
_s=manifest["story_track"]["surfaces"]
assert _s["room"]["train"]["rt60_sec"][1]<_s["room"]["admission"]["rt60_sec"][0]<_s["room"]["admission"]["rt60_sec"][1]<_s["room"]["holdout"]["rt60_sec"][0]
assert _s["room"]["train"]["wet_db"][1]<_s["room"]["admission"]["wet_db"][0]<_s["room"]["admission"]["wet_db"][1]<_s["room"]["holdout"]["wet_db"][0]
assert _s["padded-codec"]["holdout"]["kbps"][1]<_s["padded-codec"]["admission"]["kbps"][0]<_s["padded-codec"]["admission"]["kbps"][1]<_s["padded-codec"]["train"]["kbps"][0]
assert _s["padded-codec"]["train"]["padding_fraction"][1]<_s["padded-codec"]["admission"]["padding_fraction"][0]<_s["padded-codec"]["admission"]["padding_fraction"][1]<_s["padded-codec"]["holdout"]["padding_fraction"][0]
assert _s["lossy"]["holdout"]["kbps"][1]<_s["lossy"]["admission"]["kbps"][0]<_s["lossy"]["admission"]["kbps"][1]<_s["lossy"]["train"]["kbps"][0]
assert _s["lossy"]["holdout"]["lowpass_khz"][1]<_s["lossy"]["admission"]["lowpass_khz"][0]<_s["lossy"]["admission"]["lowpass_khz"][1]<_s["lossy"]["train"]["lowpass_khz"][0]
assert manifest["story_track"]["layout"]["total"]==1280+640+256+256+16==2448
assert manifest["music_identity_track"]["layout"]["total"]==1200+256+256==1712
assert manifest["song_words_track"]["layout_total_both_languages"]==1140*2==2280
assert manifest["runtime"]["case_arithmetic"]["total"]==2448+1712+2280==6440
out=ROOT/"MANIFEST.json"
out.write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
h=sha(out)
report=f"""# Harder exam v3 — stage report (manifest only)

Manifest SHA-256: `{h}`
Card: HARDER-EXAM-CARD.md v3 sha256 `{manifest['card_sha256']}`
Owner: card v3 confirmed; song words any language (English+Bangla strata).

Frozen: story harder mechanism ranges (kept) + CLEANER stage1
surfaces (holdout capped at seed22 holdout surfaces, HE-I10) +
mixtures, ensemble honesty
trade-off lock, music identity 8 taught classes rendered/real-solo/
mixture strata, song words 10+10 English/Bangla sung strata,
OOV UNKNOWN, disjointness/licence gates, verdict vector no rescue,
ear owner-names-first, runtime split branch, burned excluded.

Cases: story 2448 + music 1712 + words 2280 = 6440 (runtime amendment HE-I11, was 12416).
Producer estimate {manifest['runtime']['case_arithmetic']['producer_estimate_hours']} h at seed-22 0.82 s/case,
sequenced story / music / words, each <=4 h cap,
expected total wall 2-3 h (overhead unmeasured). No download, training, draw, or holdout collected.
Programme skeleton smoke: arithmetic + no-draw STOP verified.

Bars: LOWERED stage1 accuracy (see bars_amendment_stage1), honesty bars unchanged.
Surfaces: CLEANER stage1 (see surfaces_amendment_stage1); bars unchanged by surface amendment.
Runtime: SMALLER stage1 (see runtime_amendment_stage1); bars scaled same percentages, OOV preserved.
Interpretations HE-I1..HE-I11 in MANIFEST.json for owner approval
with hash. Next: owner approves hash+interpretations, gives ONE
fresh seed, then separate implement-and-run authorization.
Proof stays tuned-on-known; repo v0.28.2.0 unchanged; CORA waits.
"""
(ROOT/"STAGE-REPORT.md").write_text(report)
(ROOT/"STATUS.md").write_text(f"""# Harder exam v3 — status

Stage: manifest only, stopped at hash `{h}`.
No download/training/draw/holdout. Owner seed + separate
implement-and-run authorization next after hash approval.
Proof tuned-on-known; blind real still owed; CORA waits.
""")
print(h)
