//! Step 6 final pieces: NPC verifier, naming, stereo,
//! fingerprint, eye HTML, confidence, listening bounds.
//! Port of tinytunes_npc.py, ministries/naming.py, stereo.py,
//! fingerprint.py, eye.py, confidence.py, listening.py.
//! Std only. Bounds named: listening MP3 render stays
//! FFmpeg-named (exit 3 in binary), WAV render owned;
//! naming encoder-shaped note joins only when a source
//! report JSON is supplied to the mode (binary contract).
use crate::round_dp_b as round_dp;
use crate::step6::NamingCache;
use crate::step4::{fft, write_float_wav, Cplx};

pub const SR44: f64 = 44100.0;

// ---------------- minimal JSON value ----------------
#[derive(Clone, Debug, PartialEq)]
pub enum Json {
    Null,
    Bool(bool),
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
        match self { Json::Num(n) => Some(*n), _ => None }
    }
    pub fn as_str(&self) -> Option<&str> {
        match self { Json::Str(s) => Some(s), _ => None }
    }
    pub fn as_arr(&self) -> Option<&[Json]> {
        match self { Json::Arr(a) => Some(a), _ => None }
    }
    pub fn is_null(&self) -> bool { matches!(self, Json::Null) }
    pub fn to_string_compact(&self) -> String {
        match self {
            Json::Null => "null".into(),
            Json::Bool(b) => b.to_string(),
            Json::Num(n) => py_num(*n),
            Json::Str(s) => json_quote(s),
            Json::Arr(a) => format!("[{}]", a.iter().map(|v| v.to_string_compact()).collect::<Vec<_>>().join(",")),
            Json::Obj(m) => format!("{{{}}}", m.iter().map(|(k, v)| format!("{}:{}", json_quote(k), v.to_string_compact())).collect::<Vec<_>>().join(",")),
        }
    }
}
pub fn json_quote(s: &str) -> String {
    let mut o = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            '\r' => o.push_str("\\r"),
            '\t' => o.push_str("\\t"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o.push('"');
    o
}
/// Python str(float) approximation for rounded values.
pub fn py_num(v: f64) -> String {
    if v == v.trunc() && v.abs() < 1e16 {
        format!("{:.1}", v)
    } else {
        let s = format!("{}", v);
        s
    }
}
pub fn py_int(v: f64) -> String {
    if v == v.trunc() { format!("{}", v as i64) } else { py_num(v) }
}
pub fn parse_json(text: &str) -> Result<Json, String> {
    let b: Vec<char> = text.chars().collect();
    let mut i = 0usize;
    fn ws(b: &[char], i: &mut usize) {
        while *i < b.len() && b[*i].is_whitespace() { *i += 1; }
    }
    fn val(b: &[char], i: &mut usize) -> Result<Json, String> {
        ws(b, i);
        if *i >= b.len() { return Err("unexpected end of JSON".into()); }
        match b[*i] {
            '{' => {
                *i += 1;
                let mut m = Vec::new();
                ws(b, i);
                if *i < b.len() && b[*i] == '}' { *i += 1; return Ok(Json::Obj(m)); }
                loop {
                    let k = match val(b, i)? {
                        Json::Str(s) => s,
                        _ => return Err("object key not string".into()),
                    };
                    ws(b, i);
                    if *i >= b.len() || b[*i] != ':' { return Err("expected :".into()); }
                    *i += 1;
                    let v = val(b, i)?;
                    m.push((k, v));
                    ws(b, i);
                    if *i < b.len() && b[*i] == ',' { *i += 1; continue; }
                    if *i < b.len() && b[*i] == '}' { *i += 1; break; }
                    return Err("expected , or }".into());
                }
                Ok(Json::Obj(m))
            }
            '[' => {
                *i += 1;
                let mut a = Vec::new();
                ws(b, i);
                if *i < b.len() && b[*i] == ']' { *i += 1; return Ok(Json::Arr(a)); }
                loop {
                    a.push(val(b, i)?);
                    ws(b, i);
                    if *i < b.len() && b[*i] == ',' { *i += 1; continue; }
                    if *i < b.len() && b[*i] == ']' { *i += 1; break; }
                    return Err("expected , or ]".into());
                }
                Ok(Json::Arr(a))
            }
            '"' => {
                *i += 1;
                let mut s = String::new();
                while *i < b.len() {
                    let c = b[*i];
                    *i += 1;
                    match c {
                        '"' => return Ok(Json::Str(s)),
                        '\\' => {
                            if *i >= b.len() { break; }
                            let e = b[*i];
                            *i += 1;
                            match e {
                                'n' => s.push('\n'),
                                't' => s.push('\t'),
                                'r' => s.push('\r'),
                                'b' => s.push('\u{8}'),
                                'f' => s.push('\u{c}'),
                                'u' => {
                                    let hex: String = b[*i..(*i + 4).min(b.len())].iter().collect();
                                    *i += 4;
                                    let mut cp = u32::from_str_radix(&hex, 16).unwrap_or(0xfffd);
                                    if (0xd800..0xdc00).contains(&cp)
                                        && *i + 6 <= b.len() && b[*i] == '\\' && b[*i + 1] == 'u' {
                                        let hex2: String = b[*i + 2..*i + 6].iter().collect();
                                        if let Ok(lo) = u32::from_str_radix(&hex2, 16) {
                                            cp = 0x10000 + ((cp - 0xd800) << 10) + (lo.wrapping_sub(0xdc00));
                                            *i += 6;
                                        }
                                    }
                                    s.push(char::from_u32(cp).unwrap_or('\u{fffd}'));
                                }
                                other => s.push(other),
                            }
                        }
                        c => s.push(c),
                    }
                }
                Err("unterminated string".into())
            }
            't' => { *i += 4; Ok(Json::Bool(true)) }
            'f' => { *i += 5; Ok(Json::Bool(false)) }
            'n' => { *i += 4; Ok(Json::Null) }
            _ => {
                let start = *i;
                while *i < b.len() && "-+0123456789.eE".contains(b[*i]) { *i += 1; }
                let s: String = b[start..*i].iter().collect();
                s.parse::<f64>().map(Json::Num).map_err(|_| format!("bad number {}", s))
            }
        }
    }
    let v = val(&b, &mut i)?;
    Ok(v)
}
fn obj(pairs: Vec<(&str, Json)>) -> Json {
    Json::Obj(pairs.into_iter().map(|(k, v)| (k.to_string(), v)).collect())
}
fn num(v: f64) -> Json { Json::Num(v) }
fn opt_num(v: Option<f64>) -> Json { v.map(Json::Num).unwrap_or(Json::Null) }
fn s(v: &str) -> Json { Json::Str(v.to_string()) }

fn median(vals: &[f64]) -> f64 {
    let mut v = vals.to_vec();
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let n = v.len();
    if n % 2 == 1 { v[n / 2] } else { (v[n / 2 - 1] + v[n / 2]) / 2.0 }
}
fn mean(vals: &[f64]) -> f64 {
    if vals.is_empty() { 0.0 } else { vals.iter().sum::<f64>() / vals.len() as f64 }
}
fn pstdev(vals: &[f64]) -> f64 {
    if vals.is_empty() { return 0.0; }
    let m = mean(vals);
    (vals.iter().map(|v| (v - m) * (v - m)).sum::<f64>() / vals.len() as f64).sqrt()
}
fn hann(frame: usize) -> &'static [f64] {
    // Bundle exact optimisation: cached window, same values.
    static CACHE: std::sync::OnceLock<std::sync::Mutex<std::collections::HashMap<usize, &'static [f64]>>> =
        std::sync::OnceLock::new();
    let cache = CACHE.get_or_init(|| std::sync::Mutex::new(std::collections::HashMap::new()));
    let mut guard = cache.lock().unwrap();
    if let Some(w) = guard.get(&frame) { return w; }
    let leaked: &'static [f64] = Box::leak(
        (0..frame).map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (frame - 1) as f64).cos()).collect::<Vec<_>>().into_boxed_slice());
    guard.insert(frame, leaked);
    leaked
}
fn mag_spectrum(samples: &[f64], start: usize, frame: usize, window: &[f64]) -> Vec<f64> {
    let mut spec: Vec<Cplx> = (0..frame)
        .map(|i| Cplx { re: samples[start + i] * window[i], im: 0.0 })
        .collect();
    fft(&mut spec, false);
    spec[..frame / 2 + 1].iter().map(|c| (c.re * c.re + c.im * c.im).sqrt()).collect()
}

// ---------------- naming ----------------
pub struct NamingFeatures {
    pub bass: f64, pub mid: f64, pub treble: f64,
    pub centroid_hz: Option<f64>, pub flatness: Option<f64>,
    pub partial_frac: f64, pub residual_frac: f64,
    pub env_cv: f64, pub onset_rate: f64, pub crest: f64,
    // Duty cycle (blind pilot fix): quiet fraction + bed level.
    pub quiet_fraction: f64, pub bed_level_db: f64,
    pub pitch_median_hz: Option<f64>, pub pitch_confidence: f64,
    // Audibility/DC gates (B4/B5) + core bound (G3), naming.py parity.
    pub rms_db: f64, pub peak_db: f64,
    pub dc_offset: f64, pub dc_share: f64,
    pub ultrasonic_share: f64, pub above_core_share: f64,
    pub duration_sec: f64,
    // Shared-measurement features (corpus-blind fix v2,
    // measure.py parity): pitch presence/movement/bin share,
    // active/relative quiet, onset regularity, syllabic
    // share, HF tonal share, voice terms.
    pub pitch_presence: f64, pub pitch_movement_cents: f64,
    pub pitch_bin_share: f64,
    pub active_quiet_fraction: f64,
    pub relative_quiet_fraction: f64,
    pub onset_regularity: f64, pub syllabic_share: f64,
    pub hf_tonal_share: f64,
    pub vt_pitch: f64, pub vt_formant: f64, pub vt_movement: f64,
    pub vt_syllabic: f64, pub vt_breath: f64, pub vt_richness: f64,
}
pub fn naming_features(samples_in: &[f64]) -> NamingFeatures {
    naming_features_cached(samples_in, 0, &mut NamingCache::default())
}

