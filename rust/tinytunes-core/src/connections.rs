//! Connections ministry: versioned per-frame export fields.
//! Port of ministries/connections.py (tinytunes.connections/v2,
//! docs/connections-schema.md). Python is the oracle; algorithms,
//! rounding, UNKNOWN (null, never zero) spans, coverage, grade and
//! whole-field size-cap omission mirror it as closely as f64 allows.
//! Independence is a new measurement, labelled as such in the schema
//! doc; no naming/proof upgrade. Std only.
use crate::step4::{fft, Cplx};
use crate::step6::{json_quote, py_num};
use crate::{picture_coefficients, picture_frequencies, round_dp, PICTURE_DB_FLOOR, SAMPLE_RATE};

pub const SCHEMA: &str = "tinytunes.connections/v2";
pub const ALGORITHM_SHA256: &str =
    "c94eb335a45d4f65970e2eb812040d13bc7de6e3f328610ca25a037660294724";
pub const BASELINE: &str = "fdf622f2e932dc28dabbce9f97eae14b2b4645d7";
pub const FIELD_NAMES: [&str; 6] =
    ["formant", "independence", "lattice", "split", "phase", "stereo"];
pub const THETA_FORMANT: f64 = 0.20;
pub const SIZE_CAP_BYTES_PER_SEC: f64 = 20_000.0;
const STEREO_SR: f64 = 44100.0;

fn field_key(name: &str) -> &'static str {
    match name {
        "formant" => "formant_track",
        "independence" => "independence",
        "lattice" => "lattice_track",
        "split" => "split_spectra",
        "phase" => "picture_phase",
        "stereo" => "stereo_fine",
        _ => unreachable!(),
    }
}

/// Mirror of parse_connections(str): "all" or comma list, canonical
/// FIELD_NAMES order, duplicates dropped, unknown names an error.
pub fn parse_connections(value: &str) -> Result<Vec<&'static str>, String> {
    if value == "all" {
        return Ok(FIELD_NAMES.to_vec());
    }
    let names: Vec<&str> = value.split(',').map(|v| v.trim()).filter(|v| !v.is_empty()).collect();
    if names == ["all"] {
        return Ok(FIELD_NAMES.to_vec());
    }
    let mut unknown: Vec<&str> =
        names.iter().copied().filter(|n| !FIELD_NAMES.contains(n)).collect();
    unknown.sort_unstable();
    unknown.dedup();
    if !unknown.is_empty() || names.is_empty() {
        return Err(format!(
            "unknown connections field(s): {}; known: all,{}",
            unknown.join(", "),
            FIELD_NAMES.join(",")
        ));
    }
    Ok(FIELD_NAMES.iter().copied().filter(|n| names.contains(n)).collect())
}

// ---------------- minimal JSON (int kept distinct from float) ----------------
#[derive(Clone, Debug, PartialEq)]
pub enum Json {
    Null,
    Int(i64),
    Num(f64),
    Str(String),
    Arr(Vec<Json>),
    Obj(Vec<(String, Json)>),
}
impl Json {
    pub fn get(&self, k: &str) -> Option<&Json> {
        match self {
            Json::Obj(m) => m.iter().find(|(a, _)| a == k).map(|(_, v)| v),
            _ => None,
        }
    }
    pub fn as_f64(&self) -> Option<f64> {
        match self {
            Json::Num(n) => Some(*n),
            Json::Int(n) => Some(*n as f64),
            _ => None,
        }
    }
    pub fn as_str(&self) -> Option<&str> {
        match self {
            Json::Str(s) => Some(s),
            _ => None,
        }
    }
    pub fn as_arr(&self) -> Option<&[Json]> {
        match self {
            Json::Arr(a) => Some(a),
            _ => None,
        }
    }
    pub fn is_null(&self) -> bool {
        matches!(self, Json::Null)
    }
    /// Compact separators, Python json.dumps(..., separators=(",", ":"))
    /// shape: floats via py_num (integral floats keep ".0"), ints bare.
    pub fn to_string_compact(&self) -> String {
        match self {
            Json::Null => "null".into(),
            Json::Int(n) => n.to_string(),
            Json::Num(n) => py_num(*n),
            Json::Str(s) => json_quote(s),
            Json::Arr(a) => format!(
                "[{}]",
                a.iter().map(|v| v.to_string_compact()).collect::<Vec<_>>().join(",")
            ),
            Json::Obj(m) => format!(
                "{{{}}}",
                m.iter()
                    .map(|(k, v)| format!("{}:{}", json_quote(k), v.to_string_compact()))
                    .collect::<Vec<_>>()
                    .join(",")
            ),
        }
    }
}

fn jstr(v: &str) -> Json {
    Json::Str(v.to_string())
}
fn rnum(v: f64, dp: i32) -> Json {
    Json::Num(round_dp(v, dp))
}
fn onum(v: Option<f64>, dp: i32) -> Json {
    v.map(|x| rnum(x, dp)).unwrap_or(Json::Null)
}
fn row_opt(v: &[Option<f64>], dp: i32) -> Json {
    Json::Arr(v.iter().map(|x| onum(*x, dp)).collect())
}
fn rows_opt(v: &[Vec<Option<f64>>], dp: i32) -> Json {
    Json::Arr(v.iter().map(|r| row_opt(r, dp)).collect())
}
fn col_opt(v: &[Option<f64>], dp: i32) -> Json {
    row_opt(v, dp)
}

// ---------------- shared field scaffolding ----------------
fn spans(unknown: &[(usize, &str)], frame_sec: f64) -> Json {
    let mut out: Vec<(f64, f64, &str)> = Vec::new();
    for &(frame, reason) in unknown {
        let start = frame as f64 * frame_sec;
        let end = (frame + 1) as f64 * frame_sec;
        if let Some(last) = out.last_mut() {
            if last.2 == reason && (last.1 - start).abs() < 1e-9 {
                last.1 = round_dp(end, 3);
                continue;
            }
        }
        out.push((round_dp(start, 3), round_dp(end, 3), reason));
    }
    Json::Arr(
        out.iter()
            .map(|&(a, b, r)| {
                Json::Obj(vec![
                    ("start_sec".into(), Json::Num(a)),
                    ("end_sec".into(), Json::Num(b)),
                    ("reason".into(), jstr(r)),
                ])
            })
            .collect(),
    )
}

fn producer() -> Json {
    Json::Obj(vec![
        ("baseline".into(), jstr(BASELINE)),
        ("algorithm_sha256".into(), jstr(ALGORITHM_SHA256)),
    ])
}

