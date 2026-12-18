//! Step 6 final pieces: NPC verifier, naming, stereo,
//! fingerprint, eye HTML, confidence, listening bounds.
//! Port of tinytunes_npc.py, ministries/naming.py, stereo.py,
//! fingerprint.py, eye.py, confidence.py, listening.py.
//! Std only. Bounds named: listening MP3 render stays
//! FFmpeg-named (exit 3 in binary), WAV render owned;
//! naming encoder-shaped note joins only when a source
//! report JSON is supplied to the mode (binary contract).
use crate::round_dp;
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
fn hann(frame: usize) -> Vec<f64> {
    (0..frame).map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (frame - 1) as f64).cos()).collect()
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
}
pub fn naming_features(samples_in: &[f64]) -> NamingFeatures {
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
    let mut flatness_values = Vec::new();
    let mut start = 0usize;
    while start + frame <= samples.len() {
        let mag = mag_spectrum(samples, start, frame, &window);
        let power: Vec<f64> = mag.iter().map(|m| m * m).collect();
        total += power.iter().sum::<f64>();
        for b in 0..bins {
            let freq = b as f64 * SR44 / frame as f64;
            centroid_num += power[b] * freq;
            if freq >= 16000.0 { ultrasonic_power += power[b]; }
            if freq >= 8000.0 { above_core_power += power[b]; }
            if (20.0..250.0).contains(&freq) { bass += power[b]; }
            else if (250.0..4000.0).contains(&freq) { mid += power[b]; }
            else if (4000.0..18000.0).contains(&freq) { treble += power[b]; }
        }
        let mut peaks: Vec<usize> = (4..bins - 1)
            .filter(|&b| mag[b] > mag[b - 1] && mag[b] >= mag[b + 1])
            .collect();
        peaks.sort_by(|&a, &b| mag[b].partial_cmp(&mag[a]).unwrap());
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
    let duration = samples.len() as f64 / SR44;
    let jumps = env.windows(2)
        .filter(|p| (p[1] + 1e-9).ln() - (p[0] + 1e-9).ln() > 0.5)
        .count();
    let onset_rate = if duration > 0.0 { jumps as f64 / duration } else { 0.0 };
    let rms = if samples.is_empty() { 0.0 } else {
        (samples.iter().map(|v| v * v).sum::<f64>() / samples.len() as f64).sqrt()
    };
    let peak = samples.iter().map(|v| v.abs()).fold(0.0, f64::max);
    let crest = peak / (rms + 1e-12);
    let dc_offset = if samples.is_empty() { 0.0 } else { mean(samples) };
    let dc_share = if rms > 0.0 { dc_offset * dc_offset / (rms * rms) } else { 0.0 };
    let (pitches, confs) = pitch_track(samples, 0.3);
    NamingFeatures {
        bass: band(bass), mid: band(mid), treble: band(treble),
        centroid_hz: if total > 0.0 { Some((centroid_num / total).round_ties_even()) } else { None },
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
    }
}
fn pitch_track(samples: &[f64], conf_min: f64) -> (Vec<f64>, Vec<f64>) {
    let (pf, ph, fft_size) = (4410usize, 11025usize, 16384usize);
    let (mut pitches, mut confs) = (Vec::new(), Vec::new());
    let mut st = 0usize;
    while st + pf < samples.len() {
        let seg = &samples[st..st + pf];
        let rms = (seg.iter().map(|v| v * v).sum::<f64>() / pf as f64).sqrt();
        if rms >= 1e-4 {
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
            let lag = (lo..hi).max_by(|&a, &b| ac[a].re.partial_cmp(&ac[b].re).unwrap()).unwrap();
            let conf = ac[lag].re / (ac[0].re + 1e-18);
            if conf > conf_min {
                pitches.push(SR44 / lag as f64);
                confs.push(conf);
            }
        }
        st += ph;
    }
    (pitches, confs)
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
    ])
}
pub fn name_from_features(f: &NamingFeatures) -> Json {
    let (name, unknown, evidence): (&str, &str, String) =
        if f.peak_db <= -60.0 {
            ("silence / below audibility gate",
             "any content below the -60 dBFS peak gate",
             format!("peak {} dBFS, RMS {} dBFS: nothing sounds above the audibility gate",
                     py_num(f.peak_db), py_num(f.rms_db)))
        } else if f.duration_sec < 4096.0 / SR44 {
            // B7 too-short: no FFT frame; not noise (naming.py).
            ("too short to name, content UNKNOWN",
             "what the too-short sound is",
             format!("duration {} s is under one naming frame ({:.3} s); peak {} dBFS, RMS {} dBFS measured, texture not established",
                     py_num(f.duration_sec), 4096.0 / SR44,
                     py_num(f.peak_db), py_num(f.rms_db)))
        } else if f.rms_db <= -60.0 && f.crest <= 15.0 {
            // G5 quiet bound: bands read 0.0 at this RMS.
            ("silence / below audibility gate",
             "any content at or below -60 dBFS RMS",
             format!("RMS {} dBFS (peak {} dBFS, crest {}): at/below the -60 dB RMS gate where core band shares read 0.0; not named tonal",
                     py_num(f.rms_db), py_num(f.peak_db), py_num(f.crest)))
        } else if f.dc_share >= 0.99 && f.dc_offset.abs() >= 1e-3 {
            ("DC offset, no audible oscillation",
             "whether any sound sits under the offset",
             format!("constant offset {} carries {:.1}% of the power; RMS {} dBFS is offset, not sound",
                     py_num(f.dc_offset), f.dc_share * 100.0, py_num(f.rms_db)))
        } else if f.ultrasonic_share >= 0.9 {
            ("ultrasonic content above audibility gate",
             "any audible content under the ultrasonic energy",
             format!("{:.1}% of power above 16000 Hz, centroid {} Hz: above the audibility gate, not an audible sound",
                     f.ultrasonic_share * 100.0,
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into())))
        } else if f.quiet_fraction >= 0.5 && f.onset_rate <= 3.0
            && f.env_cv >= 1.0 {
            // Duty-cycle sparse (pilot fix, naming.py parity).
            ("sparse events in silence", "what the events are",
             format!("quiet fraction {} of 10 ms frames below -50 dBFS, bed level {} dBFS, crest factor {}, envelope variation {}",
                     py_num(f.quiet_fraction), py_num(f.bed_level_db),
                     py_num(f.crest), py_num(f.env_cv)))
        } else if f.above_core_share >= 0.5
            || f.centroid_hz.map(|c| c >= 8000.0).unwrap_or(false) {
            // G3 centroid/core gate (naming.py parity).
            (if f.partial_frac > 0.88 {
                "high-frequency tonal sound above core bound"
             } else {
                "high-frequency noise-like sound above core bound"
             },
             "source identity; content the 16 kHz mono core cannot hear",
             format!("{:.1}% of power above 8000 Hz, centroid {} Hz, partials {}: naming hears 44.1 kHz, the core hears mono 16 kHz, so core pitch/level there is alias/discarded residue, not voice evidence",
                     f.above_core_share * 100.0,
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into()),
                     py_num(f.partial_frac)))
        } else if (f.partial_frac < 0.82 && f.pitch_confidence < 0.5)
            || (f.flatness.map(|v| v >= 0.30).unwrap_or(false)
                && f.pitch_confidence <= 0.75) {
            // Widened noise route (pilot fix, naming.py parity).
            ("noise-like sound, no stable pitch", "exact noise source",
             format!("flatness {}, residual {}, pitch confidence {}, quiet fraction {}, bed level {} dBFS",
                     f.flatness.map(py_num).unwrap_or_else(|| "None".into()),
                     py_num(f.residual_frac), py_num(f.pitch_confidence),
                     py_num(f.quiet_fraction), py_num(f.bed_level_db)))
        } else if (f.onset_rate >= 2.5 && f.env_cv > 0.8)
            || (f.onset_rate >= 4.0 && f.env_cv >= 0.62) {
            // Percussive second leg (pilot fix, naming.py parity).
            ("percussive / rhythmic hits", "which drum/instrument",
             format!("{} onsets/s, envelope variation {}", py_num(f.onset_rate), py_num(f.env_cv)))
        } else if f.pitch_confidence >= 0.8
            && f.pitch_median_hz.map(|p| p <= 200.0).unwrap_or(false)
            && f.partial_frac > 0.9 && f.onset_rate < 2.0 {
            ("sustained pitched source, voice-like", "voice vs instrument, words",
             format!("pitch {} Hz conf {}, partials {}",
                     py_int(f.pitch_median_hz.unwrap()), py_num(f.pitch_confidence), py_num(f.partial_frac)))
        } else if f.partial_frac > 0.98 && f.pitch_confidence < 0.6 {
            ("sustained tonal bed / pad, no single pitch", "which instrument",
             format!("partials {}, pitch confidence {}", py_num(f.partial_frac), py_num(f.pitch_confidence)))
        } else if f.pitch_confidence >= 0.6
            && f.pitch_median_hz.map(|p| (70.0..=500.0).contains(&p)).unwrap_or(false)
            && f.partial_frac > 0.9 && f.onset_rate < 1.0 {
            ("sustained pitched source, voice-like range", "voice vs instrument, words",
             format!("pitch {} Hz conf {}, partials {}",
                     py_int(f.pitch_median_hz.unwrap()), py_num(f.pitch_confidence), py_num(f.partial_frac)))
        } else if f.partial_frac > 0.88 && f.bass > 0.35 {
            ("dense bass-heavy sound", "individual sources, acoustic vs electronic",
             format!("bass share {}, partials {}, centroid {} Hz",
                     py_num(f.bass), py_num(f.partial_frac),
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into())))
        } else if f.partial_frac > 0.88 {
            ("tonal layered sound with rhythmic layer", "individual sources",
             format!("partials {}, onsets {}/s, centroid {} Hz",
                     py_num(f.partial_frac), py_num(f.onset_rate),
                     f.centroid_hz.map(py_int).unwrap_or_else(|| "None".into())))
        } else {
            ("mixed sound, texture only", "source identity",
             format!("partials {}, flatness {}", py_num(f.partial_frac),
                     f.flatness.map(py_num).unwrap_or_else(|| "None".into())))
        };
    // Stage-2 margin law: edge <=0.75, decisive >=edge+0.10,
    // route-true basis, content null behind gates.
    // Fixture-expansion recalibration: NAMING_EDGE_SHIFT is
    // the single parameter fitted on the fit half only
    // (FIXTURE-EXPANSION-PLAN.md s3); Python parity exact.
    const NAMING_EDGE_SHIFT: f64 = 0.05;
    fn clamp01(v: f64) -> f64 { v.clamp(0.0, 1.0) }
    fn scaled(edge: f64, cap: f64, margin: f64) -> f64 {
        let edge = edge + NAMING_EDGE_SHIFT;
        let cap = (cap + NAMING_EDGE_SHIFT).min(0.95);
        round_dp(edge + (cap - edge) * clamp01(margin), 2)
    }
    let (conf_value, token, margin_note): (f64, &str, String) = match name {
        "silence / below audibility gate" => {
            if f.peak_db <= -60.0 {
                (scaled(0.70,0.95,(-60.0-f.peak_db)/40.0), "margin:silence-peak-gate",
                 format!("peak-gate route: peak {} dBFS margin below -60 dBFS gate", py_num(f.peak_db)))
            } else {
                (scaled(0.70,0.95,(-60.0-f.rms_db)/40.0), "margin:silence-rms-gate",
                 format!("RMS-gate route: RMS {} dBFS margin below -60 dBFS gate, crest {}", py_num(f.rms_db), py_num(f.crest)))
            }
        }
        "too short to name, content UNKNOWN" => (
            scaled(0.70,0.95,(4096.0/SR44-f.duration_sec)/(4096.0/SR44)), "margin:too-short",
            format!("duration {} s reversed-distance margin under one naming frame ({:.3} s)", py_num(f.duration_sec), 4096.0/SR44)),
        "DC offset, no audible oscillation" => {
            let share01=clamp01((f.dc_share-0.99)/0.01);
            let offset=f.dc_offset.abs();
            let offset01=if offset>0.0 { clamp01((offset/1e-3).log10()/2.0) } else { 0.0 };
            (scaled(0.70,0.95,share01.min(offset01)), "margin:dc-dual",
             format!("DC dual margin: dc_share {} over 0.99 and |dc_offset| {} over 0.001", py_num(f.dc_share), py_num(offset)))
        }
        "ultrasonic content above audibility gate" => (
            scaled(0.70,0.90,(f.ultrasonic_share-0.9)/0.1), "margin:ultrasonic-share",
            format!("ultrasonic share {} margin over 0.9 gate", py_num(f.ultrasonic_share))),
        "sparse events in silence" => {
            let m=clamp01((f.quiet_fraction-0.5)/0.4)
                .min(clamp01((3.0-f.onset_rate)/3.0))
                .min(clamp01(f.env_cv-1.0));
            (scaled(0.70,0.90,m), "margin:sparse-duty-cycle",
             format!("quiet fraction {} margin over duty-cycle gate, onset rate {}/s, envelope variation {}", py_num(f.quiet_fraction), py_num(f.onset_rate), py_num(f.env_cv)))
        }
        "high-frequency tonal sound above core bound" |
        "high-frequency noise-like sound above core bound" => {
            let tonal=name.starts_with("high-frequency tonal");
            let mut routes=Vec::new(); let mut margins=Vec::new();
            if f.above_core_share>=0.5 { routes.push(format!("above-core share {:.1}%",f.above_core_share*100.0)); margins.push(clamp01((f.above_core_share-0.5)/0.5)); }
            if f.centroid_hz.map(|c|c>=8000.0).unwrap_or(false) { routes.push(format!("centroid {} Hz",py_num(f.centroid_hz.unwrap()))); margins.push(clamp01((f.centroid_hz.unwrap()-8000.0)/8000.0)); }
            let partial01=if tonal { clamp01((f.partial_frac-0.88)/0.12) } else { clamp01((0.88-f.partial_frac)/0.88) };
            let m=margins.into_iter().fold(0.0f64,f64::max).min(partial01);
            (scaled(0.70,if tonal{0.85}else{0.80},m), "margin:hf-core-bound",
             format!("core-bound route(s) fired: {}; partial fraction {} {} 0.88 tonal split", routes.join(", "), py_num(f.partial_frac), if tonal{"over"}else{"at/under"}))
        }
        "noise-like sound, no stable pitch" => {
            let flat=f.flatness.unwrap_or(0.0); let mut routes=Vec::new(); let mut margins=Vec::new();
            if f.partial_frac<0.82 && f.pitch_confidence<0.5 {
                routes.push(format!("partial route (partials {} under 0.82, pitch confidence {} under 0.5)",py_num(f.partial_frac),py_num(f.pitch_confidence)));
                margins.push(clamp01((0.82-f.partial_frac)/0.82).min(clamp01((0.5-f.pitch_confidence)/0.5)));
            }
            if flat>=0.30 && f.pitch_confidence<=0.75 {
                routes.push(format!("flatness route (flatness {} over 0.30, pitch confidence {} at/under 0.75)",py_num(flat),py_num(f.pitch_confidence)));
                margins.push(clamp01((flat-0.30)/0.30).min(clamp01((0.75-f.pitch_confidence)/0.75)));
            }
            (scaled(0.70,0.90,margins.into_iter().fold(0.0f64,f64::max)), "margin:noise-route",
             format!("noise route(s) fired: {}",routes.join("; ")))
        }
        "percussive / rhythmic hits" => {
            let mut legs=Vec::new(); let mut margins=Vec::new();
            if f.onset_rate>=2.5 && f.env_cv>0.8 { legs.push("leg 1 (onset >= 2.5/s, env_cv > 0.8)"); margins.push(clamp01((f.onset_rate-2.5)/2.5).min(clamp01((f.env_cv-0.8)/0.4))); }
            if f.onset_rate>=4.0 && f.env_cv>=0.62 { legs.push("leg 2 (onset >= 4/s, env_cv >= 0.62)"); margins.push(clamp01((f.onset_rate-4.0)/4.0).min(clamp01((f.env_cv-0.62)/0.38))); }
            (scaled(0.70,0.85,margins.into_iter().fold(0.0f64,f64::max)), "margin:percussive-legs",
             format!("percussive {} fired: {} onsets/s, envelope variation {}",legs.join(", "),py_num(f.onset_rate),py_num(f.env_cv)))
        }
        "sustained pitched source, voice-like" => {
            let pitch=f.pitch_median_hz.unwrap_or(200.0);
            let m=clamp01((f.pitch_confidence-0.8)/0.2).min(clamp01((200.0-pitch)/140.0)).min(clamp01((f.partial_frac-0.9)/0.1)).min(clamp01((2.0-f.onset_rate)/2.0));
            (scaled(0.70,0.95,m), "margin:voice-like",
             format!("pitch {} Hz (bound 200), pitch confidence {} over 0.8, partials {} over 0.9, onsets {}/s under 2",py_num(pitch),py_num(f.pitch_confidence),py_num(f.partial_frac),py_num(f.onset_rate)))
        }
        "sustained tonal bed / pad, no single pitch" => {
            let m=clamp01((f.partial_frac-0.98)/0.02).min(clamp01((0.6-f.pitch_confidence)/0.6));
            (scaled(0.70,0.85,m), "margin:tonal-bed",
             format!("partials {} over 0.98, pitch confidence {} under 0.6",py_num(f.partial_frac),py_num(f.pitch_confidence)))
        }
        "sustained pitched source, voice-like range" => {
            let pitch=f.pitch_median_hz.unwrap_or(70.0);
            let m=clamp01((f.pitch_confidence-0.6)/0.4).min(clamp01((pitch-70.0).min(500.0-pitch)/215.0)).min(clamp01((f.partial_frac-0.9)/0.1)).min(clamp01(1.0-f.onset_rate));
            (scaled(0.70,0.90,m), "margin:voice-like-range",
             format!("pitch {} Hz inside 70-500 bounds, pitch confidence {} over 0.6, partials {} over 0.9, onsets {}/s under 1",py_num(pitch),py_num(f.pitch_confidence),py_num(f.partial_frac),py_num(f.onset_rate)))
        }
        "dense bass-heavy sound" => {
            let m=clamp01((f.partial_frac-0.88)/0.10).min(clamp01((f.bass-0.35)/0.50));
            (scaled(0.65,0.75,m), "margin:dense-bass",
             format!("bass share {} over 0.35, partials {} over 0.88",py_num(f.bass),py_num(f.partial_frac)))
        }
        "tonal layered sound with rhythmic layer" => (
            scaled(0.70,0.80,(f.partial_frac-0.88)/0.10), "margin:tonal-layered",
            format!("partials {} over 0.88",py_num(f.partial_frac))),
        _ => (0.50, "margin:mixed-generic", "generic bucket; no specific texture claimed".to_string()),
    };
    let basis = format!("[{}] margin-aware rule evidence strength ({}); own-threshold margin only, precedence/rival margin not scored; edge shift +{:.2} fitted on fit half of fixture-expansion calibration; proof uncalibrated, blind test owed", token, margin_note, NAMING_EDGE_SHIFT);
    let content_unknown = matches!(name,
        "silence / below audibility gate" | "too short to name, content UNKNOWN" |
        "DC offset, no audible oscillation" | "ultrasonic content above audibility gate");
    let content_detail = if content_unknown {
        obj(vec![("confidence",Json::Null),("level",s("unknown")),
            ("basis",s("[content-unknown] gate certainty is not content certainty: what is sounding behind this gate is UNKNOWN")),
            ("basis_token",s("content-unknown")),("proof_state",s("unknown")),
            ("proof_detail",s("absent evidence: confidence is null/unknown, not a numeric floor; basis_token names the missing evidence"))])
    } else {
        obj(vec![("confidence",num(conf_value)),("level",s(level(conf_value))),
            ("basis",s("[content-named] texture content named from present deciding evidence; identity stays UNKNOWN where evidence does not separate it")),
            ("basis_token",s("content-named")),("proof_state",s("uncalibrated")),
            ("proof_detail",s("margin-aware rule evidence strength; stage-2 margin formulas not yet calibrated on the expanded fixture set; blind naming test owed"))])
    };
    let content_value = if content_unknown { Json::Null } else { num(conf_value) };
    let mut result = match obj(vec![
        ("confidence", obj(vec![
            ("confidence", num(conf_value)),
            ("level", s(level(conf_value))),
            ("basis", s(&basis)),
            ("basis_token", s(token)),
            ("proof_state", s("uncalibrated")),
            ("proof_detail", s("margin-aware rule evidence strength; stage-2 margin formulas not yet calibrated on the expanded fixture set; blind naming test owed")),
            ("content_confidence", content_value.clone()),
            ("content_confidence_detail", content_detail.clone()),
        ])),
        ("content_confidence", content_value),
        ("content_confidence_detail", content_detail),
        ("name", s(name)), ("name_label", s("INFERRED")),
        ("evidence", s(&evidence)), ("evidence_label", s("OBSERVED")),
        ("unknown", s(unknown)), ("unknown_label", s("UNKNOWN")),
        ("proof_state", s("tuned-on-known")),
        ("proof_detail", s("texture-only names; rules tuned on known kinds/songs; blind naming test owed (docs/blind-naming-protocol.md); identity/words UNKNOWN; gate confidence and content confidence are separate claims (content_confidence is null/unknown where content is UNKNOWN); antiphase naming is Python-door only, excluded from Rust parity (naming divergence by door)")),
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
    let mut result = match name_from_features(&naming_features(samples)) {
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
        let named = name_from_features(&naming_features(seg));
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
            ("content_confidence", named.get("content_confidence").cloned().unwrap_or(Json::Null)),
            ("content_confidence_detail", named.get("content_confidence_detail").cloned().unwrap_or(Json::Null)),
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
        "naming ministry: transparent rules on partials/residual/pitch/onset/band features; texture names only, identity UNKNOWN where evidence does not separate it; pure Python (B12 bound: ~0.35 s per second of audio for whole-file features plus the same again for the 5 s timeline windows, measured 2026-12-14; the Rust naming path is the fast path)")));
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
            let mag = mag_spectrum(&mono, st, frame, &window);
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
    let (pitches, _) = pitch_track(samples, 0.5);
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
        let mag = mag_spectrum(samples, st, frame, &window);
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
    if v >= 0.85 { "high" } else if v >= 0.60 { "medium" } else { "low" }
}
pub fn confidence_json(result: &Json) -> Result<Json, String> {
    // Stage-2 matrix, D6 N1: direct-discard UNKNOWN under
    // unknown discards; indirect capped 0.85. Null UNKNOWN.
    fn entry(value: f64, basis: String, token: &str, cap: f64) -> Json {
        let v = round_dp(value.clamp(0.0, 1.0), 2).min(cap);
        obj(vec![("confidence", num(v)), ("level", s(level(v))),
            ("basis", s(&format!("[{}] {}", token, basis))),
            ("basis_token", s(token)), ("proof_state", s("uncalibrated")),
            ("proof_detail", s("stage-2 evidence-strength formulas; parked uncalibrated until the expanded calibration run earns calibrated-on-fixtures per field/input class; not blind-tested probability"))])
    }
    fn unknown(token: &str, basis: &str) -> Json {
        obj(vec![("confidence", Json::Null), ("level", s("unknown")),
            ("basis", s(&format!("[{}] {}", token, basis))),
            ("basis_token", s(token)), ("proof_state", s("unknown")),
            ("proof_detail", s("absent evidence: confidence is null/unknown, not a numeric floor; basis_token names the missing evidence"))])
    }
    fn indirect(e: Json) -> Json {
        if e.get("confidence").map(|v| v.is_null()).unwrap_or(true) { return e; }
        if let Json::Obj(m) = e {
            let mut out = Vec::new();
            for (k, v) in m {
                match k.as_str() {
                    "confidence" => out.push((k, num(v.as_f64().unwrap_or(0.0).min(0.85)))),
                    "level" => out.push((k, s("high"))), // fixed below by value check
                    "basis" => out.push((k, s(&format!("{}; [unknown-discards-indirect] unknown discards could change this evidence though the formula uses no discard term: capped at 0.85, proof uncalibrated for the fallback class", v.as_str().unwrap_or(""))))),
                    "basis_token" => out.push((k, s("unknown-discards-indirect"))),
                    _ => out.push((k, v)),
                }
            }
            // level must match capped value
            let capped = out.iter().find(|(k,_)| k=="confidence").and_then(|(_,v)| v.as_f64()).unwrap_or(0.0);
            for (k, v) in out.iter_mut() { if k == "level" { *v = s(level(capped)); } }
            Json::Obj(out)
        } else { e }
    }
    let empty = Json::Obj(vec![]);
    let source = result.get("source").unwrap_or(&empty);
    let summary = result.get("summary").unwrap_or(&empty);
    let melody = result.get("melody").unwrap_or(&empty);
    let timeline: &[Json] = result.get("timeline").and_then(|v| v.as_arr()).unwrap_or(&[]);
    let sections: &[Json] = result.get("sections").and_then(|v| v.as_arr()).unwrap_or(&[]);
    let picture_rows: &[Json] = result.get("picture").and_then(|p| p.get("windows_db"))
        .and_then(|v| v.as_arr()).unwrap_or(&[]);
    let texture = result.get("texture").unwrap_or(&empty);
    let b = discard_bounds(source);
    let discards = source.get("discards")
        .or_else(|| source.get("decoder_report").and_then(|r| r.get("discards")));
    let discards_empty = discards.and_then(|d| d.as_arr()).map(|a| a.is_empty()).unwrap_or(true);
    let unknown_discards = b.unknown_discards
        || b.decoder.as_deref() == Some("ffmpeg")
        || (b.decoder.is_none() && discards_empty);
    let duration = source.get("duration_sec").and_then(|v| v.as_f64())
        .or_else(|| timeline.last().and_then(|f| f.get("end_sec")).and_then(|v| v.as_f64()));
    let rms: Vec<f64> = timeline.iter()
        .filter_map(|f| f.get("rms_db").and_then(|v| v.as_f64())).collect();
    let frames = timeline.len();
    let sounding = rms.iter().filter(|v| **v > -60.0).count();
    let silent = !rms.is_empty() && sounding == 0;
    let too_short = duration.map(|d| d < 0.25).unwrap_or(false);
    let checks: &[Json] = result.get("self_check").and_then(|v| v.get("checks"))
        .and_then(|v| v.as_arr()).unwrap_or(&[]);
    let passed = checks.iter()
        .filter(|c| matches!(c.get("passed"), Some(Json::Bool(true)))).count();
    let check_share = if checks.is_empty() { None }
        else { Some(passed as f64 / checks.len() as f64) };
    let mut factor = 1.0; let mut notes: Vec<String> = Vec::new();
    if let Some(bw) = b.bandwidth_p95 { if bw < 8000.0 {
        let f = 0.55 + 0.45 * (bw / 8000.0); factor *= f;
        notes.push(format!("encoder bandwidth p95 {} Hz cuts into measured 50-8000 Hz range (x{:.2})", py_int(bw), f));
    }}
    if let Some(rate) = b.bitrate_max { if rate <= 96.0 {
        let f = if rate <= 64.0 { 0.85 } else { 0.92 }; factor *= f;
        notes.push(format!("low bitrate {} (x{:.2})", b.bitrate_detail.as_deref().unwrap_or("None"), f));
    }}
    let discard_note = if notes.is_empty() { String::new() }
        else { format!("; {}", notes.join("; ")) };
    let pitch_hz: Option<&[Json]> = melody.get("pitch_hz").and_then(|v| v.as_arr());
    let pitched = pitch_hz.map(|a| a.iter().filter(|v| v.as_f64().is_some()).count());
    let picture_sounding = picture_rows.iter().filter(|row| {
        row.as_arr().map(|a| a.iter().any(|v| v.as_f64().map(|x| x > -139.0).unwrap_or(false))).unwrap_or(false)
    }).count();
    let naming = result.get("naming").unwrap_or(&empty);
    let nf = naming.get("features").unwrap_or(&empty);
    let dc_named = naming.get("name").and_then(|v| v.as_str())
            .map(|n| n.starts_with("DC offset")).unwrap_or(false)
        || (nf.get("dc_share").and_then(|v| v.as_f64()).unwrap_or(0.0) >= 0.99
            && nf.get("dc_offset").and_then(|v| v.as_f64()).unwrap_or(0.0).abs() >= 1e-3);
    let timbre = result.get("timbre").unwrap_or_else(|| texture.get("timbre").unwrap_or(&empty));
    let centroid = timbre.get("median_centroid_hz").and_then(|v| v.as_f64());
    let rolloff = timbre.get("median_rolloff_hz").and_then(|v| v.as_f64());
    let dc_like = (sounding > 0 && !picture_rows.is_empty()
            && picture_sounding == 0 && pitched.unwrap_or(0) == 0)
        || (sounding > 0 && pitched.unwrap_or(0) == 0
            && centroid.map(|c| c <= 150.0).unwrap_or(false)
            && rolloff.map(|r| r <= 250.0).unwrap_or(true)
            && !rms.is_empty()
            && rms.iter().cloned().fold(f64::MIN, f64::max)
                - rms.iter().cloned().fold(f64::MAX, f64::min) < 3.0);
    let is_dc = dc_named || dc_like;
    let antiphase = discards.and_then(|d| d.as_arr())
        .map(|a| a.iter().any(|d| d.get("kind").and_then(|v| v.as_str()) == Some("stereo-cancellation")))
        .unwrap_or(false);
    let direct_unknown = |field: &str| unknown("unknown-discards-direct",
        &format!("{}: discards unknown (decoder reports no encoder bandwidth/bitrate/sharing, FFmpeg fallback shape), so the discard reduction this field claims cannot be computed; UNKNOWN, not unreduced", field));

    // loudness_bands (direct)
    let loudness = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no loudness was measured")
    } else if rms.is_empty() {
        unknown("missing-timeline-rms", "timeline frames carry no rms_db: loudness evidence missing from this result shape")
    } else if unknown_discards {
        direct_unknown("loudness_bands")
    } else if check_share.is_none() {
        unknown("missing-self-checks", "no self-checks present: loudness measurement is unverified in this result shape")
    } else if silent {
        let loudest = rms.iter().cloned().fold(f64::MIN, f64::max);
        entry(0.95 * check_share.unwrap(),
            format!("silence floor measured over {} frames, loudest window {:.1} dB ({:.1} dB below the -60 dB gate); {}/{} self-checks passed; fixed silence-floor confidence, not margin-aware; confidence is in the measured silence/bands, not in musical content{}",
                frames, loudest, -60.0 - loudest, passed, checks.len(), discard_note),
            "silence-measured", 0.95)
    } else if is_dc {
        entry(0.95 * check_share.unwrap() * factor,
            format!("DC/sub-picture-range offset measured (sounding RMS, energy at/below picture low edge, no pitched frames); level/bands are offset evidence, no pitched or musical content claimed; {}/{} self-checks passed{}",
                passed, checks.len(), discard_note),
            "dc-measured", 0.95)
    } else {
        entry(0.95 * check_share.unwrap() * factor,
            format!("direct measurement over {} frames ({} sounding); {}/{} self-checks passed{}",
                frames, sounding, passed, checks.len(), discard_note),
            "loudness-measured", 0.95)
    };
    // tempo (indirect)
    let tempo_bpm = summary.get("estimated_tempo_bpm").and_then(|v| v.as_f64());
    let tempo_window = summary.get("tempo_window_sec").and_then(|v| v.as_arr());
    let support = summary.get("tempo_support_fraction").and_then(|v| v.as_f64())
        .or_else(|| result.get("rhythm").and_then(|r| r.get("tempo_support_fraction")).and_then(|v| v.as_f64()));
    let mut tempo = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no tempo evidence")
    } else if silent || is_dc {
        unknown("no-tempo-evidence", "silence/DC carries no beat: tempo UNKNOWN")
    } else if too_short {
        unknown("too-short", "under one full window: no tempo evidence")
    } else if tempo_bpm.is_none() || tempo_window.map(|w| w.len() != 2).unwrap_or(true) {
        unknown("no-tempo-evidence", "no supporting tempo window; tempo unknown")
    } else if support.is_none() {
        unknown("missing-tempo-support-fraction", "tempo_support_fraction missing from this result shape: coverage alone does not earn tempo confidence")
    } else if duration.map(|d| d == 0.0).unwrap_or(true) {
        unknown("missing-duration", "duration missing: tempo coverage cannot be computed")
    } else {
        let w = tempo_window.unwrap();
        let coverage = ((w[1].as_f64().unwrap_or(0.0) - w[0].as_f64().unwrap_or(0.0))
            / duration.unwrap()).clamp(0.0, 1.0);
        let sup = support.unwrap().clamp(0.0, 1.0);
        entry((coverage * sup).min(0.95),
            format!("supporting window covers {:.0}% of file; tempo support fraction {:.2} of kept inter-onset gaps in the best window within tolerance of the median gap; octave rival not scored",
                coverage * 100.0, sup),
            "tempo-coverage-support", 0.95)
    };
    if unknown_discards { tempo = indirect(tempo); }
    // melody_pitch (indirect)
    let melody_source = melody.get("source").and_then(|v| v.as_arr());
    let mut melody_e = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no melody evidence")
    } else if silent || is_dc {
        unknown("no-pitched-frames", "silence/DC: no pitched frames; melody UNKNOWN")
    } else if pitch_hz.map(|a| a.is_empty()).unwrap_or(true) {
        unknown("missing-melody-pitch", "melody pitch_hz missing from this result shape: pitched share cannot be derived from count keys (semantics differ across shapes)")
    } else if pitched.unwrap_or(0) == 0 {
        unknown("no-pitched-frames", "0 pitched frames: no melody line was measured")
    } else if melody_source.is_none() {
        unknown("missing-melody-source", "melody source missing from this result shape: anchor quality cannot be judged")
    } else {
        let (mut yin, mut ac, mut interp) = (0usize, 0usize, 0usize);
        for (p, src) in pitch_hz.unwrap().iter().zip(melody_source.unwrap()) {
            if p.as_f64().is_none() { continue; }
            match src.as_str() { Some("yin") => yin += 1, Some("ac") => ac += 1,
                Some("interp") => interp += 1, _ => {} }
        }
        let anchored = yin + ac + interp;
        let quality = if anchored > 0 {
            (yin as f64 + 0.75 * ac as f64 + 0.4 * interp as f64) / anchored as f64
        } else { 0.4 };
        let share = pitched.unwrap() as f64 / pitch_hz.unwrap().len() as f64;
        entry(0.95 * (0.6 * quality + 0.4 * share),
            format!("{}/{} frames pitched ({:.0}%); anchors yin {}, autocorrelation {}, interpolated {} of pitched frames",
                pitched.unwrap(), pitch_hz.unwrap().len(), share * 100.0, yin, ac, interp),
            "melody-anchors", 0.95)
    };
    if unknown_discards { melody_e = indirect(melody_e); }
    // sections (indirect)
    let mut sections_e = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no sections to judge")
    } else if silent || is_dc {
        unknown("silent-no-boundary-evidence", "silence/DC: no loudness boundaries to judge; section confidence UNKNOWN")
    } else if too_short {
        unknown("too-short", "under one full window: no section boundaries")
    } else if sections.len() < 2 {
        unknown("single-section-no-boundaries",
            &format!("{} loudness section(s) over {} frames: no boundaries to judge; boundary confidence UNKNOWN", sections.len(), frames))
    } else {
        let mut jumps = Vec::new();
        for section in sections.iter().skip(1) {
            let start = match section.get("start_sec").and_then(|v| v.as_f64()) {
                Some(v) => v, None => continue };
            let index = (0..timeline.len()).min_by(|&a, &bb| {
                let sa = timeline[a].get("start_sec").and_then(|v| v.as_f64())
                    .unwrap_or_else(|| timeline[a].get("end_sec").and_then(|v| v.as_f64()).unwrap_or(0.25) - 0.25);
                let sb = timeline[bb].get("start_sec").and_then(|v| v.as_f64())
                    .unwrap_or_else(|| timeline[bb].get("end_sec").and_then(|v| v.as_f64()).unwrap_or(0.25) - 0.25);
                (sa - start).abs().partial_cmp(&(sb - start).abs()).unwrap()
            }).unwrap_or(0);
            if index > 0 {
                if let (Some(a), Some(bb)) = (
                    timeline[index].get("rms_db").and_then(|v| v.as_f64()),
                    timeline[index - 1].get("rms_db").and_then(|v| v.as_f64())) {
                    jumps.push((a - bb).abs());
                }
            }
        }
        if jumps.is_empty() {
            unknown("missing-boundary-evidence",
                &format!("{} sections but boundary jumps cannot be computed from this timeline shape", sections.len()))
        } else {
            let avg = mean(&jumps);
            let sharpness = (avg / 6.0).min(1.0);
            entry(0.90 * (0.7 + 0.3 * sharpness),
                format!("loudness-only labels, {} sections, boundary jump avg {:.1} dB; musical structure not claimed", sections.len(), avg),
                "sections-boundary-sharpness", 0.90)
        }
    };
    if unknown_discards { sections_e = indirect(sections_e); }
    // separation (direct)
    let overall_harmonic = result.get("separation")
        .and_then(|v| v.get("overall_harmonic_fraction")).and_then(|v| v.as_f64())
        .or_else(|| texture.get("overall_harmonic_fraction").and_then(|v| v.as_f64()))
        .or_else(|| texture.get("separation")
            .and_then(|v| v.get("overall_harmonic_fraction")).and_then(|v| v.as_f64()));
    let separation = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no separation evidence")
    } else if unknown_discards {
        direct_unknown("separation_timbre_peakiness")
    } else if silent || is_dc || sounding == 0 {
        unknown("no-sounding-windows", "no sounding windows: harmonic fraction is absent on silence/DC; separation UNKNOWN")
    } else if overall_harmonic.is_none() {
        unknown("missing-separation-evidence", "overall_harmonic_fraction missing from this result shape: separation evidence absent")
    } else {
        let share = if !picture_rows.is_empty() {
            picture_sounding as f64 / picture_rows.len() as f64
        } else { sounding as f64 / rms.len().max(1) as f64 };
        entry(0.86 * (0.7 + 0.3 * share),
            format!("measured on 64-bin picture 50-8000 Hz, mono; sounding picture share {:.0}%; cap 0.86 until recalibration earns more", share * 100.0),
            "separation-picture", 0.86)
    };
    // picture (direct)
    let picture = if frames == 0 || picture_rows.is_empty() {
        unknown(if frames == 0 { "no-timeline-frames" } else { "no-picture-windows" },
            "no picture windows: the 64-bin picture was not measured in this result shape")
    } else if unknown_discards {
        direct_unknown("picture")
    } else if silent {
        entry(0.95 * factor,
            format!("silence picture measured over {} windows at the -140 dB floor; confidence is in the measured silence picture, not in musical content; 64 bins, mono 16 kHz, no phase/stereo/above-8k{}", picture_rows.len(), discard_note),
            "silence-picture-measured", 0.95)
    } else if is_dc {
        entry(0.95 * factor,
            format!("DC/sub-picture-range offset: picture energy concentrated at the low edge while RMS sounds; basis names DC, no spectral content claimed beyond offset; 64 bins, mono 16 kHz{}", discard_note),
            "dc-picture-measured", 0.95)
    } else {
        let share = picture_sounding as f64 / picture_rows.len() as f64;
        entry(0.95 * factor * (0.85 + 0.15 * share),
            format!("64 bins, mono 16 kHz, no phase/stereo/above-8k; sounding picture share {:.0}%{}", share * 100.0, discard_note),
            "picture-measured", 0.95)
    };
    // stereo_space (direct)
    let stereo_windows: &[Json] = result.get("stereo").and_then(|v| v.get("windows"))
        .and_then(|v| v.as_arr()).unwrap_or(&[]);
    let stats: Vec<&Json> = stereo_windows.iter().filter(|w|
        w.get("correlation").and_then(|v| v.as_f64()).is_some()
        && w.get("width_side_share").and_then(|v| v.as_f64()).is_some()
        && w.get("balance").and_then(|v| v.as_f64()).is_some()).collect();
    let dual_mono = !stats.is_empty() && stats.iter().all(|w|
        w.get("correlation").unwrap().as_f64().unwrap() >= 0.999
        && w.get("width_side_share").unwrap().as_f64().unwrap() <= 0.001
        && w.get("balance").unwrap().as_f64().unwrap().abs() <= 0.01);
    let one_channel = !stats.is_empty() && stats.iter().all(|w|
        w.get("balance").unwrap().as_f64().unwrap().abs() >= 0.99);
    let stereo = if frames == 0 {
        unknown("no-timeline-frames", "no timeline frames: no stereo evidence")
    } else if unknown_discards {
        direct_unknown("stereo_space")
    } else if b.channels.is_none() {
        unknown("channels-missing", "channel count missing from decoder report: stereo evidence absent, not measured absence of sharing")
    } else if b.channels.map(|c| c < 2.0).unwrap_or(false) {
        unknown("mono-no-stereo-evidence", "source is mono; no stereo placement exists to measure (abstention, not zero confidence)")
    } else if sounding == 0 && !antiphase {
        unknown("silent-no-sounding-stereo", "no sounding stereo evidence (silent/near-silent stereo): stereo_space UNKNOWN, no silent floor")
    } else if dual_mono {
        unknown("dual-mono-no-stereo-evidence", "every stereo window is dual-mono (correlation ~1, width ~0, balance ~0): no stereo evidence")
    } else if one_channel {
        unknown("one-channel-silent-no-stereo-evidence", "every stereo window has one silent channel (|balance| ~1): no stereo evidence")
    } else if b.ms_share.is_some() || b.intensity_share.is_some() {
        // Claim: decoded placement represents source placement.
        // Evidence factor from sounding share; class cap from
        // discard evidence (Python parity, stereo plan 2026-12-17).
        let sounding_share = if rms.is_empty() { 0.0 }
            else { sounding as f64 / rms.len() as f64 };
        let ef = 0.85 + 0.15 * sounding_share;
        let ms = b.ms_share.unwrap_or(0.0); let inten = b.intensity_share.unwrap_or(0.0);
        entry(0.65 * (1.0 - 0.5 * ms - 0.5 * inten) * ef,
            format!("encoder shared stereo: {:.0}% mid/side, {:.0}% intensity frames; sounding share {:.0}% of timeline frames; formula cap 0.65, shared class uncalibrated (no encoder ground truth for placement loss)", ms * 100.0, inten * 100.0, sounding_share * 100.0),
            "stereo-shared", 0.65)
    } else if b.lossless {
        let sounding_share = if rms.is_empty() { 0.0 }
            else { sounding as f64 / rms.len() as f64 };
        let ef = 0.85 + 0.15 * sounding_share;
        // Cap 0.88 fitted on fit half only (stereo plan sec. 4).
        entry(0.88 * ef,
            format!("lossless stereo: decoded channels sample-identical to source, placement (balance/correlation/width) is a deterministic measured transform; sounding share {:.0}% of timeline frames; formula cap 0.88 fitted on fit half of stereo calibration plan; core picture mono is a separate bound", sounding_share * 100.0),
            "stereo-lossless", 0.88)
    } else if discards.and_then(|d| d.as_arr()).map(|a| a.iter().any(|d|
            d.get("kind").and_then(|v| v.as_str()) == Some("aac-tools"))).unwrap_or(false) {
        let sounding_share = if rms.is_empty() { 0.0 }
            else { sounding as f64 / rms.len() as f64 };
        let ef = 0.85 + 0.15 * sounding_share;
        let aac = discards.and_then(|d| d.as_arr()).unwrap().iter()
            .find(|d| d.get("kind").and_then(|v| v.as_str()) == Some("aac-tools")).unwrap();
        let ms_bands = aac.get("ms_bands").and_then(|v| v.as_f64()).unwrap_or(0.0);
        let inten_bands = aac.get("intensity_bands").and_then(|v| v.as_f64()).unwrap_or(0.0);
        let sharing = ms_bands != 0.0 || inten_bands != 0.0;
        entry(0.65 * (if sharing { 0.75 } else { 1.0 }) * ef,
            format!("AAC tools counted {} M/S bands, {} intensity bands; sounding share {:.0}% of timeline frames; formula cap 0.65, AAC class uncalibrated (no encoder ground truth for placement loss)", py_int(ms_bands), py_int(inten_bands), sounding_share * 100.0),
            "stereo-aac-tools", 0.65)
    } else if b.decoder.as_deref() == Some("tinytunes-mp3") {
        let sounding_share = if rms.is_empty() { 0.0 }
            else { sounding as f64 / rms.len() as f64 };
        let ef = 0.85 + 0.15 * sounding_share;
        entry(0.65 * ef,
            format!("owned MP3 decoder counted no joint-stereo frames; sounding share {:.0}% of timeline frames; formula cap 0.65, lossy no-joint class uncalibrated (quantization placement loss not measured)", sounding_share * 100.0),
            "stereo-no-joint-counted", 0.65)
    } else {
        unknown("stereo-sharing-unknown", "no joint-stereo discard entry and no decoder evidence proving coding mode: absence of an entry is not measured absence of sharing")
    };
    let mut fields: Vec<(String, Json)> = vec![
        ("loudness_bands".into(), loudness),
        ("tempo".into(), tempo),
        ("melody_pitch".into(), melody_e),
        ("sections".into(), sections_e),
        ("separation_timbre_peakiness".into(), separation),
        ("picture".into(), picture),
        ("stereo_space".into(), stereo),
    ];
    if antiphase && frames > 0 {
        for (name, value) in fields.iter_mut() {
            if name != "stereo_space" {
                *value = unknown("antiphase-mono-unknown",
                    "antiphase stereo cancels in mono decode: mono hearing of this field is UNKNOWN, not silence");
            }
        }
    }
    Ok(Json::Obj(fields))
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
    fn naming_edge_shift_margin_law_parity() {
        // Hand-computed Python parity at fitted edge shift:
        // scaled(edge+delta, min(cap+delta,0.95), margin),
        // delta in [0,0.05] fitted on fit half only.
        let base = NamingFeatures {
            bass: 0.85, mid: 0.1, treble: 0.05,
            centroid_hz: Some(200.0), flatness: Some(0.1),
            partial_frac: 0.98, residual_frac: 0.02,
            env_cv: 0.1, onset_rate: 0.0, crest: 1.4,
            quiet_fraction: 0.0, bed_level_db: -20.0,
            pitch_median_hz: Some(600.0), pitch_confidence: 0.7,
            rms_db: -20.0, peak_db: -10.0, dc_offset: 0.0,
            dc_share: 0.0, ultrasonic_share: 0.0,
            above_core_share: 0.0, duration_sec: 6.0,
        };
        let conf = |f: &NamingFeatures| {
            let named = name_from_features(f);
            (named.get("name").and_then(|v| v.as_str())
                 .unwrap().to_string(),
             named.get("confidence").unwrap()
                 .get("confidence").unwrap().as_f64().unwrap(),
             named.get("confidence").unwrap()
                 .get("basis").unwrap().as_str().unwrap()
                 .to_string())
        };
        // Dense bass decisive: cap 0.75+delta.
        let (name, value, basis) = conf(&base);
        assert_eq!(name, "dense bass-heavy sound");
        assert_eq!(value, 0.80);
        assert!(basis.contains("edge shift +0.05"), "{}", basis);
        assert!(basis.contains("fitted on fit half"), "{}", basis);
        // Tonal layered decisive: cap 0.80+delta.
        let mut f = NamingFeatures { bass: 0.1, ..base };
        f.partial_frac = 0.98;
        let (name, value, _basis) = conf(&f);
        assert_eq!(name, "tonal layered sound with rhythmic layer");
        assert_eq!(value, 0.85);
        // Voice-like decisive: cap stays 0.95.
        f.pitch_confidence = 1.0;
        f.pitch_median_hz = Some(60.0);
        f.partial_frac = 1.0;
        let (name, value, _basis) = conf(&f);
        assert_eq!(name, "sustained pitched source, voice-like");
        assert_eq!(value, 0.95);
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
        // Empty shape: every field null/unknown, no floors.
        let result = parse_json(r#"{"source":{"duration_sec":60,"decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}},"summary":{"estimated_tempo_bpm":120,"tempo_window_sec":[0,60]},"melody":{"yin_frames":10,"ac_only_frames":0,"interp_frames":0},"timeline":[],"sections":[],"self_check":{"checks":[{"passed":true}]}}"#).unwrap();
        let c = confidence_json(&result).unwrap();
        for field in ["loudness_bands","tempo","melody_pitch","sections","separation_timbre_peakiness","picture","stereo_space"] {
            let e = c.get(field).unwrap();
            assert!(e.get("confidence").unwrap().is_null(), "{}", field);
            assert_eq!(e.get("level").unwrap().as_str(), Some("unknown"), "{}", field);
            assert_eq!(e.get("proof_state").unwrap().as_str(), Some("unknown"), "{}", field);
        }
        // Silent lossless stereo: loudness/picture numeric silence
        // basis, stereo UNKNOWN (no 0.65 silent floor).
        let silent = parse_json(r#"{"source":{"duration_sec":1,"decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}},"summary":{},"melody":{"pitch_hz":[null,null],"source":[null,null]},"timeline":[{"start_sec":0,"end_sec":0.25,"rms_db":-120},{"start_sec":0.25,"end_sec":0.5,"rms_db":-120}],"sections":[{"start_sec":0}],"picture":{"windows_db":[[-140,-140],[-140,-140]]},"self_check":{"checks":[{"passed":true},{"passed":true}]}}"#).unwrap();
        let c = confidence_json(&silent).unwrap();
        assert_eq!(c.get("loudness_bands").unwrap().get("confidence").unwrap().as_f64(), Some(0.95));
        assert_eq!(c.get("loudness_bands").unwrap().get("basis_token").unwrap().as_str(), Some("silence-measured"));
        assert!(c.get("stereo_space").unwrap().get("confidence").unwrap().is_null());
        assert!(c.get("tempo").unwrap().get("confidence").unwrap().is_null());
    }
    #[test]
    fn stereo_confidence_classes_parity() {
        // Hand-computed Python-parity values:
        // value = class_cap * sharing * (0.85+0.15*sounding_share).
        let shape = |source: &str, rms: &str| parse_json(&format!(
            r#"{{"source":{{"duration_sec":10,{}}},"summary":{{}},"melody":{{"pitch_hz":[440],"source":["yin"]}},"timeline":[{{"start_sec":0,"end_sec":0.25,"rms_db":{}}},{{"start_sec":0.25,"end_sec":0.5,"rms_db":-10}}],"sections":[{{"start_sec":0}}],"picture":{{"windows_db":[[-20,-30]]}},"separation":{{"overall_harmonic_fraction":0.9}},"self_check":{{"checks":[{{"passed":true}}]}}}}"#,
            source, rms)).unwrap();
        let lossless = shape(r#""decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}"#, "-20");
        let e = confidence_json(&lossless).unwrap();
        let e = e.get("stereo_space").unwrap();
        assert_eq!(e.get("confidence").unwrap().as_f64(), Some(0.88));
        assert_eq!(e.get("basis_token").unwrap().as_str(), Some("stereo-lossless"));
        // Half sounding: 0.88 * 0.925 = 0.814 -> 0.81.
        let half = shape(r#""decoder":"tinytunes-wav","discards":[],"decoder_report":{"decoder":"tinytunes-wav","channels":2,"discards":[]}"#, "-120");
        let e = confidence_json(&half).unwrap();
        assert_eq!(e.get("stereo_space").unwrap().get("confidence").unwrap().as_f64(), Some(0.81));
        // Shared: 0.65*(1-0.2-0.05)=0.4875 -> 0.49.
        let shared = shape(r#""decoder":"tinytunes-mp3","discards":[{"kind":"joint-stereo","joint_frame_share":0.5,"ms_frame_share":0.4,"intensity_frame_share":0.1}],"decoder_report":{"decoder":"tinytunes-mp3","channels":2}"#, "-20");
        let e = confidence_json(&shared).unwrap();
        let e = e.get("stereo_space").unwrap();
        assert_eq!(e.get("confidence").unwrap().as_f64(), Some(0.49));
        assert!(e.get("basis").unwrap().as_str().unwrap().contains("shared class uncalibrated"));
        // AAC sharing: 0.65*0.75=0.4875 -> 0.49 (branch parity).
        let aac = shape(r#""decoder":"tinytunes-aac","discards":[{"kind":"aac-tools","ms_bands":12,"intensity_bands":3}],"decoder_report":{"decoder":"tinytunes-aac","channels":2}"#, "-20");
        let e = confidence_json(&aac).unwrap();
        let e = e.get("stereo_space").unwrap();
        assert_eq!(e.get("confidence").unwrap().as_f64(), Some(0.49));
        assert_eq!(e.get("basis_token").unwrap().as_str(), Some("stereo-aac-tools"));
        // MP3 no-joint counted: 0.65.
        let no_joint = shape(r#""decoder":"tinytunes-mp3","discards":[],"decoder_report":{"decoder":"tinytunes-mp3","channels":2}"#, "-20");
        let e = confidence_json(&no_joint).unwrap();
        assert_eq!(e.get("stereo_space").unwrap().get("confidence").unwrap().as_f64(), Some(0.65));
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