pub fn naming_features_cached(samples_in: &[f64], offset: usize,
                              cache: &mut NamingCache) -> NamingFeatures {
    // B2/B8 defence in depth, naming.py parity.
    let cleaned: Vec<f64>;
    let samples: &[f64] = if samples_in.iter()
        .any(|v| !v.is_finite() || v.abs() > 4.0) {
        cleaned = samples_in.iter().map(|v| {
            if v.is_finite() { v.clamp(-4.0, 4.0) } else { 0.0 }
        }).collect();
        &cleaned
    } else { samples_in };
    let frame = 4096usize;
    let hop = 2048usize;
    let window = hann(frame);
    let bins = frame / 2 + 1;
    let (mut bass, mut mid, mut treble) = (0.0, 0.0, 0.0);
    let (mut ultrasonic_power, mut above_core_power) = (0.0, 0.0);
    let mut total = 0.0;
    let mut keep_power = 0.0;
    let mut centroid_num = 0.0;
    let mut hf_power = 0.0;
    // Accumulated power spectrum for voice-term harmonics
    // (measure.py spectrum, same frames as band power).
    let mut spectrum = vec![0.0; bins];
    let mut flatness_values = Vec::new();
    let mut start = 0usize;
    while start + frame <= samples.len() {
        let mag = cache.mag(&samples[start..], offset + start, frame, window);
        let power: Vec<f64> = mag.iter().map(|m| m * m).collect();
        total += power.iter().sum::<f64>();
        for b in 0..bins {
            let freq = b as f64 * SR44 / frame as f64;
            centroid_num += power[b] * freq;
            spectrum[b] += power[b];
            if freq >= 16000.0 { ultrasonic_power += power[b]; }
            if freq >= 8000.0 { above_core_power += power[b]; }
            // HF bins 4-8 kHz (measure.py _HF_BINS slice:
            // first bin >= 4000 to first bin >= 8000).
            if (4000.0..8000.0).contains(&freq) { hf_power += power[b]; }
            if (20.0..250.0).contains(&freq) { bass += power[b]; }
            else if (250.0..4000.0).contains(&freq) { mid += power[b]; }
            else if (4000.0..18000.0).contains(&freq) { treble += power[b]; }
        }
        let mut peaks: Vec<usize> = (4..bins - 1)
            .filter(|&b| mag[b] > mag[b - 1] && mag[b] >= mag[b + 1])
            .collect();
        // Python heapq.nlargest is stable: equal magnitudes
        // keep ascending bin order (flat click spectra tie
        // everywhere; unstable order changed partial_frac).
        if peaks.len() > 128 {
            peaks.select_nth_unstable_by(127, |&a, &b| {
                mag[b].partial_cmp(&mag[a]).unwrap().then_with(|| a.cmp(&b))
            });
            peaks.truncate(128);
        }
        let mut keep = vec![false; bins];
        for &b in peaks.iter().take(128) {
            keep[b] = true;
            if b > 0 { keep[b - 1] = true; }
            if b < bins - 1 { keep[b + 1] = true; }
        }
        keep_power += (0..bins).filter(|&b| keep[b]).map(|b| power[b]).sum::<f64>();
        let mean_mag = mag.iter().sum::<f64>() / bins as f64;
        if mean_mag > 0.0 {
            let geo = (mag.iter().map(|m| (m + 1e-12).ln()).sum::<f64>() / bins as f64).exp();
            flatness_values.push(geo / mean_mag);
        }
        start += hop;
    }
    let band = |v: f64| if total > 0.0 { round_dp(v / total, 3) } else { 0.0 };
    let partial_frac_raw = if total > 0.0 { keep_power / total } else { 0.0 };
    let w = 441usize;
    let mut env = Vec::new();
    let mut st = 0usize;
    while st + w <= samples.len() {
        env.push((samples[st..st + w].iter().map(|v| v * v).sum::<f64>() / w as f64 + 1e-18).sqrt());
        st += w;
    }
    let env_mean = mean(&env);
    let env_cv = if env_mean != 0.0 { pstdev(&env) / env_mean } else { 0.0 };
    let quiet_thr = 10f64.powf(-50.0 / 20.0);
    let quiet_fraction = if env.is_empty() { 0.0 } else {
        env.iter().filter(|e| **e < quiet_thr).count() as f64 / env.len() as f64
    };
    let bed_level_db = if env.is_empty() { -140.0 } else {
        let mut sorted = env.clone();
        sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
        let bed_idx = ((0.10 * sorted.len() as f64) as usize)
            .min(sorted.len() - 1);
        let bed = sorted[bed_idx];
        (-140.0f64).max(20.0 * bed.max(1e-9).log10())
    };
    // Sparseness relative to the sound (measure.py mechanism
    // 5): quiet inside the active span, and quiet below a
    // floor relative to the loudest envelope frame.
    let loud_idx: Vec<usize> = env.iter().enumerate()
        .filter(|(_, e)| **e >= quiet_thr).map(|(i, _)| i).collect();
    let active_quiet_fraction = if loud_idx.is_empty() {
        quiet_fraction
    } else {
        let span = &env[loud_idx[0]..loud_idx[loud_idx.len() - 1] + 1];
        span.iter().filter(|e| **e < quiet_thr).count() as f64
            / span.len() as f64
    };
    let env_peak = env.iter().cloned().fold(0.0, f64::max);
    let rel_thr = quiet_thr.max(env_peak * 10f64.powf(-40.0 / 20.0));
    let relative_quiet_fraction = if env.is_empty() { 0.0 } else {
        env.iter().filter(|e| **e < rel_thr).count() as f64
            / env.len() as f64
    };
    let duration = samples.len() as f64 / SR44;
    let jumps: Vec<f64> = env.windows(2)
        .map(|p| (p[1] + 1e-9).ln() - (p[0] + 1e-9).ln())
        .collect();
    // Syllabic modulation share (measure.py): envelope-
    // spectrum power in 2-8 Hz over 0.5-20 Hz. Envelope is
    // 100 Hz sampled; pair-average downsample above 8192
    // frames (dropping a trailing odd frame) and scale the
    // rate by the downsample ratio, exactly as Python.
    let mut syllabic_share = 0.0;
    if env.len() >= 64 {
        let mut env_ds = env.clone();
        while env_ds.len() > 8192 {
            env_ds = (0..env_ds.len() - 1).step_by(2)
                .map(|i| (env_ds[i] + env_ds[i + 1]) / 2.0)
                .collect();
        }
        let rate = 100.0 * env_ds.len() as f64 / env.len() as f64;
        let mean_e = mean(&env_ds);
        let mut n_fft = 1usize;
        while n_fft < env_ds.len() { n_fft *= 2; }
        let denom = (env_ds.len() - 1).max(1) as f64;
        let mut spec: Vec<Cplx> = (0..n_fft).map(|i| {
            if i < env_ds.len() {
                let hann = 0.5 - 0.5
                    * (2.0 * std::f64::consts::PI * i as f64 / denom).cos();
                Cplx { re: (env_ds[i] - mean_e) * hann, im: 0.0 }
            } else {
                Cplx { re: 0.0, im: 0.0 }
            }
        }).collect();
        fft(&mut spec, false);
        let (mut band, mut total_band) = (0.0, 0.0);
        for b in 1..n_fft / 2 {
            let freq = b as f64 * rate / n_fft as f64;
            let power = spec[b].re * spec[b].re
                + spec[b].im * spec[b].im;
            if (0.5..=20.0).contains(&freq) {
                total_band += power;
                if (2.0..=8.0).contains(&freq) { band += power; }
            }
        }
        syllabic_share = if total_band != 0.0 {
            band / total_band
        } else { 0.0 };
    }
    let onset_times: Vec<f64> = jumps.iter().enumerate()
        .filter(|(_, j)| **j > 0.5)
        .map(|(i, _)| (i + 1) as f64 * w as f64 / SR44)
        .collect();
    let onset_rate = if duration > 0.0 {
        onset_times.len() as f64 / duration
    } else { 0.0 };
    // Onset regularity (measure.py): 1 - CV of inter-onset
    // intervals. Fewer than 3 onsets: no regularity claim.
    let onset_regularity = if onset_times.len() >= 3 {
        let intervals: Vec<f64> = onset_times.windows(2)
            .map(|p| p[1] - p[0]).collect();
        let mean_iv = mean(&intervals);
        if mean_iv != 0.0 {
            (1.0 - pstdev(&intervals) / mean_iv).max(0.0)
        } else { 0.0 }
    } else { 0.0 };
    let rms = if samples.is_empty() { 0.0 } else {
        (samples.iter().map(|v| v * v).sum::<f64>() / samples.len() as f64).sqrt()
    };
    let peak = samples.iter().map(|v| v.abs()).fold(0.0, f64::max);
    let crest = peak / (rms + 1e-12);
    let dc_offset = if samples.is_empty() { 0.0 } else { mean(samples) };
    let dc_share = if rms > 0.0 { dc_offset * dc_offset / (rms * rms) } else { 0.0 };
    // measure.py pitch FFT is 8192 (B12) and attempted
    // frames are seg RMS >= quiet_thr (-50 dBFS); fingerprint
    // keeps its own 16384 and 1e-4 gate (fingerprint.py),
    // hence the size/threshold arguments.
    let (pitches, confs, pitch_bins) =
        pitch_track_cached(samples, offset, 0.3, 8192, quiet_thr, cache);
    let pitch_presence = if pitch_bins.is_empty() { 0.0 } else {
        pitches.len() as f64 / pitch_bins.len() as f64
    };
    let pitch_median_raw = if pitches.is_empty() {
        None
    } else {
        Some(median(&pitches))
    };
    let pitch_movement_cents = match pitch_median_raw {
        Some(m) if pitches.len() > 1 && m != 0.0 => pstdev(
            &pitches.iter()
                .map(|p| 1200.0 * (p / m).log2()).collect::<Vec<_>>()),
        _ => 0.0,
    };
    // Pitch-bin share: of the 0.25 s bins containing an
    // envelope onset, the share whose pitch frame tracked.
    // No onset bins: the share is the presence itself
    // (vacuous case, measure.py).
    let onset_bins: std::collections::HashSet<usize> = jumps.iter()
        .enumerate()
        .filter(|(_, j)| **j > 0.5)
        .map(|(i, _)| ((i + 1) as f64 * w as f64 / SR44 / 0.25) as usize)
        .collect();
    let pitched_bins: std::collections::HashSet<usize> = pitch_bins.iter()
        .filter(|(_, c)| *c > 0.3).map(|(b, _)| *b).collect();
    let pitch_bin_share = if onset_bins.is_empty() {
        pitch_presence
    } else {
        onset_bins.intersection(&pitched_bins).count() as f64
            / onset_bins.len() as f64
    };
    let centroid_hz = if total > 0.0 {
        Some((centroid_num / total).round_ties_even())
    } else {
        None
    };
    let (vt_pitch, vt_formant, vt_movement,
         vt_syllabic, vt_breath, vt_richness) = voice_terms(
        &spectrum, frame, pitch_median_raw,
        if confs.is_empty() { 0.0 } else { median(&confs) },
        pitch_movement_cents, env_cv, onset_rate,
        1.0 - partial_frac_raw, centroid_hz);
    NamingFeatures {
        bass: band(bass), mid: band(mid), treble: band(treble),
        centroid_hz,
        flatness: if flatness_values.is_empty() { None } else { Some(round_dp(median(&flatness_values), 4)) },
        partial_frac: round_dp(partial_frac_raw, 3),
        residual_frac: round_dp(1.0 - partial_frac_raw, 3),
        env_cv: round_dp(env_cv, 3),
        quiet_fraction: round_dp(quiet_fraction, 3),
        bed_level_db: round_dp(bed_level_db, 2),
        onset_rate: round_dp(onset_rate, 2),
        crest: round_dp(crest, 2),
        pitch_median_hz: if pitches.is_empty() { None } else { Some(median(&pitches).round_ties_even()) },
        pitch_confidence: if confs.is_empty() { 0.0 } else { round_dp(median(&confs), 3) },
        rms_db: round_dp(20.0 * rms.max(1e-7).log10(), 2),
        peak_db: round_dp(20.0 * peak.max(1e-7).log10(), 2),
        dc_offset: round_dp(dc_offset, 6),
        dc_share: round_dp(dc_share, 4),
        ultrasonic_share: if total > 0.0 { round_dp(ultrasonic_power / total, 4) } else { 0.0 },
        above_core_share: if total > 0.0 { round_dp(above_core_power / total, 4) } else { 0.0 },
        duration_sec: round_dp(samples.len() as f64 / SR44, 3),
        pitch_presence: round_dp(pitch_presence, 3),
        pitch_movement_cents: round_dp(pitch_movement_cents, 1),
        pitch_bin_share: round_dp(pitch_bin_share, 3),
        active_quiet_fraction: round_dp(active_quiet_fraction, 3),
        relative_quiet_fraction: round_dp(relative_quiet_fraction, 3),
        onset_regularity: round_dp(onset_regularity, 3),
        syllabic_share: round_dp(syllabic_share, 3),
        hf_tonal_share: if total > 0.0 { round_dp(hf_power / total, 4) } else { 0.0 },
        vt_pitch: round_dp(vt_pitch, 4),
        vt_formant: round_dp(vt_formant, 4),
        vt_movement: round_dp(vt_movement, 4),
        vt_syllabic: round_dp(vt_syllabic, 4),
        vt_breath: round_dp(vt_breath, 4),
        vt_richness: round_dp(vt_richness, 4),
    }
}
/// Rust-parity voice terms (measure.py _voice_terms, A5
/// subset; no melody input). Harmonics H1-H10 from the
/// accumulated naming spectrum; blend/alias-suspect pitch
/// zeroes pitch/formant (and blend zeroes movement), as in
/// the evidence channel. Returns (pitch, formant, movement,
/// syllabic, breath, richness), unrounded.
#[allow(clippy::too_many_arguments)]
fn voice_terms(
    spectrum: &[f64], frame: usize, pitch: Option<f64>,
    pitch_conf: f64, movement_cents: f64, env_cv: f64,
    onset_rate: f64, residual_frac: f64, centroid: Option<f64>,
) -> (f64, f64, f64, f64, f64, f64) {
    let pitch = pitch.filter(|p| *p != 0.0);
    let mut harmonics = vec![0.0; 10];
    if let Some(p) = pitch {
        for k in 1..=10usize {
            let target = k as f64 * p;
            if target > 16000.0 {
                harmonics[k - 1] = 0.0;
                continue;
            }
            let band_max = (0..spectrum.len())
                .filter(|&b| {
                    let freq = b as f64 * SR44 / frame as f64;
                    target * 0.94 < freq && freq < target * 1.06
                })
                .map(|b| spectrum[b])
                .fold(None::<f64>, |a, v| {
                    Some(a.map(|x: f64| x.max(v)).unwrap_or(v))
                });
            harmonics[k - 1] = band_max.map(|v| v.sqrt()).unwrap_or(0.0);
        }
        let base = harmonics[0] + 1e-18;
        for h in harmonics.iter_mut() { *h /= base; }
    }
    let blend = pitch.is_some()
        && harmonics[1..].iter().cloned().fold(0.0, f64::max) > 10.0;
    // Python: bool(pitch and centroid and centroid < 0.5*pitch)
    // -- a rounded centroid of 0 is falsy, not suspect.
    let suspect = match (pitch, centroid) {
        (Some(p), Some(c)) => c != 0.0 && c < 0.5 * p,
        _ => false,
    };
    // Naming voice range (measure.py range_factor), wider
    // than the evidence channel's human 70-400 Hz: full
    // 70-650 Hz, half 50-70 and 650-800, zero above 800.
    let range_factor = match pitch {
        None => 0.0,
        Some(p) if (70.0..=650.0).contains(&p) => 1.0,
        Some(p) if (50.0..70.0).contains(&p)
            || (650.0 < p && p <= 800.0) => 0.5,
        Some(_) => 0.0,
    };
    let vt_pitch = if pitch.is_some() && !suspect && !blend {
        pitch_conf * range_factor
    } else {
        0.0
    };
    let mut vt_formant = 0.0;
    if let Some(p) = pitch {
        if !blend && !suspect {
            let h10: Vec<f64> = harmonics.iter()
                .map(|h| h.min(10.0)).collect();
            let mut best = 0.0f64;
            for i in 2..10usize {
                let neighbours: Vec<f64> = if i < 9 {
                    vec![h10[i - 1], h10[i + 1]]
                } else {
                    vec![h10[i - 1]]
                };
                let ratio = h10[i] / (mean(&neighbours) + 1e-9);
                let mut peakiness = clamp01((ratio - 1.0) / 2.0)
                    * clamp01(h10[i] / 0.4);
                if !(300.0..=3500.0).contains(&((i + 1) as f64 * p)) {
                    peakiness *= 0.3;
                }
                best = best.max(peakiness);
            }
            let h3plus = h10[2..].iter().cloned().fold(f64::MIN, f64::max);
            let envelope_rise = clamp01(
                (h3plus / h10[0].max(h10[1]).max(1e-9) - 1.0) / 2.0);
            vt_formant = best.max(envelope_rise);
        }
    }
    let vt_movement = if pitch.is_some() && !blend {
        if movement_cents <= 120.0 {
            clamp01(movement_cents / 20.0)
        } else {
            0.3f64.max(1.0 - (movement_cents - 120.0) / 300.0)
        }
    } else {
        0.0
    };
    let vt_syllabic = clamp01(env_cv / 0.35)
        * (1.0 - clamp01((env_cv - 1.2) / 1.5))
        * clamp01(onset_rate / 0.5);
    let vt_breath = clamp01((residual_frac - 0.015) / 0.06)
        * (1.0 - clamp01((residual_frac - 0.3) / 0.3));
    let brightness = harmonics[4..].iter()
        .map(|h| { let c = h.min(2.0); c * c })
        .sum::<f64>().min(4.0);
    let vt_richness = clamp01(brightness / 0.5);
    (vt_pitch, vt_formant, vt_movement,
     vt_syllabic, vt_breath, vt_richness)
}
/// Pitch track plus every attempted 0.25 s bin (bin index,
/// conf) -- measure.py pitch_bins: bins below the segment
/// RMS gate (`rms_min`: quiet_thr -50 dBFS for naming,
/// 1e-4 for fingerprint.py parity) are not attempted and
/// do not appear, so pitch_presence's denominator counts
/// attempted frames only.
fn pitch_track_cached(samples: &[f64], offset: usize, conf_min: f64,
                      fft_size: usize, rms_min: f64, cache: &mut NamingCache)
    -> (Vec<f64>, Vec<f64>, Vec<(usize, f64)>) {
    let (pf, ph) = (4410usize, 11025usize);
    let (mut pitches, mut confs) = (Vec::new(), Vec::new());
    let mut pitch_bins: Vec<(usize, f64)> = Vec::new();
    let mut st = 0usize;
    while st + pf < samples.len() {
        if let Some((pitch, conf)) = cache.pitch(
            &samples[st..st + pf], offset + st, fft_size, rms_min, true) {
            pitch_bins.push((st / ph, conf));
            if conf > conf_min {
                pitches.push(pitch);
                confs.push(conf);
            }
        }
        st += ph;
    }
    (pitches, confs, pitch_bins)
}

#[allow(dead_code)]
fn pitch_track(samples: &[f64], conf_min: f64, fft_size: usize,
               rms_min: f64)
    -> (Vec<f64>, Vec<f64>, Vec<(usize, f64)>) {
    let (pf, ph) = (4410usize, 11025usize);
    let (mut pitches, mut confs) = (Vec::new(), Vec::new());
    let mut pitch_bins: Vec<(usize, f64)> = Vec::new();
    let mut st = 0usize;
    while st + pf < samples.len() {
        let seg = &samples[st..st + pf];
        let rms = (seg.iter().map(|v| v * v).sum::<f64>() / pf as f64).sqrt();
        if rms >= rms_min {
            let m = mean(seg);
            let mut spec: Vec<Cplx> = (0..fft_size)
                .map(|i| Cplx { re: if i < pf { seg[i] - m } else { 0.0 }, im: 0.0 })
                .collect();
            fft(&mut spec, false);
            let mut ac: Vec<Cplx> = spec.iter()
                .map(|c| Cplx { re: c.re * c.re + c.im * c.im, im: 0.0 })
                .collect();
            fft(&mut ac, true);
            let (lo, hi) = (44100 / 800, 44100 / 60);
            // Python max(range, key=...) keeps the FIRST lag
            // on ties; Iterator::max_by would keep the last.
            let mut lag = lo;
            for i in lo + 1..hi {
                if ac[i].re > ac[lag].re { lag = i; }
            }
            let conf = ac[lag].re / (ac[0].re + 1e-18);
            pitch_bins.push((st / ph, conf));
            if conf > conf_min {
                pitches.push(SR44 / lag as f64);
                confs.push(conf);
            }
        }
        st += ph;
    }
    (pitches, confs, pitch_bins)
}
fn features_json(f: &NamingFeatures) -> Json {
    obj(vec![
        ("bands", obj(vec![("bass", num(f.bass)), ("mid", num(f.mid)), ("treble", num(f.treble))])),
        ("centroid_hz", opt_num(f.centroid_hz)),
        ("flatness", opt_num(f.flatness)),
        ("partial_frac", num(f.partial_frac)),
        ("residual_frac", num(f.residual_frac)),
        ("env_cv", num(f.env_cv)),
        ("quiet_fraction", num(f.quiet_fraction)),
        ("bed_level_db", num(f.bed_level_db)),
        ("onset_rate_per_sec", num(f.onset_rate)),
        ("crest", num(f.crest)),
        ("pitch_median_hz", opt_num(f.pitch_median_hz)),
        ("pitch_confidence", num(f.pitch_confidence)),
        ("rms_db", num(f.rms_db)), ("peak_db", num(f.peak_db)),
        ("dc_offset", num(f.dc_offset)), ("dc_share", num(f.dc_share)),
        ("ultrasonic_share", num(f.ultrasonic_share)),
        ("above_core_share", num(f.above_core_share)),
        ("duration_sec", num(f.duration_sec)),
        ("pitch_presence", num(f.pitch_presence)),
        ("pitch_movement_cents", num(f.pitch_movement_cents)),
        ("pitch_bin_share", num(f.pitch_bin_share)),
        ("active_quiet_fraction", num(f.active_quiet_fraction)),
        ("relative_quiet_fraction", num(f.relative_quiet_fraction)),
        ("onset_regularity", num(f.onset_regularity)),
        ("syllabic_share", num(f.syllabic_share)),
        ("hf_tonal_share", num(f.hf_tonal_share)),
        ("vt_pitch", num(f.vt_pitch)),
        ("vt_formant", num(f.vt_formant)),
        ("vt_movement", num(f.vt_movement)),
        ("vt_syllabic", num(f.vt_syllabic)),
        ("vt_breath", num(f.vt_breath)),
        ("vt_richness", num(f.vt_richness)),
    ])
}
// --- Scored route competition (corpus-blind fix v2) ---
// Port of ministries/naming.py route_scores()/_compete()/
// name_from_features(), term-for-term: after the hard gates
// (audibility/DC/ultrasonic/core-bound) 8 texture routes
// score in [0,1] and compete; winner by score, fixed tie
// priority, evidence names top-2 + margin. Features rounded
// 6dp round-half-even before scoring, scores rounded 6dp,
// confidence 2dp round-half-even, margin <0.02 contested
// with confidence capped 0.60, mixed only when best score
// <0.35 at confidence 0.50. High-frequency labels remain
// hard-gated only; no vocabulary change.
const ROUTE_PRIORITY: [&str; 8] = ["voice", "voice_range",
    "percussive", "sparse", "noise", "bass", "layered", "pad"];