fn subfield_grades(key: &str) -> Vec<(&'static str, &'static str)> {
    match key {
        "formant_track" => vec![("peaks_hz","estimated"),("strength","estimated"),("identity_swap_rate","estimated")],
        "lattice_track" => vec![("f0_hz","estimated"),("assigned_fraction","estimated"),("layer_energy_share","estimated"),("identity_continuity","estimated")],
        "independence" => vec![("clusters","estimated"),("cluster_energy_share","estimated"),("decorrelation","estimated"),("birth_death_sync","estimated")],
        "split_spectra" => vec![("holding_db","estimated"),("hitting_db","estimated"),("holding_fraction","estimated")],
        "picture_phase" => vec![("phase_rad","measured"),("coherence","measured")],
        "stereo_fine" => vec![("balance","measured"),("correlation","measured"),("width_side_share","measured"),("lr_track_asymmetry","measured")],
        _ => vec![],
    }
}
fn grade_detail(key: &str) -> &'static str {
    match key {
        "formant_track" => "estimated: peaks_hz/strength from smoothed-envelope peak selection (theta 0.20, >=150 Hz apart, top 3); identity_swap_rate from nearest-Hz slot tracking",
        "lattice_track" => "estimated: f0_hz from harmonic-lattice candidate scoring; assigned_fraction/layer_energy_share from nearest-lattice peak assignment; identity_continuity from tracked-layer retained energy",
        "independence" => "estimated: clusters from harmonic peak grouping; cluster_energy_share/decorrelation/birth_death_sync derived from selected cluster seeds",
        "split_spectra" => "estimated: holding_db/hitting_db/holding_fraction from median-mask harmonic-percussive split model",
        "picture_phase" => "measured: phase_rad/coherence deterministic FFT phase transforms; sub-threshold magnitudes are null (UNKNOWN), not zero",
        "stereo_fine" => "measured: balance/correlation/width_side_share/lr_track_asymmetry deterministic channel transforms; mono/low-energy frames null (UNKNOWN), not zero",
        _ => "unknown: unregistered field",
    }
}
fn headline_grade(key: &str, known: usize) -> &'static str {
    if known == 0 { return "unknown"; }
    if subfield_grades(key).iter().any(|(_,g)| *g=="estimated") { "estimated" } else { "measured" }
}
fn subfield_json(key: &str) -> Json {
    Json::Obj(subfield_grades(key).into_iter().map(|(k,g)| (k.to_string(), jstr(g))).collect())
}
fn field_obj(
    key: &str,
    frame_sec: f64,
    frames: usize,
    known: usize,
    unknown: &[(usize, &str)],
    data: Vec<(String, Json)>,
) -> Json {
    let mut obj = vec![
        ("schema".into(), jstr(SCHEMA)),
        ("t0_sec".into(), Json::Num(0.0)),
        ("frame_sec".into(), Json::Num(frame_sec)),
        ("frames".into(), Json::Int(frames as i64)),
        (
            "coverage".into(),
            Json::Num(if frames > 0 { round_dp(known as f64 / frames as f64, 4) } else { 0.0 }),
        ),
        ("unknown_spans".into(), spans(unknown, frame_sec)),
        ("grade".into(), jstr(headline_grade(key, known))),
        ("grade_detail".into(), jstr(&if known==0 { format!("unknown: no known frames; values are null (UNKNOWN), not zero; {}", grade_detail(key)) } else { grade_detail(key).to_string() }.chars().take(240).collect::<String>())),
        ("subfield_grades".into(), subfield_json(key)),
        ("producer".into(), producer()),
    ];
    obj.extend(data);
    Json::Obj(obj)
}

fn error_field(key: &str, reason: &str) -> Json {
    Json::Obj(vec![
        ("schema".into(), jstr(SCHEMA)),
        ("t0_sec".into(), Json::Num(0.0)),
        ("frame_sec".into(), Json::Num(0.25)),
        ("frames".into(), Json::Int(0)),
        ("coverage".into(), Json::Num(0.0)),
        (
            "unknown_spans".into(),
            Json::Arr(vec![Json::Obj(vec![
                ("start_sec".into(), Json::Num(0.0)),
                ("end_sec".into(), Json::Num(0.0)),
                ("reason".into(), jstr(reason)),
            ])]),
        ),
        ("grade".into(), jstr("unknown")),
        ("grade_detail".into(), jstr(&format!("unknown: {}; field values UNKNOWN, not zero", reason))),
        ("subfield_grades".into(), subfield_json(key)),
        ("error".into(), jstr(reason)),
        ("producer".into(), producer()),
    ])
}

/// (frames, tail): partial tail frame counted, marked unknown/tail.
fn frames_calc(duration: f64, frame_sec: f64) -> (usize, bool) {
    if duration <= 0.0 {
        return (0, false);
    }
    let exact = duration / frame_sec;
    let frames = (exact - 1e-9).ceil() as usize;
    let tail = exact - exact.floor() > 1e-9;
    (frames, tail)
}

fn slice(samples: &[f64], start: usize, end: usize) -> &[f64] {
    if start >= samples.len() {
        &[]
    } else {
        &samples[start..end.min(samples.len())]
    }
}

fn hann(n: usize) -> Vec<f64> {
    (0..n)
        .map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (n - 1) as f64).cos())
        .collect()
}

/// Hann-windowed spectrum of samples[start:start+count] zero-padded to
/// fft_size; returns (spectrum, sum of the full-count window).
fn spectrum(samples: &[f64], start: usize, count: usize, fft_size: usize) -> (Vec<Cplx>, f64) {
    let seg = slice(samples, start, start + count);
    let window = hann(count);
    let mut data = vec![Cplx::default(); fft_size];
    for (i, &x) in seg.iter().enumerate() {
        data[i] = Cplx::new(x * window[i], 0.0);
    }
    fft(&mut data, false);
    (data, window.iter().sum())
}

type Peak = (f64, f64, usize); // (freq_hz, amp, bin)

fn peaks(samples: &[f64], start: usize, count: usize, fft_size: usize) -> Vec<Peak> {
    let (spec, wsum) = spectrum(samples, start, count, fft_size);
    let bins = fft_size / 2 + 1;
    let mag: Vec<f64> = (0..bins).map(|b| spec[b].abs() * 2.0 / wsum).collect();
    let mut out: Vec<Peak> = Vec::new();
    for j in 2..bins - 2 {
        if mag[j] > mag[j - 1] && mag[j] >= mag[j + 1] && mag[j] > 0.0005 {
            let (a, b, c) = (mag[j - 1], mag[j], mag[j + 1]);
            let denom = a - 2.0 * b + c;
            let shift = if denom != 0.0 { 0.5 * (a - c) / denom } else { 0.0 };
            let freq = (j as f64 + shift) * SAMPLE_RATE as f64 / fft_size as f64;
            let amp = b - 0.25 * (a - c) * shift;
            if (40.0..=8000.0).contains(&freq) {
                out.push((freq, amp, j));
            }
        }
    }
    // Python sort(key=-amp) is stable: amp ties keep bin order.
    out.sort_by(|x, y| y.1.partial_cmp(&x.1).unwrap());
    out.truncate(96);
    out
}

fn median(vals: &[f64]) -> f64 {
    let mut v = vals.to_vec();
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let n = v.len();
    if n % 2 == 1 {
        v[n / 2]
    } else {
        (v[n / 2 - 1] + v[n / 2]) / 2.0
    }
}

fn mean(vals: &[f64]) -> f64 {
    vals.iter().sum::<f64>() / vals.len() as f64
}

/// Python round() to integer: ties to even.
fn py_round(x: f64) -> i64 {
    x.round_ties_even() as i64
}

