//! Single-process producer bundle for the displacement prototype
//! (workspace only). One process per case produces, from one owned
//! decode: comparator A naming, comparator B (frozen FIX3) naming,
//! candidate C core + connections=all + naming + stereo +
//! fingerprint + .ttp (frozen frame-choice rule) + .ttml, NPC
//! rebuild from the quantized .ttp round-trip, and re-analysis
//! (core + naming) of the rebuilt audio. Evidence ministry dropped
//! per manifest amendment. Views replicate the multi-process Rust
//! path exactly, including f32 file round-trip rounding and
//! channel conversion, so consumed fields match the reference
//! modes (parity-gated on smoke fixtures).
use crate::connections::{build_connections, picture_rows as connections_rows};
use crate::dec_wav_flac::{decode_wav_flac, discard_unknowns_json, resample, Decoded};
use crate::ml::ml_export;
use crate::step4::{
    decode_partials, encode_partials_bundle, load_partials, save_partials, write_float_wav, SEED,
};
use crate::step6::{
    fingerprint_json, json_quote, naming_json, npc_proof_markdown, npc_proof_report, parse_json,
    stereo_json, Json,
};
use crate::*;
use std::time::Instant;

fn sanitize(samples: &mut [f64]) {
    for v in samples.iter_mut() {
        if !v.is_finite() {
            *v = 0.0;
        } else if *v > 4.0 {
            *v = 4.0;
        } else if *v < -4.0 {
            *v = -4.0;
        }
    }
}

/// f32 file round-trip rounding + sanitise, as read_f32 in main.
fn f32_round(samples: &[f64]) -> Vec<f64> {
    let mut out: Vec<f64> = samples.iter().map(|v| *v as f32 as f64).collect();
    sanitize(&mut out);
    out
}

pub fn decode_any(bytes: &[u8]) -> Result<Decoded, String> {
    if let Some(d) = decode_wav_flac(bytes)? {
        return Ok(d);
    }
    if crate::dec_mp3::is_owned_mp3(bytes) {
        let d = crate::dec_mp3::decode_mp3(bytes)?;
        return Ok(Decoded {
            channels: d.channels,
            sample_rate: d.sample_rate,
            decoder: "tinytunes-mp3",
            discards_json: d.discards_json,
            report_json: d.report_json,
        });
    }
    if crate::dec_aac::is_mp4(bytes) {
        let d = crate::dec_aac::decode_mp4_aac(bytes)?;
        return Ok(Decoded {
            channels: d.channels,
            sample_rate: d.sample_rate,
            decoder: "tinytunes-aac",
            discards_json: d.discards_json,
            report_json: d.report_json,
        });
    }
    if let Err(e) = crate::dec_mp3::decode_mp3(bytes) {
        if e.starts_with("FALLBACK:") {
            return Err(e);
        }
    }
    if let Err(e) = crate::dec_aac::decode_mp4_aac(bytes) {
        if e.starts_with("FALLBACK:") {
            return Err(e);
        }
    }
    Err("FALLBACK: format not owned by TinyTunes yet; FFmpeg fallback required".into())
}

/// Channel conversion + resample exactly as decode mode, then the
/// f32 round-trip the multi-process path applied via .f32 files.
fn view(channels: &[Vec<f64>], sample_rate: u32, rate: u32, target: usize) -> Vec<Vec<f64>> {
    let mut chan = channels.to_vec();
    if chan.len() != target {
        if target == 1 {
            let n = chan[0].len();
            if chan.len() == 2 {
                let k = 1.0 / 2.0f64.sqrt();
                chan = vec![(0..n).map(|i| k * (chan[0][i] + chan[1][i])).collect()];
            } else {
                let k = 1.0 / chan.len() as f64;
                chan = vec![(0..n)
                    .map(|i| k * chan.iter().map(|c| c[i]).sum::<f64>())
                    .collect()];
            }
        } else if target == 2 {
            if chan.len() == 1 {
                let k = 1.0 / 2.0f64.sqrt();
                let c: Vec<f64> = chan[0].iter().map(|v| v * k).collect();
                chan = vec![c.clone(), c];
            } else {
                chan.truncate(2);
            }
        } else {
            chan.truncate(target);
            while chan.len() < target {
                chan.push(vec![0.0; chan[0].len()]);
            }
        }
    }
    let resampled: Vec<Vec<f64>> = chan.iter().map(|c| resample(c, sample_rate, rate)).collect();
    let n = resampled.iter().map(|c| c.len()).min().unwrap_or(0);
    resampled.iter().map(|c| f32_round(&c[..n])).collect()
}