const MIXED_FLOOR: f64 = 0.35;
const CONTESTED_MARGIN: f64 = 0.02;

fn route_label(route: &str) -> &'static str {
    match route {
        "voice" => "sustained pitched source, voice-like",
        "voice_range" => "sustained pitched source, voice-like range",
        "percussive" => "percussive / rhythmic hits",
        "sparse" => "sparse events in silence",
        "noise" => "noise-like sound, no stable pitch",
        "bass" => "dense bass-heavy sound",
        "layered" => "tonal layered sound with rhythmic layer",
        "pad" => "sustained tonal bed / pad, no single pitch",
        _ => unreachable!(),
    }
}
fn route_unknown(route: &str) -> &'static str {
    match route {
        "voice" | "voice_range" => "voice vs instrument, words",
        "percussive" => "which drum/instrument",
        "sparse" => "what the events are",
        "noise" => "exact noise source",
        "bass" => "individual sources, acoustic vs electronic",
        "layered" => "individual sources",
        "pad" => "which instrument",
        _ => unreachable!(),
    }
}
fn ramp(x: f64, lo: f64, hi: f64) -> f64 {
    ((x - lo) / (hi - lo)).max(0.0).min(1.0)
}
fn inv_ramp(x: f64, lo: f64, hi: f64) -> f64 {
    1.0 - ramp(x, lo, hi)
}
/// Per-route scores in [0,1], in Python route_scores()
/// insertion order (sparse, noise, percussive, voice,
/// voice_range, pad, bass, layered). Every term is a
/// normalized feature with stated anchors; summation order
/// is the order written in naming.py and mirrored here.
/// Python's `g(k, d)` is round(float(f.get(k, d) or 0.0), 6):
/// a present 0.0 stays 0.0, missing takes the default; the
/// Rust struct always carries the feature, so the defaults
/// (residual 1-partial, active/relative quiet = quiet) only
/// matter for a feature dict missing the key, which the
/// struct cannot represent.
pub fn route_scores(f: &NamingFeatures) -> [(&'static str, f64); 8] {
    let g = |v: f64| round_dp(v, 6);
    let bass = g(f.bass);
    let mid = g(f.mid);
    let partial = g(f.partial_frac);
    let residual = g(f.residual_frac);
    let flatness = g(f.flatness.unwrap_or(0.0));
    let pitch_conf = g(f.pitch_confidence);
    let pitch = f.pitch_median_hz.unwrap_or(0.0);
    let onset = g(f.onset_rate);
    let env_cv = g(f.env_cv);
    let quiet = g(f.quiet_fraction);
    let active_quiet = g(f.active_quiet_fraction);
    let relative_quiet = g(f.relative_quiet_fraction);
    let presence = g(f.pitch_presence);
    let bin_share = g(f.pitch_bin_share);
    let centroid = f.centroid_hz.unwrap_or(0.0);
    let hf_share = g(f.hf_tonal_share);
    let vt_pitch = g(f.vt_pitch);
    let vt_formant = g(f.vt_formant);
    let vt_movement = g(f.vt_movement);
    // Voice-like is the low-pitch route; voice-range the
    // broader one. Pitch factor anchors: full at <=220 Hz
    // (voice) / 70-500 Hz (range), fading outside.
    let low_factor = if pitch != 0.0 {
        inv_ramp(pitch, 220.0, 420.0)
    } else { 0.0 };
    let regularity = g(f.onset_regularity);
    let syllabic = g(f.syllabic_share);
    // Sparse: quiet share + quiet inside the active span.
    // Side terms gated by quiet evidence and by onset rate:
    // a hit train at 2-5 onsets/s is percussive texture, not
    // sparse events, however quiet between hits (clap trains).
    // Residual band-pass favours event-like residual over
    // pure noise residue (pouring) and pure tone (horn).
    // Two composite terms (quiet evidence; event texture),
    // each normalized to [0,1] (A5 term bound).
    let mut sparse = (
        0.50 * (0.40 * ramp(quiet, 0.55, 0.85)
                + 0.10 * ramp(relative_quiet, 0.50, 0.85)
                + 0.50 * ramp(active_quiet, 0.30, 0.70))
        + (0.15 * inv_ramp(onset, 0.6, 2.5)
           + 0.10 * ramp(env_cv, 0.8, 1.8)
           + 0.10 * inv_ramp(flatness, 0.15, 0.45)
           + 0.15 * ramp(residual, 0.05, 0.18)
           * inv_ramp(residual, 0.25, 0.45))
        * ramp(quiet.max(relative_quiet), 0.25, 0.55)
        // Onset gate applies to broadband hit trains; tonal
        // sparse bursts keep side evidence.
        * inv_ramp(onset, 1.0, 2.2)
            .max(inv_ramp(flatness, 0.15, 0.45)
                * inv_ramp(onset, 2.5, 4.0))) * (
        // Regular syllabic hit trains are percussive texture,
        // not sparse events (slow clap trains, FIX2).
        1.0 - 0.35 * ramp(regularity, 0.15, 0.50)
        * ramp(syllabic, 0.20, 0.50) * ramp(onset, 0.8, 1.5));
    // Noise: flat spectrum and/or extreme residual, no
    // stable pitch, sounding bed, steady-ish envelope.
    // Bed-continuity terms are gated by spectral evidence:
    // a harmonic kind with low flatness and low residual
    // (train) must not accumulate noise score from
    // continuity terms alone.
    let noise = (
        0.25 * ramp(flatness, 0.08, 0.35)
        + 0.15 * ramp(residual, 0.03, 0.20)
        + 0.10 * inv_ramp(pitch_conf, 0.35, 0.75)
        + 0.15 * inv_ramp(active_quiet, 0.30, 0.70)
        + 0.10 * inv_ramp(env_cv, 0.35, 0.90)
        + 0.25 * ramp(residual, 0.65, 0.90)) * ramp(flatness, 0.05, 0.20)
        .max(ramp(residual, 0.20, 0.50)) * inv_ramp(active_quiet, 0.65, 0.90)
        .max(inv_ramp(env_cv, 0.50, 1.00)) * inv_ramp(bass, 0.85, 0.98) * (
        // Flat-spectrum bed bursting at hit rate is event
        // texture (boom/crackle claps), not a steady bed (FIX2).
        1.0 - 0.30 * ramp(env_cv, 0.70, 1.10)
        * ramp(flatness, 0.55, 0.70) * ramp(onset, 3.0, 6.0));
    // Percussive: fast onsets (chirp texture discounted),
    // envelope variation in the hit band (calls/sparse
    // events burst harder, beds steadier), low presence,
    // partials not near-pure, non-flat spectrum, syllabic
    // articulation, regular pulse trains, and the hit-train
    // composite (onsets + quiet between hits + bursty
    // envelope). Syllabic term discounted by HF share:
    // chirp beds articulate too, but above the core bound
    // texture they are pad/noise, not hits.
    // Hit composite also carries fast-hit evidence (onset
    // 4-7/s, bursty envelope, not bass-dominated: snore/thunder
    // bursts are not hits) and rhythmic-bass evidence (onset
    // 2.5-4.5/s, env 0.75-0.9, bass-dominated pulse trains).
    let hit_composite = (ramp(onset, 1.0, 2.0)
        * ramp(active_quiet, 0.20, 0.55)
        * ramp(env_cv, 0.80, 1.60)
        * inv_ramp(presence, 0.50, 0.90))
        .max(ramp(onset, 4.0, 7.0)
            * ramp(env_cv, 0.45, 0.75)
            * inv_ramp(bass, 0.30, 0.60))
        .max(ramp(onset, 3.0, 5.0) * ramp(env_cv, 0.42, 0.62)
            * ramp(bass, 0.75, 0.92));
    let mut percussive =
        0.20 * ramp(onset, 0.5, 2.0) * inv_ramp(hf_share, 0.15, 0.50)
        + 0.15 * ramp(env_cv, 0.35, 0.65) * inv_ramp(env_cv, 0.85, 1.3)
        + 0.15 * (inv_ramp(presence, 0.35, 0.80)
                  + inv_ramp(partial, 0.82, 0.95)
                  + inv_ramp(flatness, 0.15, 0.45)) / 3.0
        + 0.15 * ramp(syllabic, 0.20, 0.50)
        * inv_ramp(hf_share, 0.15, 0.50)
        * ramp(env_cv, 0.30, 0.55)
        + 0.15 * ramp(regularity, 0.15, 0.50)
        * ramp(onset, 0.5, 1.5)
        + 0.20 * hit_composite;
    // Voice routes: pitch in range + formant + pitch
    // presence through events + pitch-partial conjunction +
    // movement + low treble share. Common evidence is gated
    // by bass share: a bass-dominated pitched decay (drum,
    // motor hum) is not voice texture however clean its
    // pitch; real calls sit in the mid band. Harmonic
    // richness is NOT used: on real audio it is alias
    // artefact (stage-0 audit).
    let treble = g(f.treble);
    let voice_common = (
        0.20 * vt_formant
        + 0.15 * (2.0 * ramp(presence, 0.30, 0.80)
                  + ramp(bin_share, 0.25, 0.75)) / 3.0
        + 0.30 * ramp(partial, 0.80, 0.95)
        * ramp(pitch_conf, 0.50, 0.85)
        + 0.05 * vt_movement
        + 0.05 * inv_ramp(treble, 0.03, 0.15)
        ) * inv_ramp(bass, 0.50, 0.80).max(
                ramp(partial, 0.95, 0.99)
                * inv_ramp(env_cv, 0.10, 0.30));
    // Voice-like is the low-pitch label: common evidence is
    // scaled by the low factor so a 678 Hz alarm beep cannot
    // tie voice-like with voice-like-range and win on tie
    // priority; above the low band only the range label fires.
    // Sung voice over a rhythmic mixture (onsets 0.8-2+/s,
    // steady-ish envelope) is mixture texture, not a solo
    // voice: discount both voice routes there. Bursty
    // envelope (env > 0.9: pitched calls, snore bursts)
    // keeps full voice evidence. Solo sustained voice
    // (few onsets, not bass-dominated) is boosted: a steady
    // pitched source with formant evidence is voice texture
    // even when a pad bed scores nearby. Motor hum is
    // bass-dominated, so the boost cannot fire there.
    let voice_factor = (
        1.0 - 0.80 * ramp(onset, 0.8, 2.0)
        * inv_ramp(env_cv, 0.50, 0.90)) * (
        1.0 + 0.15 * inv_ramp(onset, 0.6, 1.2)
        * inv_ramp(bass, 0.50, 0.80));
    // Voice-like (low label) also needs pitch confidence and
    // near-pure partials; otherwise the range label carries
    // the same evidence without claiming the low band.
    let low_factor = low_factor * ramp(pitch_conf, 0.60, 0.80)
        * ramp(partial, 0.90, 0.95);
    let voice = (0.25 * vt_pitch + voice_common)
        * low_factor * voice_factor;
    let voice_range = (0.25 * vt_pitch + voice_common)
        * voice_factor;
    // Pad: near-pure partials with few onsets, no voice-range
    // pitch, not bass-dominated, non-flat spectrum. Gated
    // down when the material is a bass+mid mixture with a
    // steady envelope (layered music, not a single bed) and
    // when quiet dominates the active span (sparse tonal
    // events are sparse texture, not a bed).
    let mixture = ramp(mid, 0.30, 0.65).min(ramp(bass, 0.03, 0.09));
    let mut pad = (
        0.30 * ramp(partial, 0.70, 0.90) * inv_ramp(onset, 1.0, 2.5)
        * inv_ramp(flatness, 0.30, 0.50)
        + (0.20 * inv_ramp(vt_pitch, 0.20, 0.60)
           + 0.15 * inv_ramp(onset, 0.5, 2.5)
           + 0.10 * inv_ramp(bass, 0.08, 0.25)
           + 0.15 * inv_ramp(flatness, 0.15, 0.45)
           + 0.10 * ramp(hf_share, 0.0, 0.30))
        * ramp(partial, 0.60, 0.85)) * (
        1.0 - 0.20 * mixture * inv_ramp(env_cv, 0.30, 0.80)) * (
        inv_ramp(active_quiet, 0.65, 0.85)) * (
        // A confident pitched source present through the
        // window is voice texture, not a pad bed, unless the
        // envelope bursts (horn) or treble dominates (chirps).
        1.0 - 0.65 * ramp(pitch_conf, 0.60, 0.85) * presence
        * inv_ramp(treble, 0.10, 0.30)
        * inv_ramp(env_cv, 0.70, 1.10));
    // Bass-heavy: bass share + partial strength + low
    // centroid + steady envelope + sounding continuity.
    // Bass-share term gated by envelope steadiness: bursty
    // bass hits (drum) are percussive texture. Partial term
    // gated by onset rate for the same reason. Whole route
    // gated by flatness: a flat-spectrum fan bed with bass
    // share is noise texture, not bass-heavy tonal material.
    // Pitch factor fades only the pure-tone band 180-500 Hz
    // (a 220 Hz sine sits in the bass band); ceiling-alias
    // pitches (802 Hz) do not fade bass evidence.
    // Pitch factor fades only the narrow pure-tone band
    // around 220 Hz (a sine there sits in the bass band);
    // music pitch at 280-350 Hz over bass material must not
    // fade bass evidence, and ceiling-alias 802 Hz does not.
    let bass_pitch_factor = if pitch != 0.0 {
        1.0 - ramp(pitch, 200.0, 220.0)
            * inv_ramp(pitch, 220.0, 240.0)
    } else { 1.0 };
    // Bass-share anchor is sharp at the layered/bass
    // boundary (bass share ~0.33-0.38) and gated by partial
    // strength: bass share without harmonic body (fan bed,
    // chirp alias) is not bass-heavy tonal material. Main
    // term discounted when envelope varies but onsets are
    // few (solo voice over bass), not for steady hum/rumble.
    let bass_main_factor = bass_pitch_factor
        * inv_ramp(env_cv, 0.65, 0.95) * (
        1.0 - (1.0 - ramp(onset, 0.5, 1.5))
        * ramp(env_cv, 0.25, 0.45)
        * inv_ramp(env_cv, 0.55, 0.85));
    let bass_score = (
        0.35 * ramp(bass, 0.33, 0.38) * ramp(partial, 0.40, 0.65)
        * bass_main_factor
        + (0.15 * ramp(partial, 0.70, 0.92)
           * inv_ramp(onset, 2.0, 5.0)
           + 0.20 * inv_ramp(centroid, 250.0, 700.0)
           + 0.15 * inv_ramp(env_cv, 0.35, 0.70)
           + 0.10 * inv_ramp(active_quiet, 0.05, 0.30)
           + 0.05 * inv_ramp(onset, 2.5, 5.0))
        * ramp(bass, 0.08, 0.25)
        ) * inv_ramp(flatness, 0.30, 0.50) * bass_pitch_factor;
    // Layered: partial strength + bass-and-mid mixture (a
    // single mid tone is not layered) + rhythmic layer +
    // non-flat spectrum + no single-voice evidence. Side
    // terms gated by the mixture itself and by partial
    // strength: alarm beeps and chirps (bass share zero)
    // must not accumulate layered score from side terms.
    // Partial anchor 0.85-0.95: layered music partials sit
    // there, not only near-pure. Rhythmic term gated by
    // envelope: burst-rate onsets with huge envelope swing
    // (snoring) are events, not a rhythmic layer. Whole
    // route fades as bass share passes the layered/bass
    // boundary: bass-dominated material is bass texture.
    let layered = (
        0.35 * ramp(partial, 0.85, 0.95)
        + 0.15 * mixture
        + (0.10 * ramp(onset, 2.0, 4.5)
           * inv_ramp(env_cv, 0.70, 1.10)
           + 0.20 * inv_ramp(flatness, 0.10, 0.35)
           + 0.20 * inv_ramp(vt_formant.max(vt_movement), 0.20, 0.60))
        * mixture * ramp(partial, 0.80, 0.90)) * (
        1.0 - 0.70 * ramp(bass, 0.32, 0.45));
    // FIX3 candidate (stage-1 probe, seed 99): bounded terms,
    // mirrored from naming.py exactly.
    sparse *= 1.0 - 0.05 * ramp(regularity, 0.15, 0.50)
        * ramp(syllabic, 0.20, 0.50) * ramp(onset, 0.8, 1.5);
    percussive -= 0.10 * ramp(presence, 0.70, 0.90)
        * ramp(partial, 0.70, 0.90) * inv_ramp(bass, 0.30, 0.50);
    percussive -= 0.05 * ramp(centroid, 800.0, 1200.0)
        * ramp(presence, 0.50, 0.90) * ramp(partial, 0.70, 0.90);
    pad += 0.10 * ramp(presence, 0.50, 0.90)
        * ramp(partial, 0.70, 0.90) * inv_ramp(bass, 0.10, 0.30);
    let clip = |v: f64| round_dp(v.max(0.0).min(1.0), 6);
    [("sparse", clip(sparse)), ("noise", clip(noise)),
     ("percussive", clip(percussive)), ("voice", clip(voice)),
     ("voice_range", clip(voice_range)), ("pad", clip(pad)),
     ("bass", clip(bass_score)), ("layered", clip(layered))]
}
/// Winner route, runner-up, margin under A5 tie rules
/// (naming.py _compete): score descending, then fixed
/// ROUTE_PRIORITY index.
fn compete(f: &NamingFeatures)
    -> (&'static str, f64, &'static str, f64, f64) {
    let scores = route_scores(f);
    let mut ranked: Vec<(&'static str, f64)> = scores.to_vec();
    ranked.sort_by(|a, b| {
        b.1.partial_cmp(&a.1).unwrap().then_with(|| {
            ROUTE_PRIORITY.iter().position(|r| r == &a.0).unwrap()
                .cmp(&ROUTE_PRIORITY.iter()
                    .position(|r| r == &b.0).unwrap())
        })
    });
    let (win, win_score) = ranked[0];
    let (run, run_score) = ranked[1];
    (win, win_score, run, run_score,
     round_dp(win_score - run_score, 6))
}
pub fn name_from_features(f: &NamingFeatures) -> Json {
    // Transparent rules; name is INFERRED, evidence OBSERVED.
    // Audibility/DC gates run first (B4/B5): silence, DC
    // offset and ultrasonic content are named as what they
    // are, never fall through to noise/layered names.
    let (name, unknown, evidence, route_conf, margin_note):
        (&str, &str, String, Option<f64>, String) =
        if f.peak_db <= -60.0 {
            ("silence / below audibility gate",
             "any content below the -60 dBFS peak gate",
             format!("peak {} dBFS, RMS {} dBFS: nothing sounds above the audibility gate",
                     py_num(f.peak_db), py_num(f.rms_db)),
             None, "hard-gate base confidence".to_string())
        } else if f.duration_sec < 4096.0 / SR44 {
            // B7: no FFT frame exists; do not fall through to noise.
            ("too short to name, content UNKNOWN",
             "what the too-short sound is",
             format!("duration {} s is under one naming frame ({:.3} s); peak {} dBFS, RMS {} dBFS measured, texture not established",
                     py_num(f.duration_sec), 4096.0 / SR44,
                     py_num(f.peak_db), py_num(f.rms_db)),
             None, "hard-gate base confidence".to_string())
        } else if f.rms_db <= -60.0 && f.crest <= 15.0 {
            // G5: quiet sound; core bands read 0.0 at
            // this RMS, so naming must not claim tonal either.
            ("silence / below audibility gate",
             "any content at or below -60 dBFS RMS",
             format!("RMS {} dBFS (peak {} dBFS, crest {}): at/below the -60 dB RMS gate where core band shares read 0.0; not named tonal",
                     py_num(f.rms_db), py_num(f.peak_db), py_num(f.crest)),
             None, "hard-gate base confidence".to_string())
        } else if f.dc_share >= 0.99 && f.dc_offset.abs() >= 1e-3 {
            ("DC offset, no audible oscillation",
             "whether any sound sits under the offset",
             format!("constant offset {} carries {:.1}% of the power; RMS {} dBFS is offset, not sound",
                     py_num(f.dc_offset), f.dc_share * 100.0, py_num(f.rms_db)),
             None, "hard-gate base confidence".to_string())
        } else if f.ultrasonic_share >= 0.9 {
            ("ultrasonic content above audibility gate",
             "any audible content under the ultrasonic energy",
             format!("{:.1}% of power above 16000 Hz, centroid {} Hz: above the audibility gate, not an audible sound",
                     f.ultrasonic_share * 100.0,
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into())),
             None, "hard-gate base confidence".to_string())
        } else if (f.above_core_share >= 0.5
            || f.centroid_hz.map(|c| c >= 8000.0).unwrap_or(false))
            && !(f.quiet_fraction >= 0.9
                 && f.active_quiet_fraction >= 0.9
                 && f.crest > 15.0) {
            // Sparse-duty exception: isolated loud peaks in
            // silence are sparse events however broadband each
            // peak is; the core bound names sounding beds above
            // the bound, not duty-cycle-tiny impulses.
            // G3 centroid/core gate: majority power (or the
            // centroid) above the 8 kHz core Nyquist. The pitch
            // tracker aliases there (12 kHz -> 324 Hz), so no
            // voice-like name; texture above the bound only.
            (if f.partial_frac > 0.88 {
                "high-frequency tonal sound above core bound"
             } else {
                "high-frequency noise-like sound above core bound"
             },
             "source identity; content the 16 kHz mono core cannot hear",
             format!("{:.1}% of power above 8000 Hz, centroid {} Hz, partials {:.2}: naming hears 44.1 kHz, the core hears mono 16 kHz, so core pitch/level there is alias/discarded residue, not voice evidence",
                     f.above_core_share * 100.0,
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into()),
                     f.partial_frac),
             None, "hard-gate base confidence".to_string())
        } else {
            let (win, win_score, run, run_score, margin) = compete(f);
            if win_score < MIXED_FLOOR {
                ("mixed sound, texture only", "source identity",
                 format!("partials {:.2}, flatness {}; best route {} {:.3} below mixed floor {}, runner-up {} {:.3}",
                         f.partial_frac,
                         f.flatness.map(|v| format!("{:.2}", v))
                             .unwrap_or_else(|| "None".into()),
                         win, win_score, py_num(MIXED_FLOOR),
                         run, run_score),
                 Some(0.50),
                 "generic bucket; no route reached the floor".to_string())
            } else {
                let mut evidence = format!(
                    "route {} {:.3} over {} {:.3} (margin {:.3}); partials {:.2}, flatness {}, pitch {} Hz conf {:.2}, presence {:.2}, pitch-bin share {:.2}, onsets {:.2}/s, envelope variation {:.2}, quiet fraction {:.2}, active-span quiet {:.2}, bass share {:.2}, centroid {} Hz",
                    win, win_score, run, run_score, margin,
                    f.partial_frac,
                    f.flatness.map(|v| format!("{:.2}", v))
                        .unwrap_or_else(|| "None".into()),
                    f.pitch_median_hz.map(py_int).unwrap_or_else(|| "None".into()),
                    f.pitch_confidence,
                    f.pitch_presence,
                    f.pitch_bin_share,
                    f.onset_rate, f.env_cv,
                    f.quiet_fraction,
                    f.active_quiet_fraction,
                    f.bass,
                    f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into()));
                // Margin confidence (FIX2): separation ramp
                // saturates at margin 0.20; counter-evidence
                // caps price contradictions margin cannot see.
                let mut route_conf = 0.50
                    + 0.43 * ramp(margin, 0.0, 0.20);
                if margin < CONTESTED_MARGIN {
                    route_conf = route_conf.min(0.60);
                }
                let mut fired_caps: Vec<&str> = Vec::new();
                if win == "percussive" {
                    if f.vt_formant > 0.30
                        && f.syllabic_share > 0.50
                        && f.pitch_presence > 0.40 {
                        route_conf = route_conf.min(0.62);
                        fired_caps.push("formant/syllabic pitched source");
                    }
                    if f.bass > 0.70
                        && f.centroid_hz.filter(|c| *c != 0.0)
                            .unwrap_or(9999.0) < 200.0 {
                        route_conf = route_conf.min(0.60);
                        fired_caps.push("bass-dominated low-centroid hits");
                    }
                    if f.active_quiet_fraction < 0.02
                        && f.env_cv < 0.70
                        && f.quiet_fraction < 0.02 {
                        route_conf = route_conf.min(0.60);
                        fired_caps.push("continuous bed, no quiet between hits");
                    }
                    if f.pitch_presence > 0.70
                        && f.partial_frac > 0.80
                        && f.bass < 0.30 {
                        route_conf = route_conf.min(0.62);
                        fired_caps.push("pitched harmonic body without bass body");
                    }
                }
                if win == "pad" && f.onset_rate > 2.0 {
                    route_conf = route_conf.min(0.60);
                    fired_caps.push("bed with frequent onsets");
                }
                if (win == "voice" || win == "voice_range")
                    && f.onset_rate > 8.0 {
                    route_conf = route_conf.min(0.60);
                    fired_caps.push("burst-rate pitched events");
                }
                if win == "layered" && f.env_cv > 0.75
                    && f.quiet_fraction > 0.10
                    && f.pitch_presence > 0.40 {
                    // L1 (FIX3, replaces C5).
                    route_conf = route_conf.min(0.70);
                    fired_caps.push("bursty pitched-call texture as layered");
                }
                if win == "sparse"
                    && f.onset_regularity > 0.60
                    && f.syllabic_share > 0.40 {
                    route_conf = route_conf.min(0.62);
                    fired_caps.push("regular syllabic hit train");
                }
                if !fired_caps.is_empty() {
                    evidence += &format!(
                        "; counter-evidence cap: {}",
                        fired_caps.join("; "));
                }
                let route_conf = round_dp(
                    route_conf.max(0.60).min(0.95), 2);
                (route_label(win), route_unknown(win), evidence,
                 Some(route_conf),
                 format!("route margin {:.3} over {}, winner score {:.3}",
                         margin, run, win_score))
            }
        };
    // Confidence: hard gates keep their base values; texture
    // routes use competition-margin confidence (above), so a
    // call the runner-up nearly tied cannot report certainty.
    // Calibrated-on-fixtures only; blind test owed.
    let mut conf_value = match name {
        "silence / below audibility gate" => 0.95,
        "too short to name, content UNKNOWN" => 0.95,
        "DC offset, no audible oscillation" => 0.95,
        "ultrasonic content above audibility gate" => 0.90,
        "antiphase stereo, mono content UNKNOWN" => 0.95,
        "sparse events in silence" => 0.90,
        "noise-like sound, no stable pitch" => 0.90,
        "percussive / rhythmic hits" => 0.85,
        "sustained pitched source, voice-like" => 0.95,
        "sustained tonal bed / pad, no single pitch" => 0.85,
        "sustained pitched source, voice-like range" => 0.90,
        "dense bass-heavy sound" => 0.75,
        "tonal layered sound with rhythmic layer" => 0.80,
        "mixed sound, texture only" => 0.50,
        "high-frequency tonal sound above core bound" => 0.85,
        "high-frequency noise-like sound above core bound" => 0.80,
        _ => 0.50,
    };
    // FIX3 hard-gate confidence, mirrored from naming.py.
    let mut margin_note = margin_note;
    if name == "high-frequency tonal sound above core bound"
        || name == "high-frequency noise-like sound above core bound" {
        let gm_share = ramp(f.above_core_share, 0.50, 0.85);
        let gm_cent = ramp(f.centroid_hz.unwrap_or(0.0), 8000.0, 13000.0);
        let gate_margin = gm_share.max(gm_cent);
        let gate_path = if gm_share >= gm_cent {
            "above-core share" } else { "centroid" };
        let mut gc = (0.60 + 0.14 * gate_margin).min(0.74);
        if f.quiet_fraction >= 0.85
            && f.active_quiet_fraction >= 0.85 {
            gc = gc.min(0.65);
        }
        conf_value = round_dp(gc, 2);
        margin_note = format!(
            "hard-gate margin {:.3} via {} path", gate_margin, gate_path);
    } else if name == "ultrasonic content above audibility gate" {
        let gate_margin = ramp(f.ultrasonic_share, 0.90, 1.0);
        conf_value = round_dp(
            (0.60 + 0.14 * gate_margin).min(0.74), 2);
        margin_note = format!(
            "hard-gate margin {:.3} via ultrasonic share path",
            gate_margin);
    }
    if let Some(rc) = route_conf {
        conf_value = rc;
    }
    let basis = format!("route-competition margin + counter-evidence cap strength ({}); calibrated-on-fixtures 2026-12-14, blind test owed", margin_note);
    let mut result = match obj(vec![
        ("confidence", obj(vec![
            ("confidence", num(conf_value)),
            ("level", s(if conf_value >= 0.75 { "high" } else if conf_value >= 0.4 { "medium" } else { "low" })),
            ("basis", s(&basis)),
            ("proof_state", s("calibrated-on-fixtures")),
        ])),
        ("name", s(name)), ("name_label", s("INFERRED")),
        ("evidence", s(&evidence)), ("evidence_label", s("OBSERVED")),
        ("unknown", s(unknown)), ("unknown_label", s("UNKNOWN")),
        ("proof_state", s("tuned-on-known")),
        ("proof_detail", s("texture-only names; rules tuned on known kinds/songs; blind naming test owed (docs/blind-naming-protocol.md); identity/words UNKNOWN")),
        ("features", features_json(f)),
    ]) {
        Json::Obj(m) => m,
        _ => unreachable!(),
    };
    if name.ends_with("above core bound") {
        result.push(("core_bound".into(), s(
            "majority/centroid power above 8000 Hz: the 16 kHz mono core cannot measure it; any core pitch or level there is alias/discarded residue")));
    }
    Json::Obj(result)
}
pub fn naming_json(samples: &[f64]) -> Json {
    naming_json_cached(samples, &mut NamingCache::default())
}