// ---------------- formant ----------------
fn formant(samples: &[f64], duration: f64) -> Json {
    let (frame_sec, count) = (0.05, 800usize);
    let (frames, tail) = frames_calc(duration, frame_sec);
    let mut peaks_out: Vec<Vec<Option<f64>>> = Vec::new();
    let mut strength_out: Vec<Vec<Option<f64>>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    let mut slots: [Option<f64>; 3] = [None; 3];
    let (mut swaps, mut tracked) = (0usize, 0usize);
    for frame in 0..frames {
        if tail && frame == frames - 1 {
            peaks_out.push(vec![None; 3]);
            strength_out.push(vec![None; 3]);
            unknown.push((frame, "tail"));
            continue;
        }
        let seg = slice(samples, frame * count, (frame + 1) * count);
        if seg.is_empty()
            || (seg.iter().map(|v| v * v).sum::<f64>() / seg.len() as f64).sqrt() < 1e-4
        {
            peaks_out.push(vec![None; 3]);
            strength_out.push(vec![None; 3]);
            unknown.push((frame, "silence"));
            slots = [None; 3];
            continue;
        }
        let (spec, wsum) = spectrum(samples, frame * count, count, 1024);
        let bins = 513usize;
        let mag: Vec<f64> = (0..bins).map(|b| spec[b].abs() * 2.0 / wsum).collect();
        let env: Vec<f64> = (0..bins)
            .map(|b| {
                let lo = b.saturating_sub(2);
                let hi = (b + 3).min(bins);
                mag[lo..hi].iter().sum::<f64>() / (hi - lo) as f64
            })
            .collect();
        let lo = (200.0 * 1024.0 / SAMPLE_RATE as f64).ceil() as usize;
        let hi = (4000.0 * 1024.0 / SAMPLE_RATE as f64).floor() as usize;
        let band_max = if hi >= lo {
            env[lo..=hi].iter().copied().fold(f64::NEG_INFINITY, f64::max)
        } else {
            0.0
        };
        let mut cand: Vec<(f64, f64)> = Vec::new();
        for b in lo.max(1)..(bins - 1).min(hi + 1) {
            if env[b] > env[b - 1] && env[b] >= env[b + 1] && band_max > 0.0 {
                let strength = env[b] / band_max;
                if strength >= THETA_FORMANT {
                    cand.push((b as f64 * SAMPLE_RATE as f64 / 1024.0, strength));
                }
            }
        }
        cand.sort_by(|x, y| y.1.partial_cmp(&x.1).unwrap());
        let mut chosen: Vec<(f64, f64)> = Vec::new();
        for (freq, strength) in cand {
            if chosen.iter().all(|(f, _)| (freq - f).abs() >= 150.0) {
                chosen.push((freq, strength));
            }
            if chosen.len() == 3 {
                break;
            }
        }
        // Nearest-Hz identity slots before output sort.
        let mut new_slots: [Option<f64>; 3] = [None; 3];
        let mut remaining = chosen.clone();
        for i in 0..3 {
            if let Some(old) = slots[i] {
                if !remaining.is_empty() {
                    let mut best = 0usize;
                    let mut best_d = (remaining[0].0 / old).log2().abs();
                    for (idx, p) in remaining.iter().enumerate().skip(1) {
                        let d = (p.0 / old).log2().abs();
                        if d < best_d {
                            best_d = d;
                            best = idx;
                        }
                    }
                    if best_d < 0.25 {
                        new_slots[i] = Some(remaining[best].0);
                        remaining.remove(best);
                        tracked += 1;
                    }
                }
            }
        }
        for (freq, _) in &remaining {
            for i in 0..3 {
                if new_slots[i].is_none() {
                    if slots[i].is_some() {
                        swaps += 1;
                    }
                    new_slots[i] = Some(*freq);
                    break;
                }
            }
        }
        slots = new_slots;
        chosen.sort_by(|x, y| {
            y.1.partial_cmp(&x.1).unwrap().then(x.0.partial_cmp(&y.0).unwrap())
        });
        if chosen.is_empty() {
            unknown.push((frame, "silence"));
        } else {
            known += 1;
        }
        peaks_out.push((0..3).map(|i| chosen.get(i).map(|c| c.0)).collect());
        strength_out.push((0..3).map(|i| chosen.get(i).map(|c| c.1)).collect());
    }
    field_obj(
        "formant_track",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            ("peaks_hz".into(), rows_opt(&peaks_out, 1)),
            ("strength".into(), rows_opt(&strength_out, 4)),
            (
                "identity_swap_rate".into(),
                onum(
                    if tracked > 0 { Some(swaps as f64 / tracked as f64) } else { None },
                    4,
                ),
            ),
        ],
    )
}

// ---------------- lattice ----------------
fn lattice_score(peaks: &[Peak], f0: f64) -> f64 {
    let mut score = 0.0;
    for &(freq, amp, _) in peaks {
        let k = py_round(freq / f0);
        if k >= 1 {
            let dist = (freq / (k as f64 * f0)).log2().abs();
            if dist < 0.03 {
                score += amp * (1.0 - dist / 0.03);
            }
        }
    }
    score
}

fn lattice(samples: &[f64], duration: f64) -> Json {
    let (frame_sec, count) = (0.05, 800usize);
    let (frames, tail) = frames_calc(duration, frame_sec);
    let (mut f0_out, mut assigned_out, mut share_out) =
        (Vec::new(), Vec::new(), Vec::new());
    let mut continuity_out: Vec<Option<f64>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    let mut prev: [Option<f64>; 2] = [None; 2];
    for frame in 0..frames {
        if tail && frame == frames - 1 {
            f0_out.push(vec![None; 2]);
            assigned_out.push(vec![None; 3]);
            share_out.push(vec![None; 3]);
            continuity_out.push(None);
            unknown.push((frame, "tail"));
            continue;
        }
        let frame_peaks = peaks(samples, frame * count, count, 2048);
        if frame_peaks.is_empty() {
            f0_out.push(vec![None; 2]);
            assigned_out.push(vec![None; 3]);
            share_out.push(vec![None; 3]);
            continuity_out.push(None);
            unknown.push((frame, "silence"));
            prev = [None; 2];
            continue;
        }
        let candidates: Vec<f64> = frame_peaks
            .iter()
            .map(|p| p.0)
            .filter(|f| (60.0..=600.0).contains(f))
            .collect();
        // Python sorted((score, f0), reverse=True): score desc, f0 desc.
        let mut scored: Vec<(f64, f64)> =
            candidates.iter().map(|&f0| (lattice_score(&frame_peaks, f0), f0)).collect();
        scored.sort_by(|x, y| {
            y.0.partial_cmp(&x.0).unwrap().then(y.1.partial_cmp(&x.1).unwrap())
        });
        let mut lattices: Vec<f64> = Vec::new();
        for (score, f0) in scored {
            if score <= 0.001 {
                continue;
            }
            if lattices.iter().all(|g| (f0 / g).log2().abs() > 0.08) {
                lattices.push(f0);
            }
            if lattices.len() == 2 {
                break;
            }
        }
        if !lattices.is_empty() && prev.iter().any(|p| p.is_some()) {
            let mut ordered: Vec<f64> = Vec::new();
            let mut remaining = lattices.clone();
            for last in prev {
                if let Some(last) = last {
                    if !remaining.is_empty() {
                        let mut best = 0usize;
                        let mut best_d = (remaining[0] / last).log2().abs();
                        for (idx, f) in remaining.iter().enumerate().skip(1) {
                            let d = (f / last).log2().abs();
                            if d < best_d {
                                best_d = d;
                                best = idx;
                            }
                        }
                        if best_d < 0.25 {
                            ordered.push(remaining.remove(best));
                            continue;
                        }
                    }
                }
                if !remaining.is_empty() {
                    ordered.push(remaining.remove(0));
                }
            }
            lattices = ordered;
        }
        let mut energy = [0.0f64; 3];
        let mut counts = [0usize; 3];
        let mut retained = 0.0f64;
        for &(freq, amp, _) in &frame_peaks {
            let (mut best_layer, mut best_dist) = (2usize, 1.0f64);
            for (li, &f0) in lattices.iter().enumerate() {
                let k = py_round(freq / f0);
                if k >= 1 {
                    let dist = (freq / (k as f64 * f0)).log2().abs();
                    if dist < best_dist {
                        best_dist = dist;
                        best_layer = li;
                    }
                }
            }
            let layer = if best_dist < 0.03 { best_layer } else { 2 };
            energy[layer] += amp * amp;
            counts[layer] += 1;
            if layer < 2 {
                if let Some(p) = prev[layer] {
                    if (lattices[layer] / p).log2().abs() < 0.25 {
                        retained += amp * amp;
                    }
                }
            }
        }
        let total_e = {
            let t: f64 = energy.iter().sum();
            if t == 0.0 { 1.0 } else { t }
        };
        let total_c = {
            let t: usize = counts.iter().sum();
            if t == 0 { 1 } else { t }
        };
        known += 1;
        f0_out.push((0..2).map(|i| lattices.get(i).copied()).collect::<Vec<_>>());
        assigned_out.push(
            counts.iter().map(|c| Some(*c as f64 / total_c as f64)).collect::<Vec<_>>(),
        );
        share_out.push(energy.iter().map(|e| Some(e / total_e)).collect::<Vec<_>>());
        continuity_out.push(
            if frame == 0 || prev.iter().all(|p| p.is_none()) {
                None
            } else {
                Some(retained / total_e)
            },
        );
        prev = [lattices.first().copied(), lattices.get(1).copied()];
    }
    field_obj(
        "lattice_track",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            ("f0_hz".into(), rows_opt(&f0_out, 1)),
            ("assigned_fraction".into(), rows_opt(&assigned_out, 4)),
            ("layer_energy_share".into(), rows_opt(&share_out, 4)),
            ("identity_continuity".into(), col_opt(&continuity_out, 4)),
        ],
    )
}