pub struct CoreOut {
    pub json: String,
    pub rows: Vec<Vec<f64>>,
    pub freqs: Vec<f64>,
    pub pitch: Vec<Option<f64>>,
    pub timeline: Vec<(f64, f64, f64, f64)>, // rms_db, bass, mid, treble
}

/// Core analysis JSON, byte-identical to the binary core mode
/// (same code path, in-process).
pub fn core_json(samples: &[f64]) -> CoreOut {
    let duration = samples.len() as f64 / SAMPLE_RATE as f64;
    let window = (SAMPLE_RATE as f64 * WINDOW_SECONDS) as usize;
    let freqs = picture_frequencies();
    let coeffs = picture_coefficients(&freqs);
    let pk_coeffs = peakiness_coefficients(&freqs);
    let mut filters = BandFilters::new();
    let mut framer = MelodyFramer::new();
    let mut sub_energies: Vec<[f64; 8]> = Vec::new();
    let mut starts: Vec<f64> = Vec::new();
    let mut start_sec = 0.0f64;
    let mut windows_json: Vec<String> = Vec::new();
    let mut frames: Vec<Frame> = Vec::new();
    let mut energies: Vec<f64> = Vec::new();
    let mut picture_rows: Vec<Vec<f64>> = Vec::new();
    let mut peakiness_rows: Vec<Vec<f64>> = Vec::new();
    let mut peak_position_rows: Vec<Vec<f64>> = Vec::new();
    let mut durations: Vec<f64> = Vec::new();
    let mut timeline: Vec<(f64, f64, f64, f64)> = Vec::new();
    for chunk in samples.chunks(window) {
        let (bands, sum_sq, sub_rms) = filters.process_window(chunk);
        let row = picture_row(chunk, &coeffs);
        let (pk_row, pos_row) = peakiness_and_position_row(chunk, &pk_coeffs);
        peakiness_rows.push(pk_row);
        peak_position_rows.push(pos_row);
        picture_rows.push(row.clone());
        framer.push_window(chunk);
        sub_energies.push(sub_rms);
        durations.push(chunk.len() as f64 / SAMPLE_RATE as f64);
        starts.push((start_sec * 1000.0).round_ties_even() / 1000.0);
        start_sec += chunk.len() as f64 / SAMPLE_RATE as f64;
        let rms_db = if sum_sq > 0.0 {
            20.0 * (sum_sq / chunk.len() as f64).sqrt().log10()
        } else {
            -140.0
        };
        energies.push(rms_db);
        timeline.push((round_dp(rms_db, 2), bands.bass, bands.mid, bands.treble));
        frames.push(Frame {
            start_sec: starts[starts.len() - 1],
            end_sec: round_dp(start_sec, 3),
            rms_db: round_dp(rms_db, 2),
            bands,
            onset: false,
        });
        windows_json.push(format!(
            "{{\"bands\":{{\"bass\":{},\"mid\":{},\"treble\":{}}},\"rms_db\":{:.2},\"sub_rms\":[{}],\"picture\":[{}]}}",
            bands.bass,
            bands.mid,
            bands.treble,
            rms_db,
            sub_rms.iter().map(|v| format!("{:.6}", v)).collect::<Vec<_>>().join(","),
            row.iter().map(|v| format!("{}", v)).collect::<Vec<_>>().join(",")
        ));
    }
    let (pitch_hz, source, contested) = framer.finish();
    let (primary_beats, _) =
        detect_onsets_gap(&sub_energies, &starts, ONSET_MIN_GAP_SEC, Some(&durations));
    let (fast_beats, _) =
        detect_onsets_gap(&sub_energies, &starts, ONSET_FAST_MIN_GAP_SEC, Some(&durations));
    let (ultra_beats, _) =
        detect_onsets_gap(&sub_energies, &starts, ONSET_ULTRA_MIN_GAP_SEC, Some(&durations));
    let (selected, tempo_bpm, tempo_window) =
        select_beats(&primary_beats, duration, Some(&fast_beats), Some(&ultra_beats));
    let beats: Vec<f64> = selected.to_vec();
    for beat in &beats {
        let index = (*beat / WINDOW_SECONDS) as usize;
        if index < frames.len() {
            frames[index].onset = true;
        }
    }
    let spans = build_sections(&energies);
    let sections: Vec<(f64, f64, &'static str)> = spans
        .iter()
        .map(|&(a, b, label)| (frames[a].start_sec, frames[b - 1].end_sec, label))
        .collect();
    let arc = build_arc_beats(&frames, &spans, Some(&beats));
    let (harmonic_fractions, overall_harmonic) = separation(&picture_rows);
    let timbre_result = timbre(&picture_rows, &freqs);
    let flat_pk: Vec<f64> = peakiness_rows.iter().flatten().cloned().collect();
    let pk_median = if flat_pk.is_empty() {
        None
    } else {
        let mut sorted = flat_pk.clone();
        sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
        let n = sorted.len();
        Some(round_dp(
            if n % 2 == 1 {
                sorted[n / 2]
            } else {
                (sorted[n / 2 - 1] + sorted[n / 2]) / 2.0
            },
            2,
        ))
    };
    let (check_passed, checks) =
        self_check(&frames, duration, &beats, &sections, &arc, &freqs, &picture_rows);
    let tempo_window_rounded = tempo_window.map(|(a, b)| (round_dp(a, 2), round_dp(b, 2)));
    let (unknowns, unknowns_timeline) = build_unknowns(
        &frames,
        duration,
        &beats,
        tempo_bpm,
        tempo_window_rounded,
        &sections,
        &freqs,
        &picture_rows,
    );
    let dyn_range = dynamic_range_db(&energies);
    let opt = |v: Option<f64>| v.map(|x| format!("{}", x)).unwrap_or_else(|| "null".into());
    let opt_list = |vs: &[Option<f64>]| vs.iter().map(|v| opt(*v)).collect::<Vec<_>>().join(",");
    let esc = |t: &str| t.replace('\\', "\\\\").replace('"', "\\\"");
    let texture_json = format!(
        "{{\"separation\":{{\"window_sec\":{},\"harmonic_fraction\":[{}],\"overall_harmonic_fraction\":{}}},\"timbre\":{{\"window_sec\":{},\"centroid_hz\":[{}],\"flatness\":[{}],\"rolloff_hz\":[{}],\"median_centroid_hz\":{},\"median_flatness\":{},\"median_rolloff_hz\":{}}}}}",
        WINDOW_SECONDS,
        harmonic_fractions.iter().map(|f| format!("{}", round_dp(*f, 3))).collect::<Vec<_>>().join(","),
        opt(overall_harmonic.map(|v| round_dp(v, 3))),
        WINDOW_SECONDS,
        opt_list(&timbre_result.centroid_hz),
        opt_list(&timbre_result.flatness),
        opt_list(&timbre_result.rolloff_hz),
        opt(timbre_result.median_centroid_hz),
        opt(timbre_result.median_flatness),
        opt(timbre_result.median_rolloff_hz),
    );
    let rows_json = |rows: &[Vec<f64>]| {
        rows.iter()
            .map(|r| format!("[{}]", r.iter().map(|v| format!("{}", v)).collect::<Vec<_>>().join(",")))
            .collect::<Vec<_>>()
            .join(",")
    };
    let peakiness_json = format!(
        "{{\"window_sec\":{},\"windows\":[{}],\"peak_position_windows\":[{}],\"median\":{}}}",
        WINDOW_SECONDS,
        rows_json(&peakiness_rows),
        rows_json(&peak_position_rows),
        opt(pk_median),
    );
    let sections_json = sections
        .iter()
        .map(|(a, b, label)| {
            format!(
                "{{\"start_sec\":{},\"end_sec\":{},\"label\":\"{}\",\"section_basis\":\"loudness\",\"naming_story\":[],\"story\":\"{} loudness section; naming not run; musical structure UNKNOWN\"}}",
                a, b, label, label
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let arc_json = arc
        .iter()
        .map(|p| {
            format!(
                "{{\"index\":{},\"start_sec\":{},\"end_sec\":{},\"duration_sec\":{},\"label\":\"{}\",\"mean_rms_db\":{},\"peak_rms_db\":{},\"bands\":{{\"bass\":{},\"mid\":{},\"treble\":{}}},\"onset_count\":{},\"onsets_per_minute\":{},\"change_db\":{},\"bass_change\":{}}}",
                p.index, p.start_sec, p.end_sec, p.duration_sec, p.label, p.mean_rms_db,
                p.peak_rms_db, p.bands.bass, p.bands.mid, p.bands.treble, p.onset_count,
                p.onsets_per_minute, opt(p.change_db), opt(p.bass_change),
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let checks_json = checks
        .iter()
        .map(|c| {
            format!(
                "{{\"name\":\"{}\",\"passed\":{},\"detail\":\"{}\"}}",
                c.name,
                c.passed,
                esc(&c.detail)
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let unknowns_json = unknowns
        .iter()
        .map(|u| {
            format!(
                "{{\"topic\":\"{}\",\"what\":\"{}\",\"evidence\":\"{}\"}}",
                u.topic,
                esc(&u.what),
                esc(&u.evidence)
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let unknowns_timeline_json = unknowns_timeline
        .iter()
        .map(|(start, kinds)| {
            format!(
                "{{\"start_sec\":{},\"unknowns\":[{}]}}",
                start,
                kinds.iter().map(|k| format!("\"{}\"", k)).collect::<Vec<_>>().join(",")
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    let structure_json = format!(
        "{{\"sections\":[{}],\"arc\":[{}],\"dynamic_range_db\":{},\"self_check\":{{\"passed\":{},\"checks\":[{}]}},\"unknowns\":[{}],\"unknowns_timeline\":[{}]}}",
        sections_json, arc_json, dyn_range, check_passed, checks_json, unknowns_json,
        unknowns_timeline_json,
    );
    let tempo_json = match tempo_bpm {
        Some(t) => t.to_string(),
        None => "null".to_string(),
    };
    let tempo_window_json = match tempo_window {
        Some((a, b)) => format!("[{:.2},{:.2}]", a, b),
        None => "null".to_string(),
    };
    let mut voiced: Vec<f64> = pitch_hz.iter().flatten().copied().collect();
    voiced.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let median_pitch = if voiced.is_empty() {
        None
    } else {
        let n = voiced.len();
        Some(round_dp(
            if n % 2 == 1 {
                voiced[n / 2]
            } else {
                (voiced[n / 2 - 1] + voiced[n / 2]) / 2.0
            },
            2,
        ))
    };
    let json = format!(
        "{{\"schema_version\":\"{}\",\"sample_rate\":{},\"window_seconds\":{},\"engine\":\"rust\",\"duration_sec\":{},\"too_short\":{},\"frequencies_hz\":[{}],\"windows\":[{}],\"melody\":{{\"frame_sec\":{},\"pitch_hz\":[{}],\"median_pitch_hz\":{},\"voiced_frames\":{},\"pitch_null_frames\":{},\"source\":[{}],\"contested\":[{}]}},\"rhythm\":{{\"beats_sec\":[{}],\"tempo_bpm\":{},\"tempo_window\":{}}},\"texture\":{},\"peakiness\":{},\"structure\":{}}}",
        SCHEMA_VERSION,
        SAMPLE_RATE,
        WINDOW_SECONDS,
        round_dp(duration, 3),
        duration < WINDOW_SECONDS / 2.0,
        freqs.iter().map(|v| format!("{:.4}", v)).collect::<Vec<_>>().join(","),
        windows_json.join(","),
        MELODY_FRAME_SEC,
        pitch_hz
            .iter()
            .map(|v| match v {
                Some(p) => format!("{:.2}", round_dp(*p, 2)),
                None => "null".to_string(),
            })
            .collect::<Vec<_>>()
            .join(","),
        opt(median_pitch),
        voiced.len(),
        pitch_hz.len() - voiced.len(),
        source.iter().map(|s| format!("\"{}\"", s)).collect::<Vec<_>>().join(","),
        contested.iter().map(|c| c.to_string()).collect::<Vec<_>>().join(","),
        beats.iter().map(|v| format!("{:.3}", v)).collect::<Vec<_>>().join(","),
        tempo_json,
        tempo_window_json,
        texture_json,
        peakiness_json,
        structure_json
    );
    CoreOut {
        json,
        rows: picture_rows,
        freqs,
        pitch: pitch_hz,
        timeline,
    }
}

fn write(path: &str, bytes: &[u8]) -> Result<(), String> {
    std::fs::write(path, bytes).map_err(|e| format!("cannot write {}: {}", path, e))
}

fn obj(pairs: Vec<(&str, Json)>) -> Json {
    Json::Obj(pairs.into_iter().map(|(k, v)| (k.to_string(), v)).collect())
}

/// Run the bundle for one case. Returns summary JSON string.
pub fn run_bundle(input: &str, prefix: &str) -> Result<String, String> {
    let t_all = Instant::now();
    let mut timing: Vec<(&str, f64)> = Vec::new();
    let mut mark = |name: &'static str, t: Instant| {
        timing.push((name, t.elapsed().as_secs_f64() * 1000.0));
    };

    let t = Instant::now();
    let bytes = std::fs::read(input).map_err(|e| format!("cannot read {}: {}", input, e))?;
    let decoded = decode_any(&bytes)?;
    let stereo = view(&decoded.channels, decoded.sample_rate, 44100, 2);
    let mono44 = view(&decoded.channels, decoded.sample_rate, 44100, 1)[0].clone();
    let mono16 = view(&decoded.channels, decoded.sample_rate, 16000, 1)[0].clone();
    let (left, right) = (stereo[0].clone(), stereo[1].clone());
    let unknowns = discard_unknowns_json(decoded.decoder, &decoded.discards_json, None);
    mark("decode_views", t);

    let t = Instant::now();
    let core = core_json(&mono16);
    write(&format!("{}-C-core.json", prefix), core.json.as_bytes())?;
    mark("core", t);

    let t = Instant::now();
    let conn_rows = connections_rows(&mono16);
    let connections = build_connections(&mono16, &conn_rows, "all", Some((&left, &right)), None)?;
    write(
        &format!("{}-C-connections.json", prefix),
        connections.to_string_compact().as_bytes(),
    )?;
    mark("connections", t);

    let t = Instant::now();
    let mut naming_cache = crate::step6::NamingCache::default();
    let naming_a = crate::step6::naming_json_cached(&mono44, &mut naming_cache);
    write(
        &format!("{}-A-naming.json", prefix),
        naming_a.to_string_compact().as_bytes(),
    )?;
    // Candidate C naming is the published formula (step6 identical
    // A/C); same object, separate sealed file.
    write(
        &format!("{}-C-naming.json", prefix),
        naming_a.to_string_compact().as_bytes(),
    )?;
    mark("naming_a_c", t);

    let t = Instant::now();
    let naming_b = crate::step6_b::naming_json_cached(&mono44, &mut naming_cache);
    write(
        &format!("{}-B-naming.json", prefix),
        naming_b.to_string_compact().as_bytes(),
    )?;
    mark("naming_b", t);

    let t = Instant::now();
    let stereo_j = stereo_json(&left, &right);
    write(
        &format!("{}-C-stereo.json", prefix),
        stereo_j.to_string_compact().as_bytes(),
    )?;
    let fingerprint_j = fingerprint_json(&mono44);
    write(
        &format!("{}-C-fingerprint.json", prefix),
        fingerprint_j.to_string_compact().as_bytes(),
    )?;
    mark("stereo_fingerprint", t);

    // .ttp with frozen frame choice; quantized round-trip decoded
    // once for gain + NPC (provenance: rebuild from stored info).
    let t = Instant::now();
    let (mut data, choices) = encode_partials_bundle(&left, &right, SEED);
    mark("ttp_encode_chosen", t);
    let t = Instant::now();
    let (loaded, ttp_body) = crate::step4::quantize_partials_with_body(&data);
    let (rec_l, rec_r) = decode_partials(&loaded);
    let in_power: f64 = left.iter().chain(&right).map(|v| v * v).sum();
    let out_power: f64 = rec_l.iter().chain(&rec_r).map(|v| v * v).sum();
    data.gain = if out_power > 0.0 {
        (in_power / out_power).sqrt()
    } else {
        1.0
    };
    let ttp_bytes = crate::step4::save_partials_with_body(&data, &ttp_body);
    let ttp_path = format!("{}-C-partials.ttp", prefix);
    write(&ttp_path, &ttp_bytes)?;
    mark("ttp_quantize_decode_gain_save", t);

    // NPC rebuilt wav: quantized decode x gain, float wav (f32).
    let t = Instant::now();
    let npc_l: Vec<f64> = rec_l.iter().map(|v| v * data.gain).collect();
    let npc_r: Vec<f64> = rec_r.iter().map(|v| v * data.gain).collect();
    let n = npc_l.len().min(npc_r.len());
    let mut interleaved = Vec::with_capacity(n * 2);
    for i in 0..n {
        interleaved.push(npc_l[i]);
        interleaved.push(npc_r[i]);
    }
    let npc_path = format!("{}-C-npc-rebuilt.wav", prefix);
    write_float_wav(&npc_path, &interleaved, 44100, 2);
    let detail = parse_json("{\"information_used\":[\"saved partials + residual band levels (.ttp)\"],\"information_missing\":[\"exact original phase beyond stored partials\",\"anything TinyTunes did not measure or store\"],\"decoder\":\"decoded from saved partials data (.ttp) only; residual regenerated from stored band levels\"}").unwrap();
    let abs_info = std::fs::canonicalize(&ttp_path)
        .map(|p| p.to_string_lossy().to_string())
        .unwrap_or_else(|_| ttp_path.clone());
    let npc_prefix = format!("{}-C", prefix);
    let report = npc_proof_report(&abs_info, &npc_prefix, detail);
    write(
        &format!("{}-C-npc-proof.json", prefix),
        report.to_string_compact().as_bytes(),
    )?;
    let info_name = std::path::Path::new(&ttp_path)
        .file_name()
        .map(|n| n.to_string_lossy().to_string())
        .unwrap_or_else(|| ttp_path.clone());
    let wav_name = std::path::Path::new(&npc_path)
        .file_name()
        .map(|n| n.to_string_lossy().to_string())
        .unwrap_or_else(|| npc_path.clone());
    write(
        &format!("{}-C-npc-proof.md", prefix),
        npc_proof_markdown(&info_name, &wav_name, &report).as_bytes(),
    )?;
    mark("npc_wav_proof", t);

    // .ttml from in-memory analysis (declared construction;
    // confidence tensor absent: confidence/evidence dropped).
    let t = Instant::now();
    let analysis = obj(vec![
        (
            "picture",
            obj(vec![
                (
                    "windows_db",
                    Json::Arr(
                        conn_rows
                            .iter()
                            .map(|r| Json::Arr(r.iter().map(|v| Json::Num(*v)).collect()))
                            .collect(),
                    ),
                ),
                (
                    "frequencies_hz",
                    Json::Arr(
                        core.freqs
                            .iter()
                            .map(|f| {
                                Json::Num(format!("{:.4}", f).parse::<f64>().unwrap_or(*f))
                            })
                            .collect(),
                    ),
                ),
            ]),
        ),
        (
            "melody",
            obj(vec![(
                "pitch_hz",
                Json::Arr(
                    core.pitch
                        .iter()
                        .map(|p| p.map(|v| Json::Num(round_dp(v, 2))).unwrap_or(Json::Null))
                        .collect(),
                ),
            )]),
        ),
        (
            "timeline",
            Json::Arr(
                core.timeline
                    .iter()
                    .map(|(rms, bass, mid, treble)| {
                        obj(vec![
                            ("rms_db", Json::Num(*rms)),
                            ("bass", Json::Num(*bass)),
                            ("mid", Json::Num(*mid)),
                            ("treble", Json::Num(*treble)),
                        ])
                    })
                    .collect(),
            ),
        ),
        ("naming", naming_a.clone()),
        ("stereo", stereo_j.clone()),
        ("fingerprint", fingerprint_j.clone()),
    ]);
    let (ml_bytes, ml_size, ml_frames) = ml_export(&analysis, &left, &right);
    write(&format!("{}-C-ml.ttml", prefix), &ml_bytes)?;
    mark("ml_export", t);

    // Re-analysis of rebuilt audio: views derived in memory with
    // the same conversion + f32 rounding as decode of the wav.
    let t = Instant::now();
    // Exact rebuilt-wav round-trip: channels stored as f32 first.
    let npc_channels = vec![
        npc_l.iter().map(|v| *v as f32 as f64).collect::<Vec<_>>(),
        npc_r.iter().map(|v| *v as f32 as f64).collect::<Vec<_>>(),
    ];
    let re_mono44 = view(&npc_channels, 44100, 44100, 1)[0].clone();
    let re_mono16 = view(&npc_channels, 44100, 16000, 1)[0].clone();
    let re_core = core_json(&re_mono16);
    write(
        &format!("{}-C-reanalysis-core.json", prefix),
        re_core.json.as_bytes(),
    )?;
    let re_naming = naming_json(&re_mono44);
    write(
        &format!("{}-C-reanalysis-naming.json", prefix),
        re_naming.to_string_compact().as_bytes(),
    )?;
    mark("reanalysis", t);

    let total_ms = t_all.elapsed().as_secs_f64() * 1000.0;
    let timing_json = timing
        .iter()
        .map(|(k, v)| format!("{}:{:.2}", json_quote(k), v))
        .collect::<Vec<_>>()
        .join(",");
    let choices_json = choices
        .iter()
        .map(|c| {
            format!(
                "{{\"name\":{},\"flux\":{:.4},\"env_cv\":{:.4},\"centroid_hz\":{:.1}}}",
                json_quote(c.name),
                c.flux,
                c.env_cv,
                c.centroid_hz
            )
        })
        .collect::<Vec<_>>()
        .join(",");
    Ok(format!(
        "{{\"engine\":\"rust-bundle\",\"decoder\":{},\"discards\":{},\"report\":{},\"discard_unknowns\":{},\"duration_sec\":{},\"frame_choices\":[{}],\"ttp_bytes\":{},\"ml_bytes\":{},\"ml_frames\":{},\"gain\":{},\"timing_ms\":{{{}}},\"total_ms\":{:.2}}}",
        json_quote(decoded.decoder),
        decoded.discards_json,
        decoded.report_json,
        unknowns,
        round_dp(left.len() as f64 / 44100.0, 3),
        choices_json,
        ttp_bytes.len(),
        ml_size,
        ml_frames,
        data.gain,
        timing_json,
        total_ms
    ))
}

/// Frame-choice agreement harness (smoke only): trial-decoding
/// encoder choice vs frozen rule, per 1 s block.
pub fn frame_trial(input: &str) -> Result<String, String> {
    let bytes = std::fs::read(input).map_err(|e| format!("cannot read {}: {}", input, e))?;
    let decoded = decode_any(&bytes)?;
    let stereo = view(&decoded.channels, decoded.sample_rate, 44100, 2);
    let (left, right) = (&stereo[0], &stereo[1]);
    let trial = crate::step4::encode_partials(left, right, SEED);
    let (_data, choices) = encode_partials_bundle(left, right, SEED);
    let rows: Vec<String> = trial
        .blocks
        .iter()
        .zip(choices.iter())
        .map(|(b, c)| {
            format!(
                "{{\"trial\":{},\"rule\":{},\"flux\":{:.4},\"env_cv\":{:.4},\"centroid_hz\":{:.1},\"agree\":{}}}",
                json_quote(&b.name),
                json_quote(c.name),
                c.flux,
                c.env_cv,
                c.centroid_hz,
                b.name == c.name
            )
        })
        .collect();
    Ok(format!("{{\"blocks\":[{}]}}", rows.join(",")))
}

/// Batch mode: many cases in one process (amortizes gauss/kernel/
/// twiddle caches). Manifest TSV lines: input<TAB>prefix.
/// Prints one summary JSON per line; failures print error JSON and
/// processing continues (programme runner scores them as misses).
pub fn run_bundle_batch(manifest: &str) -> Result<(), String> {
    let text = std::fs::read_to_string(manifest)
        .map_err(|e| format!("cannot read {}: {}", manifest, e))?;
    for line in text.lines() {
        if line.trim().is_empty() {
            continue;
        }
        let mut parts = line.splitn(2, '\t');
        let (input, prefix) = match (parts.next(), parts.next()) {
            (Some(i), Some(p)) => (i, p),
            _ => {
                println!("{{\"error\":{}}}", json_quote("bad batch line"));
                continue;
            }
        };
        match run_bundle(input, prefix) {
            Ok(summary) => println!("{}", summary),
            Err(e) => println!(
                "{{\"input\":{},\"error\":{}}}",
                json_quote(input),
                json_quote(&e)
            ),
        }
    }
    Ok(())
}