pub fn naming_json_cached(samples: &[f64], cache: &mut NamingCache) -> Json {
    let mut result = match name_from_features(&naming_features_cached(samples, 0, cache)) {
        Json::Obj(m) => m,
        _ => unreachable!(),
    };
    // timeline 5 s windows, merged segments
    let width = (5.0 * SR44) as usize;
    let mut windows: Vec<Json> = Vec::new();
    let mut start = 0usize;
    while start < samples.len() {
        let seg = &samples[start..(start + width).min(samples.len())];
        if seg.len() < SR44 as usize { break; }
        let named = name_from_features(&naming_features_cached(seg, start, cache));
        let mut win = match obj(vec![
            ("start_sec", num(round_dp(start as f64 / SR44, 3))),
            ("end_sec", num(round_dp((start + seg.len()) as f64 / SR44, 3))),
            ("name", named.get("name").cloned().unwrap()),
            ("name_label", s("INFERRED")),
            ("evidence", named.get("evidence").cloned().unwrap()),
            ("evidence_label", s("OBSERVED")),
            ("unknown", named.get("unknown").cloned().unwrap()),
            ("unknown_label", s("UNKNOWN")),
            ("proof_state", s("tuned-on-known")),
            ("confidence", named.get("confidence").cloned().unwrap()),
        ]) {
            Json::Obj(m) => m,
            _ => unreachable!(),
        };
        if let Some(cb) = named.get("core_bound") {
            win.push(("core_bound".into(), cb.clone()));
        }
        windows.push(Json::Obj(win));
        start += width;
    }
    let mut segments: Vec<Json> = Vec::new();
    for win in &windows {
        let name = win.get("name").unwrap().clone();
        if let Some(last) = segments.last_mut() {
            if last.get("name") == Some(&name) {
                if let Json::Obj(m) = last {
                    for (k, v) in m.iter_mut() {
                        if k == "end_sec" { *v = win.get("end_sec").unwrap().clone(); }
                        if k == "windows" {
                            if let Json::Num(n) = v { *n += 1.0; }
                        }
                    }
                }
                continue;
            }
        }
        segments.push(obj(vec![
            ("start_sec", win.get("start_sec").unwrap().clone()),
            ("end_sec", win.get("end_sec").unwrap().clone()),
            ("name", name), ("name_label", s("INFERRED")),
            ("windows", num(1.0)),
        ]));
    }
    let timeline_too_short = windows.is_empty();
    result.push(("timeline".into(), obj(vec![
        ("window_sec", num(5.0)),
        ("windows", Json::Arr(windows)),
        ("segments", Json::Arr(segments)),
        ("min_segment_sec", num(1.0)),
        ("too_short", Json::Bool(timeline_too_short)),
        ("duration_sec", num(round_dp(samples.len() as f64 / SR44, 3))),
    ])));
    result.push(("method".into(), s(
        "naming ministry: hard gates then scored route competition on shared measurement (docs/naming-routing.md); texture names only, identity UNKNOWN where evidence does not separate it; pure Python (B12 bound: ~0.35 s per second of audio for whole-file features plus the same again for the 5 s timeline windows, measured 2026-12-14; the Rust naming path is the fast path)")));
    result.push(("duration_sec".into(), num(round_dp(samples.len() as f64 / SR44, 3))));
    Json::Obj(result)
}