// ---------------- independence (new measurement) ----------------
fn goertzel_mag(samples: &[f64], freq: f64) -> f64 {
    let coeff = 2.0 * (2.0 * std::f64::consts::PI * freq / SAMPLE_RATE as f64).cos();
    let (mut s1, mut s2) = (0.0f64, 0.0f64);
    for &x in samples {
        let s = x + coeff * s1 - s2;
        s2 = s1;
        s1 = s;
    }
    let power = s1 * s1 + s2 * s2 - coeff * s1 * s2;
    if power > 0.0 { power.sqrt() } else { 0.0 }
}

fn pearson(a: &[f64], b: &[f64]) -> Option<f64> {
    let (ma, mb) = (mean(a), mean(b));
    let da: Vec<f64> = a.iter().map(|v| v - ma).collect();
    let db: Vec<f64> = b.iter().map(|v| v - mb).collect();
    let denom = (da.iter().map(|v| v * v).sum::<f64>()
        * db.iter().map(|v| v * v).sum::<f64>())
    .sqrt();
    if denom == 0.0 {
        None
    } else {
        Some(da.iter().zip(&db).map(|(x, y)| x * y).sum::<f64>() / denom)
    }
}

fn independence(samples: &[f64], duration: f64) -> Json {
    let (frame_sec, count) = (0.25, 4000usize);
    let (frames, tail) = frames_calc(duration, frame_sec);
    let mut clusters_out: Vec<Option<i64>> = Vec::new();
    let mut shares_out: Vec<Vec<Option<f64>>> = Vec::new();
    let mut decorr_out: Vec<Option<f64>> = Vec::new();
    let mut sync_out: Vec<Option<f64>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    let mut prev_seeds: Option<Vec<f64>> = None;
    for frame in 0..frames {
        if tail && frame == frames - 1 {
            clusters_out.push(None);
            shares_out.push(vec![None; 8]);
            decorr_out.push(None);
            sync_out.push(None);
            unknown.push((frame, "tail"));
            continue;
        }
        let frame_peaks = peaks(samples, frame * count, count, 4096);
        if frame_peaks.is_empty() {
            clusters_out.push(None);
            shares_out.push(vec![None; 8]);
            decorr_out.push(None);
            sync_out.push(None);
            unknown.push((frame, "silence"));
            prev_seeds = None;
            continue;
        }
        let mut remaining = frame_peaks;
        let mut clusters: Vec<(f64, f64)> = Vec::new(); // (seed_hz, amp^2)
        while !remaining.is_empty() && clusters.len() < 8 {
            let seed = remaining.remove(0);
            let mut members = vec![seed];
            let mut rest = Vec::new();
            for peak in remaining {
                let k = py_round(peak.0 / seed.0);
                if k >= 1 && (peak.0 / (k as f64 * seed.0)).log2().abs() < 0.03 {
                    members.push(peak);
                } else {
                    rest.push(peak);
                }
            }
            clusters.push((seed.0, members.iter().map(|p| p.1 * p.1).sum()));
            remaining = rest;
        }
        let total: f64 = clusters.iter().map(|c| c.1).sum::<f64>()
            + remaining.iter().map(|p| p.1 * p.1).sum::<f64>();
        let mut shares: Vec<f64> =
            clusters.iter().map(|c| if total != 0.0 { c.1 / total } else { 0.0 }).collect();
        if !remaining.is_empty() && !shares.is_empty() {
            // Overflow amp^2 merged into the smallest share (first minimum).
            let mut idx = 0usize;
            for i in 1..shares.len() {
                if shares[i] < shares[idx] {
                    idx = i;
                }
            }
            shares[idx] += remaining.iter().map(|p| p.1 * p.1).sum::<f64>() / total;
        }
        let seeds: Vec<f64> = clusters.iter().map(|c| c.0).collect();
        // Decorrelation over five 0.05 s subframes.
        let mut decorr = None;
        if seeds.len() >= 2 {
            let envelopes: Vec<Vec<f64>> = seeds
                .iter()
                .map(|&seed| {
                    (0..5)
                        .map(|j| {
                            goertzel_mag(
                                slice(
                                    samples,
                                    frame * count + j * 800,
                                    frame * count + (j + 1) * 800,
                                ),
                                seed,
                            )
                        })
                        .collect()
                })
                .collect();
            let mut vals = Vec::new();
            for i in 0..seeds.len() {
                for j in i + 1..seeds.len() {
                    if let Some(v) = pearson(&envelopes[i], &envelopes[j]) {
                        vals.push(v);
                    }
                }
            }
            decorr = if vals.is_empty() { None } else { Some(mean(&vals)) };
        }
        let mut sync = None;
        if let Some(prev) = &prev_seeds {
            let births = seeds
                .iter()
                .filter(|s| prev.iter().all(|p| (*s / p).log2().abs() >= 0.25))
                .count();
            let deaths = prev
                .iter()
                .filter(|p| seeds.iter().all(|s| (s / *p).log2().abs() >= 0.25))
                .count();
            let events = births + deaths;
            sync = if events == 0 {
                None
            } else if events >= 2 {
                Some(1.0)
            } else {
                Some(0.0)
            };
        }
        prev_seeds = Some(seeds);
        known += 1;
        clusters_out.push(Some(clusters.len() as i64));
        shares_out.push((0..8).map(|i| shares.get(i).copied()).collect());
        decorr_out.push(decorr);
        sync_out.push(sync);
    }
    field_obj(
        "independence",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            (
                "clusters".into(),
                Json::Arr(
                    clusters_out
                        .iter()
                        .map(|c| c.map(Json::Int).unwrap_or(Json::Null))
                        .collect(),
                ),
            ),
            ("cluster_energy_share".into(), rows_opt(&shares_out, 4)),
            ("decorrelation".into(), col_opt(&decorr_out, 4)),
            ("birth_death_sync".into(), col_opt(&sync_out, 4)),
        ],
    )
}