// ---------------- stereo ----------------
pub fn stereo_json(left: &[f64], right: &[f64]) -> Json {
    let frame = 4096usize;
    let window = hann(frame);
    let bins = frame / 2 + 1;
    let width = (5.0 * SR44) as usize;
    let mut rows: Vec<Json> = Vec::new();
    let mut start = 0usize;
    while start < left.len() {
        let n = (start + width).min(left.len()) - start;
        if n < SR44 as usize { break; }
        let seg_l = &left[start..start + n];
        let seg_r = &right[start..start + n];
        let rms = |x: &[f64]| (x.iter().map(|v| v * v).sum::<f64>() / n as f64).sqrt();
        let (rms_l, rms_r) = (rms(seg_l), rms(seg_r));
        let corr = seg_l.iter().zip(seg_r).map(|(a, b)| a * b).sum::<f64>() / n as f64
            / (rms_l * rms_r + 1e-18);
        let balance = (rms_r - rms_l) / (rms_r + rms_l + 1e-18);
        let mid_p = seg_l.iter().zip(seg_r).map(|(a, b)| ((a + b) / 2.0).powi(2)).sum::<f64>() / n as f64;
        let side_p = seg_l.iter().zip(seg_r).map(|(a, b)| ((a - b) / 2.0).powi(2)).sum::<f64>() / n as f64;
        let width_share = side_p / (mid_p + side_p + 1e-18);
        let mono: Vec<f64> = seg_l.iter().zip(seg_r).map(|(a, b)| (a + b) / 2.0).collect();
        let mut power = vec![0.0; bins];
        let mut st = 0usize;
        while st + frame <= n {
            let mag = mag_spectrum(&mono, st, frame, window);
            for b in 0..bins { power[b] += mag[b] * mag[b]; }
            st += frame;
        }
        let total: f64 = power.iter().sum::<f64>() + 1e-18;
        let share = |lo: f64, hi: f64| -> f64 {
            (0..bins).filter(|&b| {
                let f = b as f64 * SR44 / frame as f64;
                lo <= f && f < hi
            }).map(|b| power[b]).sum::<f64>() / total
        };
        let centroid = (0..bins).map(|b| power[b] * b as f64 * SR44 / frame as f64).sum::<f64>() / total;
        rows.push(obj(vec![
            ("start_sec", num(round_dp(start as f64 / SR44, 3))),
            ("end_sec", num(round_dp((start + n) as f64 / SR44, 3))),
            ("balance", num(round_dp(balance, 3))),
            ("correlation", num(round_dp(corr, 3))),
            ("width_side_share", num(round_dp(width_share, 3))),
            ("treble_4_8k_share", num(round_dp(share(4000.0, 8000.0), 4))),
            ("above_8k_share", num(round_dp(share(8000.0, SR44 / 2.0), 4))),
            ("above_12k_share", num(round_dp(share(12000.0, SR44 / 2.0), 4))),
            ("centroid_full_hz", num(centroid.round_ties_even())),
        ]));
        start += width;
    }
    let mut summary: Vec<(String, Json)> = Vec::new();
    if !rows.is_empty() {
        for key in ["balance", "correlation", "width_side_share",
                    "above_8k_share", "above_12k_share", "centroid_full_hz"] {
            let vals: Vec<f64> = rows.iter().filter_map(|r| r.get(key).and_then(|v| v.as_f64())).collect();
            summary.push((format!("median_{}", key), num(round_dp(median(&vals), 4))));
        }
    }
    obj(vec![
        ("window_sec", num(5.0)),
        ("windows", Json::Arr(rows)),
        ("summary", Json::Obj(summary)),
        ("method", s("stereo ministry: balance/correlation/width and full-band treble shares per 5 s window, 44.1 kHz stereo, pure Python")),
        ("duration_sec", num(round_dp(left.len() as f64 / SR44, 3))),
    ])
}

// ---------------- fingerprint ----------------
pub fn fingerprint_json(samples: &[f64]) -> Json {
    let (pitches, _, _) = pitch_track(samples, 0.5, 16384, 1e-4);
    if pitches.is_empty() {
        return obj(vec![
            ("pitch_hz", Json::Null),
            ("unknown", s("no stable pitch; fingerprint not applicable")),
            ("unknown_label", s("UNKNOWN")),
            ("method", s("fingerprint ministry: harmonic profile of the pitched source, evidence for naming, pure Python")),
            ("duration_sec", num(round_dp(samples.len() as f64 / SR44, 3))),
        ]);
    }
    let f0 = median(&pitches);
    let movement = if pitches.len() > 1 {
        pstdev(&pitches.iter().map(|p| 1200.0 * (p / f0).log2()).collect::<Vec<_>>())
    } else { 0.0 };
    let frame = 8192usize;
    let window = hann(frame);
    let bins = frame / 2 + 1;
    let mut power = vec![0.0; bins];
    let mut st = 0usize;
    while st + frame <= samples.len() {
        let mag = mag_spectrum(samples, st, frame, window);
        for b in 0..bins { power[b] += mag[b] * mag[b]; }
        st += 4096;
    }
    let mut harmonics: Vec<f64> = Vec::new();
    for k in 1..=10 {
        let target = k as f64 * f0;
        if target > 16000.0 { harmonics.push(0.0); continue; }
        let band_max = (0..bins)
            .filter(|&b| {
                let f = b as f64 * SR44 / frame as f64;
                target * 0.94 < f && f < target * 1.06
            })
            .map(|b| power[b])
            .fold(None::<f64>, |a, v| Some(a.map(|x: f64| x.max(v)).unwrap_or(v)));
        harmonics.push(band_max.map(|v| v.sqrt()).unwrap_or(0.0));
    }
    let base = harmonics[0] + 1e-18;
    let harmonics: Vec<f64> = harmonics.iter().map(|h| h / base).collect();
    let odd: f64 = harmonics.iter().step_by(2).map(|h| h * h).sum();
    let even: f64 = harmonics.iter().skip(1).step_by(2).map(|h| h * h).sum();
    let formant_bin = (0..bins)
        .filter(|&b| {
            let f = b as f64 * SR44 / frame as f64;
            300.0 < f && f < 3500.0
        })
        .max_by(|&a, &b| power[a].partial_cmp(&power[b]).unwrap())
        .unwrap_or(0);
    let formant = formant_bin as f64 * SR44 / frame as f64;
    obj(vec![
        ("pitch_hz", num(f0.round_ties_even())),
        ("pitch_frames", num(pitches.len() as f64)),
        ("pitch_movement_cents_std", num(round_dp(movement, 1))),
        ("harmonics_rel", Json::Arr(harmonics.iter().map(|h| num(round_dp(*h, 3))).collect())),
        ("h2_h1", num(round_dp(harmonics[1], 3))),
        ("odd_even_power_ratio", num(round_dp(odd / (even + 1e-18), 2))),
        ("brightness_h5plus", num(round_dp(harmonics[4..].iter().map(|h| h * h).sum::<f64>(), 3))),
        ("formant_peak_hz", num(formant.round_ties_even())),
        ("evidence_label", s("OBSERVED")),
        ("unknown", s("exact instrument/voice identity; mixture fingerprint is a blend")),
        ("unknown_label", s("UNKNOWN")),
        ("method", s("fingerprint ministry: harmonic profile of the pitched source, evidence for naming, pure Python")),
        ("duration_sec", num(round_dp(samples.len() as f64 / SR44, 3))),
    ])
}

// ---------------- discards bounds + confidence ----------------
pub struct Bounds {
    pub decoder: Option<String>, pub lossless: bool,
    pub unknown_discards: bool, pub fallback_reason: Option<String>,
    pub channels: Option<f64>, pub bandwidth_p95: Option<f64>,
    pub bitrate_max: Option<f64>, pub bitrate_detail: Option<String>,
    pub joint_share: Option<f64>, pub ms_share: Option<f64>,
    pub intensity_share: Option<f64>,
}
pub fn discard_bounds(source: &Json) -> Bounds {
    let report = source.get("decoder_report").filter(|v| !v.is_null()).unwrap_or(source);
    let decoder = source.get("decoder").and_then(|v| v.as_str())
        .or_else(|| report.get("decoder").and_then(|v| v.as_str()))
        .map(|v| v.to_string());
    let discards = source.get("discards").or_else(|| report.get("discards"));
    let mut b = Bounds {
        lossless: matches!(decoder.as_deref(), Some("tinytunes-wav") | Some("tinytunes-flac")),
        unknown_discards: discards.map(|d| d.is_null()).unwrap_or(true),
        fallback_reason: report.get("fallback_reason").and_then(|v| v.as_str()).map(|v| v.to_string()),
        channels: report.get("channels").and_then(|v| v.as_f64()),
        bandwidth_p95: None, bitrate_max: None, bitrate_detail: None,
        joint_share: None, ms_share: None, intensity_share: None,
        decoder,
    };
    if let Some(entries) = discards.and_then(|d| d.as_arr()) {
        for e in entries {
            match e.get("kind").and_then(|v| v.as_str()) {
                Some("encoder-bandwidth") => {
                    b.bandwidth_p95 = e.get("bandwidth_p95_hz").and_then(|v| v.as_f64());
                }
                Some("bitrate") => {
                    if let Some(Json::Obj(hist)) = e.get("histogram_kbps") {
                        let rates: Vec<f64> = hist.iter()
                            .filter_map(|(k, _)| k.parse::<f64>().ok()).collect();
                        if !rates.is_empty() {
                            b.bitrate_max = Some(rates.iter().cloned().fold(f64::MIN, f64::max));
                        }
                    }
                    b.bitrate_detail = e.get("detail").and_then(|v| v.as_str()).map(|v| v.to_string());
                }
                Some("joint-stereo") => {
                    b.joint_share = e.get("joint_frame_share").and_then(|v| v.as_f64());
                    b.ms_share = e.get("ms_frame_share").and_then(|v| v.as_f64());
                    b.intensity_share = e.get("intensity_frame_share").and_then(|v| v.as_f64());
                }
                Some("owned-decoder-fallback") => b.unknown_discards = true,
                _ => {}
            }
        }
    }
    b
}
pub fn discards_summary_line(source: &Json) -> String {
    let b = discard_bounds(source);
    if b.lossless {
        return format!("Decoder {}: lossless, nothing discarded by the format.",
                       b.decoder.as_deref().unwrap_or("None"));
    }
    if b.unknown_discards {
        let reason = b.fallback_reason.map(|r| format!(" ({})", r)).unwrap_or_default();
        return format!("Decoder FFmpeg fallback{}: discards unknown \u{2014} FFmpeg does not report them.", reason);
    }
    let mut parts = vec![format!("Decoder {}", b.decoder.as_deref().unwrap_or("None"))];
    if let Some(d) = &b.bitrate_detail { parts.push(d.clone()); }
    if let Some(bw) = b.bandwidth_p95 {
        parts.push(format!("encoder bandwidth p95 {} Hz", py_int(bw)));
    }
    if let Some(j) = b.joint_share {
        if j != 0.0 { parts.push(format!("{:.0}% joint-stereo frames", j * 100.0)); }
    }
    parts.join("; ") + "."
}
fn level(v: f64) -> &'static str {
    if v >= 0.75 { "high" } else if v >= 0.4 { "medium" } else { "low" }
}
pub fn confidence_json(result: &Json) -> Result<Json, String> {
    let source = result.get("source").cloned().unwrap_or(Json::Obj(vec![]));
    let duration = source.get("duration_sec").and_then(|v| v.as_f64())
        .filter(|d| *d != 0.0).unwrap_or(1.0);
    let summary = result.get("summary").ok_or("result.summary missing")?;
    let melody = result.get("melody").ok_or("result.melody missing")?;
    let tempo_window = summary.get("tempo_window_sec").and_then(|v| v.as_arr());
    let tempo_bpm = summary.get("estimated_tempo_bpm").and_then(|v| v.as_f64());
    let (tempo_coverage, tempo_basis) = match (tempo_window, tempo_bpm) {
        (Some(w), Some(bpm)) if w.len() >= 2 && bpm != 0.0 => {
            let cov = (w[1].as_f64().unwrap_or(0.0) - w[0].as_f64().unwrap_or(0.0)) / duration;
            (cov, format!("supporting window covers {:.0}% of file", cov * 100.0))
        }
        _ => (0.0, "no supporting tempo window; tempo unknown".to_string()),
    };
    let getn = |o: &Json, k: &str| o.get(k).and_then(|v| v.as_f64()).unwrap_or(0.0);
    let total_frames = getn(melody, "yin_frames") + getn(melody, "ac_only_frames")
        + getn(melody, "interp_frames");
    let yin_share = if total_frames > 0.0 { getn(melody, "yin_frames") / total_frames } else { 0.0 };
    let timeline = result.get("timeline").and_then(|v| v.as_arr()).unwrap_or(&[]);
    let sections = result.get("sections").and_then(|v| v.as_arr()).unwrap_or(&[]);
    let mut jumps = Vec::new();
    for section in sections.iter().skip(1) {
        let start = getn(section, "start_sec");
        if timeline.is_empty() { break; }
        let index = (0..timeline.len())
            .min_by(|&a, &b| {
                (timeline[a].get("start_sec").and_then(|v| v.as_f64()).unwrap_or(getn(&timeline[a], "end_sec") - 0.25) - start).abs()
                    .partial_cmp(&(timeline[b].get("start_sec").and_then(|v| v.as_f64()).unwrap_or(getn(&timeline[b], "end_sec") - 0.25) - start).abs()).unwrap()
            }).unwrap();
        if index > 0 && index < timeline.len() {
            jumps.push((getn(&timeline[index], "rms_db")
                - getn(&timeline[index - 1], "rms_db")).abs());
        }
    }
    let (sharpness, sections_basis) = if !jumps.is_empty() {
        let avg = mean(&jumps);
        ((avg / 6.0).min(1.0),
         format!("loudness-only labels, boundary jump avg {:.1} dB", avg))
    } else {
        (0.0, "single section, no boundaries".to_string())
    };
    let checks = result.get("self_check").and_then(|v| v.get("checks"))
        .and_then(|v| v.as_arr()).unwrap_or(&[]);
    let passed = if checks.is_empty() { 0.0 } else {
        checks.iter().filter(|c| matches!(c.get("passed"), Some(Json::Bool(true)))).count() as f64
            / checks.len() as f64
    };
    // discard adjustments
    let b = discard_bounds(&source);
    let mut factor = 1.0;
    let mut notes: Vec<String> = Vec::new();
    if let Some(bw) = b.bandwidth_p95 {
        if bw < 8000.0 {
            let bw_factor = 0.55 + 0.45 * (bw / 8000.0);
            factor *= bw_factor;
            notes.push(format!(
                "encoder bandwidth p95 {} Hz cuts into measured 50-8000 Hz range (x{:.2})",
                py_int(bw), bw_factor));
        }
    }
    if let Some(rate) = b.bitrate_max {
        if rate <= 96.0 {
            let rate_factor = if rate <= 64.0 { 0.85 } else { 0.92 };
            factor *= rate_factor;
            notes.push(format!("low bitrate {} (x{:.2})",
                               b.bitrate_detail.as_deref().unwrap_or("None"), rate_factor));
        }
    }
    if b.unknown_discards {
        notes.push("discards unknown (FFmpeg fallback): no discard reduction can be computed".into());
    }
    let stereo: (f64, String) = if b.channels.map(|c| c < 2.0).unwrap_or(false) {
        (0.0, "source is mono; no stereo placement exists to measure".into())
    } else if b.unknown_discards {
        (0.4, "stereo sharing unknown (FFmpeg fallback reports no discards)".into())
    } else {
        let ms = b.ms_share.unwrap_or(0.0);
        let inten = b.intensity_share.unwrap_or(0.0);
        let value = 0.65 * (1.0 - 0.5 * ms - 0.5 * inten);
        let basis = if ms != 0.0 || inten != 0.0 {
            format!("encoder shared stereo: {:.0}% mid/side, {:.0}% intensity frames",
                    ms * 100.0, inten * 100.0)
        } else if b.lossless {
            "lossless stereo, no encoder sharing".into()
        } else {
            "no joint-stereo sharing reported".into()
        };
        (value, basis)
    };
    let discard_note = if notes.is_empty() { String::new() }
        else { format!("; {}", notes.join("; ")) };
    let fields: Vec<(&str, f64, String)> = vec![
        ("loudness_bands", passed * factor,
         format!("direct measurement, self-check{}", discard_note)),
        ("tempo", tempo_coverage, tempo_basis),
        ("melody_pitch", 0.3 + 0.7 * yin_share,
         format!("YIN anchors {:.0}% of frames, rest autocorrelation", yin_share * 100.0)),
        ("sections", 0.7 + 0.3 * sharpness, sections_basis),
        ("separation_timbre_peakiness", 0.86,
         "measured on 64-bin picture 50-8000 Hz, mono; calibrated-on-fixtures".into()),
        ("picture", 0.86 * factor,
         format!("64 bins, mono 16 kHz, no phase/stereo/above-8k{}", discard_note)),
        ("stereo_space", stereo.0, stereo.1),
    ];
    Ok(Json::Obj(fields.into_iter().map(|(name, value, basis)| {
        (name.to_string(), obj(vec![
            ("confidence", num(format!("{:.2}", value).parse::<f64>().unwrap())),
            ("level", s(level(value))),
            ("basis", s(&basis)),
            ("proof_state", s("calibrated-on-fixtures")),
        ]))
    }).collect()))
}

// ---------------- eye ----------------
const EYE_TEMPLATE: &str = include_str!("eye_template.html");
fn html_escape(t: &str) -> String {
    t.replace('&', "&amp;").replace('<', "&lt;").replace('>', "&gt;")
        .replace('"', "&quot;").replace('\'', "&#x27;")
}
pub fn render_eye_html(result: &Json) -> Result<String, String> {
    let source = result.get("source").ok_or("result.source missing")?;
    let segments = result.get("naming")
        .and_then(|n| n.get("timeline"))
        .and_then(|t| t.get("segments"))
        .cloned().unwrap_or(Json::Arr(vec![]));
    let picture_rows = result.get("picture")
        .and_then(|p| p.get("windows_db"))
        .and_then(|v| v.as_arr()).ok_or("result.picture.windows_db missing")?;
    let picture: Vec<Json> = picture_rows.iter().step_by(2).cloned().collect();
    let timeline = result.get("timeline").and_then(|v| v.as_arr()).unwrap_or(&[]);
    let tl: Vec<Json> = timeline.iter().step_by(2).map(|f| obj(vec![
        ("t", f.get("end_sec").cloned().unwrap_or(Json::Null)),
        ("rms", f.get("rms_db").cloned().unwrap_or(Json::Null)),
    ])).collect();
    let data = obj(vec![
        ("duration", source.get("duration_sec").cloned().unwrap_or(Json::Null)),
        ("summary", result.get("summary").cloned().unwrap_or(Json::Null)),
        ("confidence", result.get("confidence").cloned().unwrap_or(Json::Obj(vec![]))),
        ("segments", segments),
        ("picture", Json::Arr(picture)),
        ("timeline", Json::Arr(tl)),
    ]);
    let title = source.get("file_name").and_then(|v| v.as_str()).unwrap_or("audio");
    Ok(EYE_TEMPLATE
        .replace("__TITLE__", title)
        .replace("__DISCARDS__", &html_escape(&discards_summary_line(source)))
        .replace("__DATA__", &data.to_string_compact()))
}

// ---------------- NPC ----------------
pub const AUDIO_EXTENSIONS: [&str; 12] = [
    ".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".opus",
    ".mp4", ".mkv", ".webm", ".aiff", ".wma",
];
pub fn npc_refuse_audio(path: &str) -> Result<(), String> {
    let lower = path.to_lowercase();
    if AUDIO_EXTENSIONS.iter().any(|e| lower.ends_with(e)) {
        return Err("NPC refuses original audio by design: give me only \
                    TinyTunes information (.ttp or analysis JSON). \
                    That refusal is the proof boundary.".into());
    }
    Ok(())
}
pub fn npc_rebuild_json(text: &str, out_wav: &str) -> Result<Json, String> {
    let data = parse_json(text)?;
    let picture = data.get("picture").cloned().unwrap_or(Json::Obj(vec![]));
    let rows = picture.get("rows").and_then(|v| v.as_arr())
        .or_else(|| picture.get("windows_db").and_then(|v| v.as_arr()))
        .or_else(|| data.get("picture_rows").and_then(|v| v.as_arr()))
        .unwrap_or(&[]);
    let freqs = picture.get("frequencies_hz").and_then(|v| v.as_arr())
        .or_else(|| picture.get("freqs").and_then(|v| v.as_arr()))
        .unwrap_or(&[]);
    if rows.is_empty() || freqs.is_empty() {
        return Err("JSON has no picture rows/frequencies: NPC cannot \
                    rebuild from summary alone, and will not invent it.".into());
    }
    let window_sec = picture.get("window_sec").and_then(|v| v.as_f64()).unwrap_or(0.25);
    let sr = 16000.0f64;
    let mut samples: Vec<f64> = Vec::new();
    let mut phases = vec![0.0; freqs.len()];
    for row in rows {
        let n = (window_sec * sr) as usize;
        let mut seg = vec![0.0; n];
        if let Some(cells) = row.as_arr() {
            for (j, cell) in cells.iter().take(freqs.len()).enumerate() {
                let db = match cell.as_f64() { Some(d) => d, None => continue };
                if db <= -100.0 { continue; }
                let amp = 10f64.powf(db / 20.0) * 0.5;
                let freq = freqs[j].as_f64().unwrap_or(0.0);
                for i in 0..n {
                    seg[i] += amp * (2.0 * std::f64::consts::PI * freq * i as f64 / sr
                        + phases[j]).sin();
                }
                phases[j] += 2.0 * std::f64::consts::PI * freq * n as f64 / sr;
            }
        }
        samples.extend(seg);
    }
    let peak = samples.iter().map(|v| v.abs()).fold(0.0, f64::max);
    if peak > 0.95 {
        for v in samples.iter_mut() { *v *= 0.95 / peak; }
    }
    write_float_wav(out_wav, &samples, 16000, 1);
    Ok(obj(vec![
        ("information_used", Json::Arr(vec![s(&format!(
            "picture rows ({} windows x {} bins)", rows.len(), freqs.len()))])),
        ("information_missing", Json::Arr(vec![
            s("phase (invented continuous, not measured)"),
            s("partials/residual detail (use .ttp for fuller rebuild)"),
            s("exact instruments and words (UNKNOWN in TinyTunes)"),
        ])),
        ("decoder", s("NPC picture reconstruction from JSON only")),
    ]))
}
pub fn npc_proof_report(info_path: &str, out_prefix: &str, detail: Json) -> Json {
    let mut pairs: Vec<(String, Json)> = vec![
        ("npc".into(), s("tinytunes-npc verifier bot")),
        ("proof_boundary".into(), s(
            "original audio refused; rebuilt from TinyTunes information alone")),
        ("input_information".into(), s(info_path)),
        ("rebuilt_wav".into(), s(&format!("{}-npc-rebuilt.wav", out_prefix))),
    ];
    if let Json::Obj(m) = detail { pairs.extend(m); }
    pairs.push(("judgement".into(), s(
        "owner ear is the final bar; this report does not claim the ear is complete")));
    Json::Obj(pairs)
}
pub fn npc_proof_markdown(info_name: &str, out_wav_name: &str, report: &Json) -> String {
    let list = |k: &str| -> Vec<String> {
        report.get(k).and_then(|v| v.as_arr()).unwrap_or(&[])
            .iter().filter_map(|v| v.as_str().map(|t| format!("- {}", t))).collect()
    };
    let mut lines = vec![
        "# NPC proof report".to_string(), String::new(),
        format!("- Input information: `{}`", info_name),
        format!("- Rebuilt audio: `{}`", out_wav_name),
        format!("- Proof boundary: {}",
                report.get("proof_boundary").and_then(|v| v.as_str()).unwrap_or("")),
        String::new(), "## Information used".to_string(),
    ];
    lines.extend(list("information_used"));
    lines.push(String::new());
    lines.push("## Information missing".to_string());
    lines.extend(list("information_missing"));
    lines.push(String::new());
    lines.push(format!("Judgement: {}.",
        report.get("judgement").and_then(|v| v.as_str()).unwrap_or("")));
    lines.push(String::new());
    lines.join("\n")
}

// ---------------- listening limiter ----------------
pub const VOLUME_DEFAULT: f64 = 1.01;
pub fn listening_filters(volume: f64) -> Vec<String> {
    vec!["aresample=44100".into(), format!("volume={}", py_num(volume)),
         "alimiter=limit=0.95".into()]
}
/// decoder.py render_listening_wav limiter: volume, 5 ms
/// lookahead, gain smoothed +0.01/frame release.
pub fn apply_listening_limiter(chan: &[Vec<f64>], volume: f64) -> Vec<Vec<f64>> {
    let limit = 0.95;
    let look = (0.005f64 * 44100.0) as usize;
    let look = look.max(1);
    chan.iter().map(|c| {
        let scaled: Vec<f64> = c.iter().map(|v| v * volume).collect();
        let mut out = vec![0.0; scaled.len()];
        let mut gain = 1.0f64;
        let mut dq: std::collections::VecDeque<usize> = std::collections::VecDeque::new();
        let push = |dq: &mut std::collections::VecDeque<usize>, scaled: &[f64], j: usize| {
            while let Some(&back) = dq.back() {
                if scaled[back].abs() <= scaled[j].abs() { dq.pop_back(); } else { break; }
            }
            dq.push_back(j);
        };
        for j in 0..look.min(scaled.len()) { push(&mut dq, &scaled, j); }
        for i in 0..scaled.len() {
            while dq.front().map(|&f| f < i).unwrap_or(false) { dq.pop_front(); }
            let window_peak = dq.front().map(|&f| scaled[f].abs())
                .unwrap_or_else(|| scaled[i].abs());
            let target = if window_peak <= limit { 1.0 } else { limit / window_peak };
            gain = if target > gain { (gain + 0.01).min(target) } else { target };
            out[i] = scaled[i] * gain;
            let j = i + look;
            if j < scaled.len() { push(&mut dq, &scaled, j); }
        }
        out
    }).collect()
}