// ---------------- split spectra ----------------
fn split(picture_rows: &[Vec<f64>], bin_hz: &[f64], duration: f64) -> Json {
    let frame_sec = 0.25;
    let (mut frames, tail) = frames_calc(duration, frame_sec);
    if !tail {
        frames = frames.max(picture_rows.len());
    }
    let mut holding: Vec<Vec<Option<f64>>> = Vec::new();
    let mut hitting: Vec<Vec<Option<f64>>> = Vec::new();
    let mut fraction: Vec<Option<f64>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    let power: Vec<Vec<f64>> = picture_rows
        .iter()
        .map(|row| {
            row.iter()
                .map(|&db| {
                    if db <= PICTURE_DB_FLOOR + 1.0 { 0.0 } else { 10.0f64.powf(db / 10.0) }
                })
                .collect()
        })
        .collect();
    for w in 0..frames {
        if (tail && w == frames - 1) || w >= picture_rows.len() {
            holding.push(vec![None; 64]);
            hitting.push(vec![None; 64]);
            fraction.push(None);
            unknown.push((w, "tail"));
            continue;
        }
        if power[w].iter().sum::<f64>() <= 0.0 {
            holding.push(vec![None; 64]);
            hitting.push(vec![None; 64]);
            fraction.push(None);
            unknown.push((w, "silence"));
            continue;
        }
        let mut h_row = Vec::with_capacity(64);
        let mut p_row = Vec::with_capacity(64);
        let (mut hold_e, mut total_e) = (0.0f64, 0.0f64);
        for b in 0..64 {
            let column: Vec<f64> = (w.saturating_sub(2)..(w + 3).min(power.len()))
                .map(|g| power[g].get(b).copied().unwrap_or(0.0))
                .collect();
            let harm = median(&column);
            let perc_lo = b.saturating_sub(4).min(power[w].len());
            let perc_hi = (b + 5).min(64).min(power[w].len()).max(perc_lo);
            let perc = median(&power[w][perc_lo..perc_hi]);
            let (h2, p2) = (harm * harm, perc * perc);
            let mask = if h2 + p2 > 0.0 { h2 / (h2 + p2) } else { 0.5 };
            let db = picture_rows[w].get(b).copied().unwrap_or(PICTURE_DB_FLOOR);
            h_row.push(Some(round_dp(
                if mask > 0.0 {
                    (db + 10.0 * mask.log10()).max(PICTURE_DB_FLOOR)
                } else {
                    PICTURE_DB_FLOOR
                },
                2,
            )));
            p_row.push(Some(round_dp(
                if mask < 1.0 {
                    (db + 10.0 * (1.0 - mask).log10()).max(PICTURE_DB_FLOOR)
                } else {
                    PICTURE_DB_FLOOR
                },
                2,
            )));
            let pw = power[w].get(b).copied().unwrap_or(0.0);
            hold_e += mask * pw;
            total_e += pw;
        }
        holding.push(h_row);
        hitting.push(p_row);
        fraction.push(if total_e != 0.0 { Some(hold_e / total_e) } else { None });
        known += 1;
    }
    field_obj(
        "split_spectra",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            ("bin_hz".into(), Json::Arr(bin_hz.iter().map(|f| Json::Num(*f)).collect())),
            ("db_floor".into(), Json::Num(PICTURE_DB_FLOOR)),
            ("holding_db".into(), rows_opt(&holding, 2)),
            ("hitting_db".into(), rows_opt(&hitting, 2)),
            ("holding_fraction".into(), col_opt(&fraction, 4)),
        ],
    )
}

// ---------------- picture phase ----------------
fn phase(samples: &[f64], bin_hz: &[f64], duration: f64) -> Json {
    let (frame_sec, count) = (0.25, 4000usize);
    let (frames, tail) = frames_calc(duration, frame_sec);
    let mut phase_out: Vec<Vec<Option<f64>>> = Vec::new();
    let mut coherence_out: Vec<Vec<Option<f64>>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    for frame in 0..frames {
        if tail && frame == frames - 1 {
            phase_out.push(vec![None; 64]);
            coherence_out.push(vec![None; 64]);
            unknown.push((frame, "tail"));
            continue;
        }
        let (spec, wsum) = spectrum(samples, frame * count, count, 4096);
        let subs: Vec<(Vec<Cplx>, f64)> = (0..5)
            .map(|j| spectrum(samples, frame * count + j * 800, 800, 1024))
            .collect();
        let mut phases = Vec::with_capacity(64);
        let mut coherences = Vec::with_capacity(64);
        for &freq in bin_hz {
            let b = (py_round(freq * 4096.0 / SAMPLE_RATE as f64)).min(2048) as usize;
            let mag = spec[b].abs() * 2.0 / wsum;
            phases.push(if mag >= 0.0001 {
                Some(spec[b].im.atan2(spec[b].re))
            } else {
                None
            });
            let (mut wre, mut wim, mut weights) = (0.0f64, 0.0f64, 0.0f64);
            for (sub_spec, sub_wsum) in &subs {
                let sb = (py_round(freq * 1024.0 / SAMPLE_RATE as f64)).min(512) as usize;
                let smag = sub_spec[sb].abs() * 2.0 / sub_wsum;
                if smag >= 0.0001 {
                    let ang = sub_spec[sb].im.atan2(sub_spec[sb].re);
                    wre += smag * ang.cos();
                    wim += smag * ang.sin();
                    weights += smag;
                }
            }
            coherences.push(if weights != 0.0 {
                Some((wre * wre + wim * wim).sqrt() / weights)
            } else {
                None
            });
        }
        if coherences.iter().filter(|v| v.is_some()).count() >= 1 {
            known += 1;
        } else {
            unknown.push((frame, "silence"));
        }
        phase_out.push(phases);
        coherence_out.push(coherences);
    }
    field_obj(
        "picture_phase",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            ("bin_hz".into(), Json::Arr(bin_hz.iter().map(|f| Json::Num(*f)).collect())),
            ("phase_rad".into(), rows_opt(&phase_out, 4)),
            ("coherence".into(), rows_opt(&coherence_out, 4)),
        ],
    )
}

// ---------------- stereo fine ----------------
fn rise(seg: &[f64], slice_n: usize) -> f64 {
    let rms: Vec<f64> = (0..seg.len())
        .step_by(slice_n)
        .map(|i| {
            let part = &seg[i..(i + slice_n).min(seg.len())];
            (part.iter().map(|v| v * v).sum::<f64>() / part.len() as f64).sqrt()
        })
        .collect();
    if rms.len() > 1 {
        mean(&(0..rms.len() - 1).map(|i| (rms[i + 1] - rms[i]).max(0.0)).collect::<Vec<_>>())
    } else {
        0.0
    }
}