// ---------------- evidence channels (job 4) ----------------
// Port of ministries/evidence.py templates (no melody input
// in this binary contract; CLI/API pass melody, bound named
// in docs/evidence-channels.md). Scores are evidence
// strengths, proof_state tuned-on-known, identity UNKNOWN.
fn clamp01(x: f64) -> f64 { x.max(0.0).min(1.0) }
struct EvMeasure {
    fp: Json, nf: NamingFeatures, duration: f64,
    harmonics: Vec<f64>, harmonics10: Vec<f64>, blend: bool,
    pitch: Option<f64>, centroid: Option<f64>, pitch_suspect: bool,
    silent: bool, dc: bool, ultrasonic: bool, above_core: bool,
    too_short: bool, audible: f64, texture_audible: f64,
    pitched_gate: f64, harm_energy: f64, odd_share: f64,
    brightness: f64, saw_fit: f64, mono: f64,
}
fn ev_measure(samples: &[f64]) -> EvMeasure {
    let fp = fingerprint_json(samples);
    let nf = naming_features(samples);
    let duration = samples.len() as f64 / SR44;
    let raw_h: Vec<f64> = fp.get("harmonics_rel")
        .and_then(|v| v.as_arr()).map(|a| a.iter()
            .filter_map(|v| v.as_f64()).collect()).unwrap_or_default();
    let mut capped: Vec<f64> = raw_h.iter().map(|h| h.min(2.0)).collect();
    let mut capped10: Vec<f64> = raw_h.iter().map(|h| h.min(10.0)).collect();
    while capped.len() < 10 { capped.push(0.0); }
    while capped10.len() < 10 { capped10.push(0.0); }
    let blend = !raw_h.is_empty()
        && raw_h[1..].iter().cloned().fold(0.0, f64::max) > 10.0;
    let pitch = fp.get("pitch_hz").and_then(|v| v.as_f64());
    let centroid = nf.centroid_hz;
    let pitch_suspect = pitch.map(|p| centroid.map(|c| c < 0.5 * p)
        .unwrap_or(false)).unwrap_or(false);
    let silent = nf.peak_db <= -60.0
        || (nf.rms_db <= -60.0 && nf.crest <= 15.0);
    let dc = nf.dc_share >= 0.99 && nf.dc_offset.abs() >= 1e-3;
    let ultrasonic = nf.ultrasonic_share >= 0.9;
    let above_core = nf.above_core_share >= 0.5
        || centroid.map(|c| c >= 8000.0).unwrap_or(false);
    let too_short = duration < 4096.0 / SR44;
    let audible = if silent || dc || ultrasonic || too_short { 0.0 }
        else if above_core { 0.3 } else { 1.0 };
    let texture_audible = if silent || dc || too_short { 0.0 } else { 1.0 };
    let mut pitched_gate = 0.0;
    if pitch.is_some() && !pitch_suspect {
        pitched_gate = clamp01((nf.pitch_confidence - 0.3) / 0.5)
            * clamp01((nf.partial_frac - 0.7) / 0.25);
        if blend { pitched_gate *= 0.25; }
    } else if pitch.is_some() && pitch_suspect {
        pitched_gate = 0.4 * clamp01((nf.pitch_confidence - 0.3) / 0.5);
    }
    let harm_energy: f64 = capped[1..].iter().map(|h| h * h).sum();
    let odd_ex: f64 = [2usize, 4, 6, 8].iter().map(|&i| capped[i] * capped[i]).sum();
    let even_ex: f64 = [1usize, 3, 5, 7, 9].iter().map(|&i| capped[i] * capped[i]).sum();
    let odd_share = if odd_ex + even_ex > 1e-9 {
        odd_ex / (odd_ex + even_ex) } else { 0.0 };
    let brightness = fp.get("brightness_h5plus")
        .and_then(|v| v.as_f64()).unwrap_or(0.0).min(4.0);
    let saw_err = (2..=10usize)
        .map(|k| (capped[k - 1] - 1.0 / k as f64).abs()).sum::<f64>()
        / (2..=10usize).map(|k| 1.0 / k as f64).sum::<f64>();
    let saw_fit = clamp01(1.0 - saw_err);
    let mono = (0..7).filter(|&i| capped[i + 1] <= capped[i] + 0.02)
        .count() as f64 / 7.0;
    EvMeasure { fp, nf, duration, harmonics: capped,
        harmonics10: capped10, blend, pitch, centroid,
        pitch_suspect, silent, dc, ultrasonic, above_core,
        too_short, audible, texture_audible, pitched_gate,
        harm_energy, odd_share, brightness, saw_fit, mono }
}
fn ev_gate_note(m: &EvMeasure) -> Option<String> {
    if m.silent {
        Some(format!("silence / below the -60 dBFS audibility gate (peak {} dBFS, RMS {} dBFS): no family or voice evidence can sound",
            py_num(m.nf.peak_db), py_num(m.nf.rms_db)))
    } else if m.dc {
        Some(format!("DC offset carries {:.1}% of the power: offset, not sound",
            m.nf.dc_share * 100.0))
    } else if m.too_short {
        Some(format!("duration {:.3} s is under one naming frame: texture not established",
            m.duration))
    } else if m.ultrasonic {
        Some(format!("{:.1}% of power above 16 kHz: ultrasonic content, pitch there is alias evidence, not a family or a voice",
            m.nf.ultrasonic_share * 100.0))
    } else if m.above_core {
        Some(format!("{:.1}% of power above the 8 kHz core Nyquist: scores scaled down, pitch evidence there is alias-prone",
            m.nf.above_core_share * 100.0))
    } else { None }
}
fn ev_mixture(m: &EvMeasure, margin: Option<f64>) -> (bool, String) {
    let mut reasons: Vec<String> = Vec::new();
    if m.blend {
        reasons.push("a harmonic exceeds 10x the tracked fundamental, so the tracked pitch is not one true fundamental (chord/mixture blend fingerprint)".into());
    }
    if let Some(mg) = margin {
        if mg < 0.12 {
            reasons.push(format!("top two family scores are within {:.2}: the evidence does not separate one family", mg));
        }
    }
    if m.nf.partial_frac > 0.9 && m.nf.pitch_confidence < 0.5 && !m.silent {
        reasons.push(format!("tonal partials carry {:.0}% of power but no single pitch tracks confidently (confidence {}): more than one pitched source, or chorus/detune, is likely",
            m.nf.partial_frac * 100.0, py_num(m.nf.pitch_confidence)));
    }
    if reasons.is_empty() {
        (false, "no blend measured in these channels, but a mixture can still hide here: scores describe the whole sound, not a separated source.".into())
    } else {
        (true, format!("mixture blend suspected: {}. Family/voice scores describe the blend, not a separated source.",
            reasons.join("; ")))
    }
}
const EV_PROOF_DETAIL: &str = "family/voice evidence templates tuned on known synthetic fixtures (docs/evidence-channels.md); blind test on real recordings owed; exact identity and words UNKNOWN";
fn ev_instrument(m: &EvMeasure) -> Json {
    let nf = &m.nf;
    let h = &m.harmonics;
    let gate = m.pitched_gate * m.audible;
    let sustained = clamp01(1.0 - nf.env_cv / 0.8)
        * clamp01(1.0 - nf.onset_rate / 4.0);
    let pure = gate * (0.7 * (-6.0 * m.harm_energy).exp()
        + 0.3 * clamp01((nf.partial_frac - 0.8) / 0.18));
    let reed = gate * (0.45 * m.odd_share + 0.35 * clamp01(h[2] / 0.35)
        + 0.2 * (1.0 - clamp01(h[1] / 0.4)));
    let brass = gate * (0.6 + 0.4 * m.mono) * (
        0.4 * clamp01(m.brightness / 0.8) + 0.3 * clamp01(h[1] / 0.8)
        + 0.3 * clamp01(mean(&h[3..8]) / 0.5));
    let string = gate * (0.55 * m.saw_fit
        + 0.25 * clamp01(h[1] / 0.5) * (1.0 - clamp01((h[1] - 0.6) / 0.4))
        + 0.2 * clamp01(m.brightness / 0.15)
            * (1.0 - clamp01((m.brightness - 0.4) / 0.6)));
    let mut percussive = m.texture_audible * (
        0.3 * clamp01(nf.onset_rate / 3.0)
        + 0.35 * clamp01(nf.env_cv / 1.5)
        + 0.35 * clamp01((nf.crest - 2.0) / 8.0));
    if nf.env_cv < 0.3 && nf.crest < 2.5 { percussive *= 0.5; }
    let mut noise = m.texture_audible * (
        0.4 * clamp01(nf.flatness.unwrap_or(0.0) / 0.6)
        + 0.35 * clamp01(nf.residual_frac / 0.5)
        + 0.25 * (1.0 - nf.pitch_confidence));
    noise *= 1.0 - 0.5 * clamp01(nf.env_cv / 1.5);
    let blend_or_unpitched = if m.blend { 1.0 }
        else { 1.0 - clamp01((nf.pitch_confidence - 0.3) / 0.5) };
    let partial_factor = clamp01((nf.partial_frac - 0.8) / 0.18);
    let tonal_audible = if m.ultrasonic { 0.0 } else { m.texture_audible };
    let pad = tonal_audible * (0.2 * partial_factor
        + 0.5 * blend_or_unpitched * partial_factor
        + 0.15 * sustained * partial_factor
        + 0.1 * clamp01(nf.mid / 0.8) * partial_factor);
    let centroid = m.centroid.unwrap_or(0.0);
    let bass = tonal_audible * (if centroid > 0.0 {
            clamp01((300.0 / centroid).log2() / 1.8) } else { 0.0 })
        * clamp01(nf.bass / 0.8)
        * clamp01((nf.partial_frac - 0.6) / 0.35);
    let mut pitch_txt = match m.pitch {
        Some(p) => format!("pitch {} Hz (confidence {})",
            py_int(p), py_num(nf.pitch_confidence)),
        None => "no stable pitch".into(),
    };
    if m.pitch_suspect {
        pitch_txt += &format!(", but centroid {} Hz sits far below it: pitch tracker alias, harmonic profile discounted",
            py_int(centroid));
    }
    let harm_txt = if m.pitch.is_some() {
        format!("harmonics H1-H10 rel. {}",
            h.iter().map(|v| format!("{:.2}", v)).collect::<Vec<_>>().join("/"))
    } else { "no harmonic profile".into() };
    let entries: Vec<(&str, f64, Vec<String>)> = vec![
        ("pure-tone/flute-like", pure, vec![harm_txt.clone(),
            format!("harmonic energy beyond H1 is {:.3}; partials carry {:.1}% of power",
                m.harm_energy, nf.partial_frac * 100.0), pitch_txt.clone()]),
        ("reed-like odd-harmonic", reed, vec![
            format!("odd harmonics carry {:.0}% of the H2-H10 energy; H3/H1 {:.2}, H2/H1 {:.2}",
                m.odd_share * 100.0, h[2], h[1]), harm_txt.clone()]),
        ("brass-like bright harmonic", brass, vec![
            format!("brightness (H5+ power rel. H1) {:.2}; H2/H1 {:.2}; mean H4-H8 {:.2}; decay monotonicity {:.0}%",
                m.brightness, h[1], mean(&h[3..8]), m.mono * 100.0),
            format!("centroid {} Hz, {}", py_int(centroid), pitch_txt.clone())]),
        ("string-like saw harmonic", string, vec![
            format!("1/k saw-profile fit {:.2}; H2/H1 {:.2} (saw expects 0.50); brightness {:.2}",
                m.saw_fit, h[1], m.brightness), harm_txt.clone()]),
        ("percussive", percussive, vec![
            format!("{} onsets/s, envelope variation {}, crest {}",
                py_num(nf.onset_rate), py_num(nf.env_cv), py_num(nf.crest))]),
        ("noise", noise, vec![
            format!("spectral flatness {}, residual {:.1}% of power, pitch confidence {}",
                nf.flatness.map(py_num).unwrap_or_else(|| "None".into()),
                nf.residual_frac * 100.0, py_num(nf.pitch_confidence))]),
        ("pad/bed", pad, vec![
            format!("partials {:.1}%, pitch confidence {}, envelope variation {}, mid-band share {:.0}%{}",
                nf.partial_frac * 100.0, py_num(nf.pitch_confidence),
                py_num(nf.env_cv), nf.mid * 100.0,
                if m.blend { "; blend fingerprint (harmonic > 2x H1)" } else { "" })]),
        ("bass-heavy", bass, vec![
            format!("centroid {} Hz, bass-band share {:.0}%, partials {:.1}%",
                py_int(centroid), nf.bass * 100.0, nf.partial_frac * 100.0)]),
    ];
    let mut families: Vec<Json> = entries.into_iter().map(|(name, score, ev)| {
        obj(vec![("family", s(name)),
            ("score", num(round_dp(clamp01(score), 3))),
            ("evidence", Json::Arr(ev.iter().map(|e| s(e)).collect())),
            ("evidence_label", s("OBSERVED")),
            ("score_label", s("INFERRED"))])
    }).collect();
    families.sort_by(|a, b| b.get("score").and_then(|v| v.as_f64())
        .unwrap_or(0.0).partial_cmp(
            &a.get("score").and_then(|v| v.as_f64()).unwrap_or(0.0)).unwrap());
    let top_score = families[0].get("score").and_then(|v| v.as_f64()).unwrap_or(0.0);
    let second = families[1].get("score").and_then(|v| v.as_f64()).unwrap_or(0.0);
    let top_family = families[0].get("family").cloned().unwrap_or(Json::Null);
    let margin = round_dp(top_score - second, 3);
    let (suspected, warning) = ev_mixture(m,
        if top_score >= 0.2 { Some(margin) } else { None });
    let mut out: Vec<(String, Json)> = vec![
        ("families".into(), Json::Arr(families)),
        ("top_family".into(), if top_score >= 0.2 { top_family } else { Json::Null }),
        ("top_score".into(), num(top_score)),
        ("margin".into(), num(margin)),
        ("pitch_hz".into(), opt_num(m.pitch)),
        ("pitch_suspect".into(), Json::Bool(m.pitch_suspect)),
        ("blend_fingerprint".into(), Json::Bool(m.blend)),
        ("mixture_suspected".into(), Json::Bool(suspected)),
        ("mixture_blend_warning".into(), s(&warning)),
    ];
    if let Some(note) = ev_gate_note(m) {
        out.push(("gate".into(), s(&note)));
    }
    out.extend([
        ("identity".into(), s("UNKNOWN")),
        ("identity_label".into(), s("UNKNOWN")),
        ("unknown".into(), s("exact instrument identity; which sources are present in a mixture; acoustic vs electronic")),
        ("unknown_label".into(), s("UNKNOWN")),
        ("proof_state".into(), s("tuned-on-known")),
        ("proof_detail".into(), s(EV_PROOF_DETAIL)),
        ("fingerprint".into(), m.fp.clone()),
        ("naming_features".into(), features_json(nf)),
        ("method".into(), s("evidence ministry: transparent family templates on fingerprint() harmonics + naming_features() texture; scores are evidence strengths, not identity or probability")),
    ]);
    Json::Obj(out)
}
fn ev_voice(m: &EvMeasure) -> Json {
    let nf = &m.nf;
    let mut evidence: Vec<String> = Vec::new();
    let mut contested: Vec<String> = Vec::new();
    let note = ev_gate_note(m);
    if let Some(note) = &note {
        if m.audible == 0.0 {
            return obj(vec![
                ("presence_score", num(0.0)), ("label", s("absent")),
                ("thresholds", obj(vec![("present_at_least", num(0.55)),
                    ("absent_at_most", num(0.35))])),
                ("evidence", Json::Arr(vec![s(note)])),
                ("contested_evidence", Json::Arr(vec![
                    s("content under the gate is UNKNOWN, not proven voiceless")])),
                ("identity", s("UNKNOWN")), ("words", s("UNKNOWN")),
                ("unknown_label", s("UNKNOWN")),
                ("proof_state", s("tuned-on-known")),
                ("proof_detail", s(EV_PROOF_DETAIL)),
                ("method", s("evidence ministry: audibility gate first")),
            ]);
        }
    }
    let range_factor = |pitch: Option<f64>| -> f64 {
        match pitch {
            Some(p) if (70.0..=400.0).contains(&p) => 1.0,
            Some(p) if (50.0..70.0).contains(&p)
                || (400.0 < p && p <= 600.0) => 0.5,
            _ => 0.0,
        }
    };
    let mut pitch_term = 0.0;
    if m.pitch.is_some() && !m.pitch_suspect && !m.blend {
        let p = m.pitch.unwrap();
        pitch_term = nf.pitch_confidence * range_factor(m.pitch);
        evidence.push(format!("pitch {} Hz at confidence {} ({} the 70-400 Hz voice range used here)",
            py_int(p), py_num(nf.pitch_confidence),
            if range_factor(m.pitch) == 1.0 { "inside" }
            else { "at the edge of/outside" }));
    } else if m.blend {
        contested.push("blend fingerprint: the tracked pitch is a chord/mixture artefact, not one voice's pitch".into());
    } else if m.pitch_suspect {
        contested.push(format!("pitch {} Hz is an alias artefact (centroid {} Hz far below it)",
            py_int(m.pitch.unwrap_or(0.0)), py_int(m.centroid.unwrap_or(0.0))));
    } else {
        evidence.push("no stable pitch: a sustained voice would usually track".into());
    }
    let mut formant_term = 0.0;
    if m.pitch.is_some() && !m.blend && !m.pitch_suspect {
        let h10 = &m.harmonics10;
        let mut best = 0.0f64;
        let mut best_info: Option<(usize, f64, f64, f64)> = None;
        for i in 2..10usize {
            let mut neigh = vec![h10[i - 1]];
            if i < 9 { neigh.push(h10[i + 1]); }
            let ratio = h10[i] / (mean(&neigh) + 1e-9);
            let mut peakiness = clamp01((ratio - 1.0) / 2.0)
                * clamp01(h10[i] / 0.4);
            let freq = (i + 1) as f64 * m.pitch.unwrap();
            if !(300.0..=3500.0).contains(&freq) { peakiness *= 0.3; }
            if peakiness > best {
                best = peakiness;
                best_info = Some((i + 1, freq, h10[i], ratio));
            }
        }
        let envelope_rise = clamp01(
            (h10[2..].iter().cloned().fold(0.0, f64::max)
                / h10[0].max(h10[1]).max(1e-9) - 1.0) / 2.0);
        formant_term = best.max(envelope_rise);
        if let Some((k, freq, amp, ratio)) = best_info {
            if formant_term > 0.2 {
                evidence.push(format!("formant-like peak at H{} (~{} Hz, {:.2} rel. H1, {:.1}x its neighbours); fingerprint formant peak {} Hz",
                    k, py_int(freq), amp, ratio,
                    m.fp.get("formant_peak_hz").and_then(|v| v.as_f64())
                        .map(py_int).unwrap_or_else(|| "None".into())));
                if m.odd_share > 0.7 {
                    contested.push(format!("odd harmonics carry {:.0}% of H2-H10 energy: a reed-like source explains the same peaks without a voice",
                        m.odd_share * 100.0));
                }
            } else {
                evidence.push("no formant-like harmonic peak above its neighbours (smooth harmonic decay)".into());
            }
        } else {
            evidence.push("no formant-like harmonic peak above its neighbours (smooth harmonic decay)".into());
        }
    }
    let movement = m.fp.get("pitch_movement_cents_std")
        .and_then(|v| v.as_f64());
    let mut movement_term = 0.0;
    if let Some(mv) = movement {
        if m.pitch.is_some() && !m.blend {
            movement_term = if mv <= 120.0 { clamp01(mv / 20.0) }
                else { (1.0 - (mv - 120.0) / 300.0).max(0.3) };
            evidence.push(if movement_term > 0.2 {
                format!("pitch movement {:.0} cents std (vibrato/phrase contour evidence)", mv)
            } else {
                format!("pitch movement only {:.0} cents std: frozen pitch, steady-source-like", mv)
            });
            if movement_term <= 0.2 {
                contested.push("no vibrato or phrase movement measured: a steady instrument explains this pitch as well".into());
            }
        }
    }
    let env_term = clamp01(nf.env_cv / 0.35)
        * (1.0 - clamp01((nf.env_cv - 1.2) / 1.5))
        * clamp01(nf.onset_rate / 0.5);
    evidence.push(if env_term > 0.3 {
        format!("envelope variation {}, {} onsets/s (syllable-rate modulation evidence)",
            py_num(nf.env_cv), py_num(nf.onset_rate))
    } else {
        format!("envelope variation {}: steady or percussive envelope, not syllabic",
            py_num(nf.env_cv))
    });
    let breath_term = clamp01((nf.residual_frac - 0.015) / 0.06)
        * (1.0 - clamp01((nf.residual_frac - 0.3) / 0.3));
    if breath_term > 0.3 {
        evidence.push(format!("residual {:.1}% of power: breath/noise component beside the partials",
            nf.residual_frac * 100.0));
    }
    let richness_term = clamp01(m.brightness / 0.5);
    if m.brightness > 0.4 && m.mono > 0.8 {
        contested.push(format!("brightness {:.2} with smooth monotonic decay: a brass-like source explains the harmonic richness without a voice",
            m.brightness));
    }
    let mut score = (0.15 * pitch_term + 0.25 * formant_term
        + 0.20 * movement_term + 0.15 * env_term
        + 0.15 * breath_term + 0.10 * richness_term) * m.audible;
    if pitch_term == 0.0 {
        score = score.min(0.2);
        if nf.partial_frac > 0.9
            && (0.025..=0.3).contains(&nf.residual_frac)
            && (0.1..=0.6).contains(&nf.env_cv)
            && (0.5..=2.0).contains(&nf.onset_rate) {
            score = score.max(0.4);
            contested.push(format!("tonal mixture with breath-like residual ({:.1}%) and syllable-rate envelope but no tracked pitch: a buried voice is neither established nor excluded",
                nf.residual_frac * 100.0));
        }
    }
    let score = round_dp(clamp01(score), 3);
    let label = if score >= 0.55 { "present" }
        else if score <= 0.35 { "absent" } else { "unknown" };
    if contested.is_empty() {
        contested.push("no strong counter-evidence in these channels; identity and words remain UNKNOWN regardless".into());
    }
    let (suspected, warning) = ev_mixture(m, None);
    let mut out: Vec<(String, Json)> = vec![
        ("presence_score".into(), num(score)),
        ("label".into(), s(label)),
        ("thresholds".into(), obj(vec![
            ("present_at_least", num(0.55)),
            ("absent_at_most", num(0.35)),
            ("between", s("unknown"))])),
        ("evidence".into(), Json::Arr(evidence.iter().map(|e| s(e)).collect())),
        ("contested_evidence".into(),
            Json::Arr(contested.iter().map(|e| s(e)).collect())),
        ("mixture_suspected".into(), Json::Bool(suspected)),
        ("mixture_blend_warning".into(), s(&warning)),
    ];
    if let Some(note) = note {
        out.push(("gate".into(), s(&note)));
    }
    out.extend([
        ("identity".into(), s("UNKNOWN")),
        ("words".into(), s("UNKNOWN")),
        ("unknown".into(), s("who is singing/speaking, and what words")),
        ("unknown_label".into(), s("UNKNOWN")),
        ("proof_state".into(), s("tuned-on-known")),
        ("proof_detail".into(), s(EV_PROOF_DETAIL)),
        ("pitch_hz".into(), opt_num(m.pitch)),
        ("formant_peak_hz".into(),
            m.fp.get("formant_peak_hz").cloned().unwrap_or(Json::Null)),
        ("method".into(), s("evidence ministry: voice-range pitch + formant peakiness + pitch movement + syllabic envelope + breath residual + harmonic richness, weighted transparently (0.15/0.25/0.20/0.15/0.15/0.10) on fingerprint() + naming_features()")),
    ]);
    Json::Obj(out)
}
pub fn evidence_json(samples: &[f64]) -> Json {
    let m = ev_measure(samples);
    obj(vec![
        ("instrument_evidence", ev_instrument(&m)),
        ("voice_presence", ev_voice(&m)),
        ("duration_sec", num(round_dp(m.duration, 3))),
        ("proof_state", s("tuned-on-known")),
        ("proof_detail", s(EV_PROOF_DETAIL)),
        ("method", s("evidence ministry: instrument-family and voice-presence evidence channels on fingerprint() + naming_features()")),
    ])
}

#[cfg(test)]
mod tests6 {
    use super::*;
    #[test]
    fn npc_refuses_audio() {
        assert!(npc_refuse_audio("song.mp3").is_err());
        assert!(npc_refuse_audio("info.ttp").is_ok());
        assert!(npc_refuse_audio("analysis.json").is_ok());
    }
    #[test]
    fn naming_layered_bursty_call_cap() {
        // L1 parity with Python: layered winner, bursty
        // pitched-call texture capped at 0.70 (FIX3).
        let f = NamingFeatures {
            bass: 0.3, mid: 0.65, treble: 0.05,
            centroid_hz: Some(900.0), flatness: Some(0.0),
            partial_frac: 0.95, residual_frac: 0.05,
            env_cv: 1.0, onset_rate: 3.0, crest: 4.0,
            quiet_fraction: 0.3, bed_level_db: -40.0,
            pitch_median_hz: Some(300.0), pitch_confidence: 0.8,
            rms_db: -16.0, peak_db: -3.0,
            dc_offset: 0.0, dc_share: 0.0,
            ultrasonic_share: 0.0, above_core_share: 0.0,
            duration_sec: 5.0,
            pitch_presence: 0.8, pitch_movement_cents: 0.0,
            pitch_bin_share: 0.0,
            active_quiet_fraction: 0.3,
            relative_quiet_fraction: 0.3,
            onset_regularity: 0.0, syllabic_share: 0.0,
            hf_tonal_share: 0.0,
            vt_pitch: 0.0, vt_formant: 0.0, vt_movement: 0.0,
            vt_syllabic: 0.0, vt_breath: 0.0, vt_richness: 0.0,
        };
        let named = name_from_features(&f);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("tonal layered sound with rhythmic layer"));
        let conf = named.get("confidence")
            .and_then(|c| c.get("confidence"))
            .and_then(|v| v.as_f64());
        assert_eq!(conf, Some(0.70));
        let ev = named.get("evidence").and_then(|v| v.as_str())
            .unwrap_or("");
        assert!(ev.contains("bursty pitched-call texture as layered"),
                "{}", ev);
    }
    #[test]
    fn naming_tone_voice_like_range() {
        let samples: Vec<f64> = (0..44100 * 2)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 220.0 * i as f64 / SR44).sin())
            .collect();
        let f = naming_features(&samples);
        assert!(f.partial_frac > 0.9, "{}", f.partial_frac);
        let named = name_from_features(&f);
        assert_eq!(named.get("name_label").and_then(|v| v.as_str()), Some("INFERRED"));
    }
    #[test]
    fn naming_duty_cycle_sparse_vs_eventful_noise() {
        // Pilot fix: sparse requires actual quiet between
        // events; a sounding noise bed with pops is noise-like.
        let mut sparse = vec![0.0; 44100 * 4];
        for k in 0..3 {
            let start = 22050 + k * 66150;
            for j in 0..11025 {
                let env = (std::f64::consts::PI * j as f64 / 11025.0).sin();
                sparse[start + j] += 0.6 * env
                    * (2.0 * std::f64::consts::PI * 880.0 * j as f64 / SR44).sin();
            }
        }
        let f = naming_features(&sparse);
        assert!(f.quiet_fraction >= 0.5, "{}", f.quiet_fraction);
        let named = name_from_features(&f);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("sparse events in silence"));
        assert!(named.get("evidence").and_then(|v| v.as_str())
                    .unwrap().contains("quiet fraction"));
        // Deterministic pseudo-noise bed + loud pops (frying-like).
        let mut seed = 123456789u64;
        let mut rnd = move || {
            seed = seed.wrapping_mul(6364136223846793005)
                .wrapping_add(1442695040888963407);
            ((seed >> 33) as f64 / (1u64 << 31) as f64) - 1.0
        };
        let mut bed: Vec<f64> = (0..44100 * 4).map(|_| 0.05 * rnd()).collect();
        for k in 0..40 {
            let start = (k * 4410 + 1000).min(bed.len() - 500);
            for j in 0..400 {
                bed[start + j] += 0.9 * (-(j as f64) / 60.0).exp() * rnd();
            }
        }
        let f = naming_features(&bed);
        assert!(f.quiet_fraction < 0.5, "{}", f.quiet_fraction);
        let named = name_from_features(&f);
        assert_ne!(named.get("name").and_then(|v| v.as_str()),
                   Some("sparse events in silence"));
    }
    #[test]
    fn naming_too_short_quiet_and_silence() {
        // B7: 0.01 s tone is too-short, not noise; empty is
        // silence. G5: RMS -61 dB tone below gate, not tonal.
        let tiny: Vec<f64> = (0..441)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / SR44).sin())
            .collect();
        let named = naming_json(&tiny);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("too short to name, content UNKNOWN"));
        assert_eq!(named.get("timeline")
                       .and_then(|t| t.get("too_short")),
                   Some(&Json::Bool(true)));
        let named = naming_json(&[]);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("silence / below audibility gate"));
        let amp = 10f64.powf(-61.0 / 20.0) * 2.0f64.sqrt();
        let quiet: Vec<f64> = (0..44100 * 2)
            .map(|i| amp * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / SR44).sin())
            .collect();
        let named = naming_json(&quiet);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("silence / below audibility gate"));
        // NaN/Inf direct input sanitised, never crashes (B2).
        let mut bad = vec![f64::NAN, f64::INFINITY, 1e30];
        bad.extend((0..44100 * 2).map(|i| {
            0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / SR44).sin()
        }));
        let named = naming_json(&bad);
        assert!(named.get("name").and_then(|v| v.as_str())
                    .unwrap().contains("pitched source"));
    }
    #[test]
    fn glitch_g3_12khz_not_voice_like() {
        let samples: Vec<f64> = (0..44100 * 3)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 12000.0 * i as f64 / SR44).sin())
            .collect();
        let f = naming_features(&samples);
        assert_eq!(f.centroid_hz, Some(12000.0));
        assert!(f.above_core_share >= 0.5, "{}", f.above_core_share);
        let named = name_from_features(&f);
        assert_eq!(named.get("name").and_then(|v| v.as_str()),
                   Some("high-frequency tonal sound above core bound"));
        assert!(named.get("core_bound").is_some());
        // Voice-range tone untouched.
        let tone: Vec<f64> = (0..44100 * 3)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 220.0 * i as f64 / SR44).sin())
            .collect();
        let named = name_from_features(&naming_features(&tone));
        assert!(named.get("name").and_then(|v| v.as_str())
                .unwrap().contains("voice-like"));
        assert!(named.get("core_bound").is_none());
    }
    #[test]
    fn confidence_levels() {
        let result = parse_json(r#"{"source":{"duration_sec":60,"decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}},"summary":{"estimated_tempo_bpm":120,"tempo_window_sec":[0,60]},"melody":{"yin_frames":10,"ac_only_frames":0,"interp_frames":0},"timeline":[],"sections":[],"self_check":{"checks":[{"passed":true}]}}"#).unwrap();
        let c = confidence_json(&result).unwrap();
        assert_eq!(c.get("tempo").unwrap().get("confidence").unwrap().as_f64(), Some(1.0));
        assert_eq!(c.get("stereo_space").unwrap().get("level").unwrap().as_str(), Some("medium"));
    }
    #[test]
    fn eye_contains_sections() {
        let result = parse_json(r#"{"source":{"duration_sec":10,"file_name":"x.wav","decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}},"summary":{"a":1},"confidence":{},"picture":{"windows_db":[[-20,-30],[-25,-35]]},"timeline":[{"end_sec":0.25,"rms_db":-20}],"naming":{"timeline":{"segments":[{"start_sec":0,"end_sec":10,"name":"mixed sound, texture only"}]}}}"#).unwrap();
        let html = render_eye_html(&result).unwrap();
        assert!(html.contains("Naming timeline"));
        assert!(html.contains("mixed sound, texture only"));
        assert!(html.contains("lossless"));
    }
    #[test]
    fn limiter_bounds_peak() {
        let chan = vec![vec![2.0; 4410]];
        let out = apply_listening_limiter(&chan, 1.01);
        assert!(out[0].iter().all(|v| v.abs() <= 0.9500001));
    }

    #[test]
    fn evidence_sine_pure_tone_voice_absent() {
        let samples: Vec<f64> = (0..44100 * 2)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 220.0 * i as f64 / SR44).sin())
            .collect();
        let ev = evidence_json(&samples);
        let inst = ev.get("instrument_evidence").unwrap();
        assert_eq!(inst.get("top_family").and_then(|v| v.as_str()),
                   Some("pure-tone/flute-like"));
        assert_eq!(inst.get("proof_state").and_then(|v| v.as_str()),
                   Some("tuned-on-known"));
        let voice = ev.get("voice_presence").unwrap();
        assert_eq!(voice.get("label").and_then(|v| v.as_str()),
                   Some("absent"));
    }
}