fn stereo(left: &[f64], right: &[f64], duration: f64, mono: bool) -> Json {
    let frame_sec = 0.25;
    let (frames, tail) = frames_calc(duration, frame_sec);
    let mut balance: Vec<Option<f64>> = Vec::new();
    let mut correlation: Vec<Option<f64>> = Vec::new();
    let mut width: Vec<Option<f64>> = Vec::new();
    let mut asymmetry: Vec<Option<f64>> = Vec::new();
    let mut unknown: Vec<(usize, &str)> = Vec::new();
    let mut known = 0usize;
    let width_n = (frame_sec * STEREO_SR) as usize;
    for frame in 0..frames {
        let push_null = |balance: &mut Vec<Option<f64>>,
                             correlation: &mut Vec<Option<f64>>,
                             width: &mut Vec<Option<f64>>,
                             asymmetry: &mut Vec<Option<f64>>| {
            balance.push(None);
            correlation.push(None);
            width.push(None);
            asymmetry.push(None);
        };
        if mono {
            push_null(&mut balance, &mut correlation, &mut width, &mut asymmetry);
            unknown.push((frame, "mono"));
            continue;
        }
        if tail && frame == frames - 1 {
            push_null(&mut balance, &mut correlation, &mut width, &mut asymmetry);
            unknown.push((frame, "tail"));
            continue;
        }
        let seg_l = slice(left, frame * width_n, (frame + 1) * width_n);
        let seg_r = slice(right, frame * width_n, (frame + 1) * width_n);
        let n = seg_l.len().min(seg_r.len());
        if n == 0 {
            push_null(&mut balance, &mut correlation, &mut width, &mut asymmetry);
            unknown.push((frame, "too_short"));
            continue;
        }
        let (seg_l, seg_r) = (&seg_l[..n], &seg_r[..n]);
        let rms_l = (seg_l.iter().map(|v| v * v).sum::<f64>() / n as f64).sqrt();
        let rms_r = (seg_r.iter().map(|v| v * v).sum::<f64>() / n as f64).sqrt();
        if rms_l.max(rms_r) < 0.0001 {
            push_null(&mut balance, &mut correlation, &mut width, &mut asymmetry);
            unknown.push((frame, "low_energy"));
            continue;
        }
        let corr = seg_l.iter().zip(seg_r).map(|(a, b)| a * b).sum::<f64>() / n as f64
            / (rms_l * rms_r + 1e-18);
        let mid =
            seg_l.iter().zip(seg_r).map(|(a, b)| ((a + b) / 2.0).powi(2)).sum::<f64>() / n as f64;
        let side =
            seg_l.iter().zip(seg_r).map(|(a, b)| ((a - b) / 2.0).powi(2)).sum::<f64>() / n as f64;
        let slice_n = ((0.03125 * STEREO_SR) as usize).max(1);
        balance.push(Some((rms_r - rms_l) / (rms_r + rms_l + 1e-18)));
        correlation.push(Some(corr.clamp(-1.0, 1.0)));
        width.push(Some(side / (mid + side + 1e-18)));
        asymmetry.push(Some(rise(seg_l, slice_n) - rise(seg_r, slice_n)));
        known += 1;
    }
    field_obj(
        "stereo_fine",
        frame_sec,
        frames,
        known,
        &unknown,
        vec![
            ("balance".into(), col_opt(&balance, 4)),
            ("correlation".into(), col_opt(&correlation, 4)),
            ("width_side_share".into(), col_opt(&width, 4)),
            ("lr_track_asymmetry".into(), col_opt(&asymmetry, 4)),
        ],
    )
}

// ---------------- picture rows (computed in Rust) ----------------
/// 64-bin Goertzel picture rows per 0.25 s chunk (tail chunk included),
/// mirroring ministries/picture.py _picture_row including its
/// round-half-even to 1 dp (crate::picture_row rounds half away from
/// zero; the Python oracle wins for connections parity).
pub fn picture_rows(samples: &[f64]) -> Vec<Vec<f64>> {
    let freqs = picture_frequencies();
    let coeffs = picture_coefficients(&freqs);
    samples
        .chunks(4000)
        .map(|chunk| {
            let half = chunk.len() as f64 / 2.0;
            coeffs
                .iter()
                .map(|&coeff| {
                    let (mut s1, mut s2) = (0.0f64, 0.0f64);
                    for &x in chunk {
                        let s = x + coeff * s1 - s2;
                        s2 = s1;
                        s1 = s;
                    }
                    let power = s1 * s1 + s2 * s2 - coeff * s1 * s2;
                    let mag = if power > 0.0 { power.sqrt() } else { 0.0 };
                    let db = if mag > 0.0 {
                        20.0 * (mag / half).log10()
                    } else {
                        PICTURE_DB_FLOOR
                    };
                    round_dp(db.max(PICTURE_DB_FLOOR), 1)
                })
                .collect()
        })
        .collect()
}

// ---------------- validation + assembly ----------------
pub fn validate_connections(obj: &Json) -> Result<(), String> {
    if obj.get("schema") != Some(&jstr(SCHEMA)) {
        return Err("connections schema missing".into());
    }
    let entries = match obj {
        Json::Obj(m) => m,
        _ => return Err("connections schema missing".into()),
    };
    for (key, field) in entries {
        if ["schema", "producer", "omitted_fields"].contains(&key.as_str()) {
            continue;
        }
        if field.get("schema") != Some(&jstr(SCHEMA)) {
            return Err(format!("{}: schema missing", key));
        }
        let empty: &[Json] = &[];
        let spans = field.get("unknown_spans").and_then(|v| v.as_arr()).unwrap_or(empty);
        let span_val = |s: &Json, k: &str| s.get(k).and_then(|v| v.as_f64()).unwrap_or(0.0);
        for pair in spans.windows(2) {
            let (a, b) = (&pair[0], &pair[1]);
            if span_val(b, "start_sec") < span_val(a, "start_sec") {
                return Err(format!("{}: unknown_spans unsorted", key));
            }
            if span_val(a, "end_sec") > span_val(b, "start_sec") {
                return Err(format!("{}: unknown_spans overlap", key));
            }
            if a.get("reason") == b.get("reason")
                && (span_val(a, "end_sec") - span_val(b, "start_sec")).abs() < 1e-9
            {
                return Err(format!("{}: adjacent same-reason spans unmerged", key));
            }
        }
        if !["unknown","estimated","measured"].contains(&field.get("grade").and_then(|v| v.as_str()).unwrap_or("")) {
            return Err(format!("{}: grade missing or invalid", key));
        }
        if field.get("grade_detail").and_then(|v| v.as_str()).map(|d| d.is_empty()).unwrap_or(true) {
            return Err(format!("{}: grade_detail carrier missing", key));
        }
        if field.get("subfield_grades") != Some(&subfield_json(key)) {
            return Err(format!("{}: subfield_grades missing or not declared", key));
        }
        let coverage = field.get("coverage").and_then(|v| v.as_f64()).unwrap_or(-1.0);
        if !(0.0..=1.0).contains(&coverage) {
            return Err(format!("{}: coverage out of range", key));
        }
    }
    Ok(())
}

/// Mirror of build_connections(samples, picture_rows, requested,
/// stereo=..., picture_duration=...): duration is len(samples)/16000.
/// stereo None is mono (all UNKNOWN, reason "mono").
pub fn build_connections(
    samples: &[f64],
    picture_rows: &[Vec<f64>],
    requested: &str,
    stereo_pair: Option<(&[f64], &[f64])>,
    picture_duration: Option<f64>,
) -> Result<Json, String> {
    let requested = parse_connections(requested)?;
    let duration = samples.len() as f64 / SAMPLE_RATE as f64;
    let bin_hz: Vec<f64> =
        picture_frequencies().iter().map(|f| round_dp(*f, 1)).collect();
    let mismatch =
        picture_duration.map(|pd| (duration - pd).abs() > 0.25).unwrap_or(false);
    let mut fields: Vec<(String, Json)> = Vec::new();
    for name in &requested {
        let key = field_key(name);
        let value = if mismatch {
            error_field(key, "duration_mismatch")
        } else {
            match *name {
                "formant" => formant(samples, duration),
                "independence" => independence(samples, duration),
                "lattice" => lattice(samples, duration),
                "split" => split(picture_rows, &bin_hz, duration),
                "phase" => phase(samples, &bin_hz, duration),
                "stereo" => match stereo_pair {
                    None => stereo(&[], &[], duration, true),
                    Some((l, r)) => stereo(l, r, duration, false),
                },
                _ => unreachable!(),
            }
        };
        fields.push((key.to_string(), value));
    }
    let root = |fields: &[(String, Json)], omitted: &[String]| -> Json {
        let mut obj = vec![
            ("schema".into(), jstr(SCHEMA)),
            (
                "producer".into(),
                Json::Obj(vec![
                    ("baseline".into(), jstr(BASELINE)),
                    ("flag".into(), jstr("--connections")),
                    (
                        "requested_fields".into(),
                        Json::Arr(requested.iter().map(|n| jstr(n)).collect()),
                    ),
                    ("algorithm_sha256".into(), jstr(ALGORITHM_SHA256)),
                ]),
            ),
        ];
        obj.extend(fields.iter().cloned());
        if !omitted.is_empty() {
            obj.push((
                "omitted_fields".into(),
                Json::Arr(omitted.iter().map(|k| jstr(k)).collect()),
            ));
        }
        Json::Obj(obj)
    };
    // Size cap: whole-field omission only, largest first, never truncation.
    let mut omitted: Vec<String> = Vec::new();
    while duration > 0.0
        && root(&fields, &omitted).to_string_compact().len() as f64
            > SIZE_CAP_BYTES_PER_SEC * duration
    {
        // Candidates (serialized size, field name) with coverage > 0;
        // Python max() breaks size ties by the larger field name.
        let mut best: Option<(usize, &str)> = None;
        for name in &requested {
            let key = field_key(name);
            if let Some((_, value)) = fields.iter().find(|(k, _)| k == key) {
                if value.get("coverage").and_then(|v| v.as_f64()).unwrap_or(0.0) > 0.0 {
                    let cand = (value.to_string_compact().len(), *name);
                    if best.map(|b| cand > b).unwrap_or(true) {
                        best = Some(cand);
                    }
                }
            }
        }
        let Some((_, name)) = best else { break };
        let key = field_key(name);
        let pos = fields.iter().position(|(k, _)| k == key).unwrap();
        let frame_sec = fields[pos].1.get("frame_sec").and_then(|v| v.as_f64()).unwrap_or(0.25);
        let n_frames = fields[pos].1.get("frames").and_then(|v| v.as_f64()).unwrap_or(0.0) as usize;
        let mut replacement = field_obj(
            key,
            frame_sec,
            n_frames,
            0,
            &[(0, "size_cap")],
            vec![("unknown_reason".into(), jstr("size_cap"))],
        );
        // One span covering all frames.
        if let Json::Obj(entries) = &mut replacement {
            for (k, v) in entries.iter_mut() {
                if k == "unknown_spans" {
                    *v = Json::Arr(vec![Json::Obj(vec![
                        ("start_sec".into(), Json::Num(0.0)),
                        (
                            "end_sec".into(),
                            Json::Num(round_dp(n_frames as f64 * frame_sec, 3)),
                        ),
                        ("reason".into(), jstr("size_cap")),
                    ])]);
                }
            }
        }
        fields[pos].1 = replacement;
        omitted.push(key.to_string());
    }
    let result = root(&fields, &omitted);
    validate_connections(&result)?;
    Ok(result)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tone(freq: f64, seconds: f64, amp: f64, harmonics: &[(f64, f64)]) -> Vec<f64> {
        (0..(seconds * SAMPLE_RATE as f64) as usize)
            .map(|i| {
                amp * (2.0 * std::f64::consts::PI * freq * i as f64 / SAMPLE_RATE as f64).sin()
                    + harmonics
                        .iter()
                        .map(|(f, a)| {
                            a * (2.0 * std::f64::consts::PI * f * i as f64
                                / SAMPLE_RATE as f64)
                                .sin()
                        })
                        .sum::<f64>()
            })
            .collect()
    }

    fn build(samples: &[f64], fields: &str, stereo_pair: Option<(&[f64], &[f64])>) -> Json {
        let rows = picture_rows(samples);
        build_connections(
            samples,
            &rows,
            fields,
            stereo_pair,
            Some(samples.len() as f64 / SAMPLE_RATE as f64),
        )
        .unwrap()
    }

    fn at<'a>(obj: &'a Json, key: &str, idx: usize) -> Option<&'a Json> {
        obj.get(key).and_then(|v| v.as_arr()).and_then(|a| a.get(idx))
    }
    fn num(v: Option<&Json>) -> f64 {
        v.and_then(|j| j.as_f64()).unwrap()
    }

    #[test]
    fn parse_canonical_and_error() {
        assert_eq!(parse_connections("all").unwrap(), FIELD_NAMES.to_vec());
        assert_eq!(parse_connections("phase,formant").unwrap(), vec!["formant", "phase"]);
        assert_eq!(parse_connections(" stereo , stereo ").unwrap(), vec!["stereo"]);
        assert!(parse_connections("nope").is_err());
        assert!(parse_connections("all,formant").is_err());
        assert!(parse_connections("").is_err());
    }

    #[test]
    fn all_fields_tone() {
        let samples = tone(440.0, 2.0, 0.4, &[(880.0, 0.2)]);
        let left: Vec<f64> = (0..88200)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 44100.0).sin())
            .collect();
        let right = vec![0.0; 88200];
        let result = build(&samples, "all", Some((&left, &right)));
        validate_connections(&result).unwrap();
        let formant = result.get("formant_track").unwrap();
        let peak0 = formant.get("peaks_hz").unwrap().as_arr().unwrap()[0].as_arr().unwrap()[0]
            .as_f64()
            .unwrap();
        assert!((peak0 - 440.0).abs() < 45.0, "peak0={}", peak0);
        let indep = result.get("independence").unwrap();
        assert_eq!(at(indep, "clusters", 0), Some(&Json::Int(1)));
        assert_eq!(indep.get("grade"), Some(&jstr("estimated")));
        let lattice = result.get("lattice_track").unwrap();
        let f0 = lattice.get("f0_hz").unwrap().as_arr().unwrap()[0].as_arr().unwrap()[0]
            .as_f64()
            .unwrap();
        assert!((f0 - 440.0).abs() < 10.0, "f0={}", f0);
        // First-frame identity continuity is UNKNOWN, never zero.
        assert!(at(lattice, "identity_continuity", 0).unwrap().is_null());
        let split = result.get("split_spectra").unwrap();
        assert!(num(at(split, "holding_fraction", 0)) > 0.5);
        let phase = result.get("picture_phase").unwrap();
        assert!(phase.get("coherence").unwrap().as_arr().unwrap()[0]
            .as_arr()
            .unwrap()
            .iter()
            .any(|v| !v.is_null()));
        let stereo_fine = result.get("stereo_fine").unwrap();
        assert_eq!(num(at(stereo_fine, "balance", 0)), -1.0);
        assert!(result.to_string_compact().len() as f64 / 2.0 < 20000.0);
        // Ints stay ints, integral floats keep .0 (Python json shape).
        let text = result.to_string_compact();
        assert!(text.contains("\"frames\":40"), "{}", &text[..400]);
        assert!(text.contains("\"t0_sec\":0.0"));
        assert!(text.contains("\"clusters\":[1,"));
    }

    #[test]
    fn silence_unknown_never_zero() {
        let result = build(&vec![0.0; SAMPLE_RATE as usize], "all", None);
        for key in ["formant_track", "independence", "lattice_track", "split_spectra"] {
            let field = result.get(key).unwrap();
            assert_eq!(field.get("coverage").unwrap().as_f64(), Some(0.0), "{}", key);
            assert_eq!(field.get("grade"), Some(&jstr("unknown")), "{}", key);
            assert!(!field.get("unknown_spans").unwrap().as_arr().unwrap().is_empty());
        }
        // Adjacent same-reason spans merged into one.
        let spans = result
            .get("formant_track")
            .unwrap()
            .get("unknown_spans")
            .unwrap()
            .as_arr()
            .unwrap();
        assert_eq!(spans.len(), 1);
        assert_eq!(spans[0].get("reason"), Some(&jstr("silence")));
        assert!(result.get("split_spectra").unwrap().get("holding_db").unwrap().as_arr()
            .unwrap()[0]
            .as_arr()
            .unwrap()[0]
            .is_null());
        assert!(at(result.get("independence").unwrap(), "clusters", 0).unwrap().is_null());
        // Mono stereo: all UNKNOWN, reason mono, coverage 0.
        let stereo_fine = result.get("stereo_fine").unwrap();
        assert_eq!(stereo_fine.get("coverage").unwrap().as_f64(), Some(0.0));
        assert_eq!(
            stereo_fine.get("unknown_spans").unwrap().as_arr().unwrap()[0].get("reason"),
            Some(&jstr("mono"))
        );
    }

    #[test]
    fn two_independent_trains() {
        let samples: Vec<f64> = (0..2 * SAMPLE_RATE as usize)
            .map(|i| {
                0.3 * (2.0 * std::f64::consts::PI * 300.0 * i as f64 / SAMPLE_RATE as f64).sin()
                    + 0.3
                        * (2.0 * std::f64::consts::PI * 977.0 * i as f64
                            / SAMPLE_RATE as f64)
                            .sin()
            })
            .collect();
        let result = build(&samples, "independence,lattice", None);
        let clusters = num(at(result.get("independence").unwrap(), "clusters", 0));
        assert!(clusters >= 2.0, "clusters={}", clusters);
        let f0_row =
            result.get("lattice_track").unwrap().get("f0_hz").unwrap().as_arr().unwrap()[0]
                .as_arr()
                .unwrap();
        assert!(!f0_row[1].is_null());
    }

    #[test]
    fn stereo_centred_low_energy_and_too_short() {
        let samples = tone(440.0, 1.0, 0.4, &[]);
        let chan: Vec<f64> = (0..44100)
            .map(|i| 0.4 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 44100.0).sin())
            .collect();
        let centred = build(&samples, "stereo", Some((&chan, &chan)));
        let fine = centred.get("stereo_fine").unwrap();
        assert!(num(at(fine, "balance", 0)).abs() < 0.01);
        assert!((num(at(fine, "correlation", 0)) - 1.0).abs() < 0.01);
        assert!(num(at(fine, "width_side_share", 0)).abs() < 0.01);
        let quiet = vec![0.0; 44100];
        let low = build(&samples, "stereo", Some((&quiet, &quiet)));
        let fine = low.get("stereo_fine").unwrap();
        assert_eq!(fine.get("coverage").unwrap().as_f64(), Some(0.0));
        assert_eq!(
            fine.get("unknown_spans").unwrap().as_arr().unwrap()[0].get("reason"),
            Some(&jstr("low_energy"))
        );
        assert!(at(fine, "balance", 0).unwrap().is_null());
        // Stereo shorter than the mono duration: later frames too_short.
        let short = &chan[..11025];
        let result = build(&samples, "stereo", Some((short, short)));
        let fine = result.get("stereo_fine").unwrap();
        assert_eq!(fine.get("coverage").unwrap().as_f64(), Some(0.25));
        let spans = fine.get("unknown_spans").unwrap().as_arr().unwrap();
        assert_eq!(spans[0].get("reason"), Some(&jstr("too_short")));
    }

    #[test]
    fn tail_and_duration_mismatch() {
        let samples = tone(440.0, 1.13, 0.4, &[]);
        let result = build(&samples, "formant", None);
        let spans = result
            .get("formant_track")
            .unwrap()
            .get("unknown_spans")
            .unwrap()
            .as_arr()
            .unwrap();
        assert_eq!(spans.last().unwrap().get("reason"), Some(&jstr("tail")));
        let rows = picture_rows(&samples);
        let bad =
            build_connections(&samples, &rows, "formant", None, Some(3.0)).unwrap();
        let field = bad.get("formant_track").unwrap();
        assert_eq!(field.get("error"), Some(&jstr("duration_mismatch")));
        assert_eq!(field.get("frames"), Some(&Json::Int(0)));
        assert_eq!(field.get("coverage").unwrap().as_f64(), Some(0.0));
    }

    #[test]
    fn size_cap_whole_field_omission() {
        // 0.25 s: cap is 5000 bytes; v2 grade_detail/subfield_grades
        // bytes push picture_phase over too (whole-field omission).
        let samples = tone(440.0, 0.25, 0.4, &[(880.0, 0.2)]);
        let left: Vec<f64> = (0..11025)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 44100.0).sin())
            .collect();
        let right = vec![0.0; 11025];
        let result = build(&samples, "all", Some((&left, &right)));
        let omitted = result.get("omitted_fields").unwrap().as_arr().unwrap();
        assert_eq!(omitted, &[jstr("split_spectra"), jstr("picture_phase")]);
        let split = result.get("split_spectra").unwrap();
        assert_eq!(split.get("coverage").unwrap().as_f64(), Some(0.0));
        assert_eq!(split.get("unknown_reason"), Some(&jstr("size_cap")));
        assert_eq!(split.get("grade"), Some(&jstr("unknown")));
        assert!(result.to_string_compact().len() <= 5000);
        validate_connections(&result).unwrap();
    }

    #[test]
    fn validator_rejects_unmerged_spans() {
        let samples = vec![0.0; SAMPLE_RATE as usize];
        let mut result = build(&samples, "formant", None);
        if let Json::Obj(entries) = &mut result {
            for (k, v) in entries.iter_mut() {
                if k == "formant_track" {
                    if let Json::Obj(field) = v {
                        for (fk, fv) in field.iter_mut() {
                            if fk == "unknown_spans" {
                                *fv = Json::Arr(vec![
                                    Json::Obj(vec![
                                        ("start_sec".into(), Json::Num(0.0)),
                                        ("end_sec".into(), Json::Num(0.05)),
                                        ("reason".into(), jstr("silence")),
                                    ]),
                                    Json::Obj(vec![
                                        ("start_sec".into(), Json::Num(0.05)),
                                        ("end_sec".into(), Json::Num(0.1)),
                                        ("reason".into(), jstr("silence")),
                                    ]),
                                ]);
                            }
                        }
                    }
                }
            }
        }
        assert!(validate_connections(&result).is_err());
    }

    #[test]
    fn empty_input_all_unknown() {
        let result = build(&[], "all", None);
        for name in FIELD_NAMES {
            let field = result.get(field_key(name)).unwrap();
            assert_eq!(field.get("frames"), Some(&Json::Int(0)), "{}", name);
            assert_eq!(field.get("coverage").unwrap().as_f64(), Some(0.0), "{}", name);
        }
        assert!(result.get("omitted_fields").is_none());
    }
}
