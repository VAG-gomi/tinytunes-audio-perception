//! TinyTunes Rust core, steps 1-5 of Rust+TypeScript hybrid.
//! Port of Python ministries/core.py, bands.py, picture.py,
//! melody.py, rhythm.py, texture.py, structure.py, peakiness.py.
//! Python remains reference oracle; behaviour recorded and
//! replayed (rust-anything method). Std only, no crates.

pub mod step4;
pub mod dec_wav_flac;
pub mod dec_mp3;
pub mod dec_aac;
pub mod step6;

pub const SAMPLE_RATE: u32 = 16_000;
pub const WINDOW_SECONDS: f64 = 0.25;
pub const SCHEMA_VERSION: &str = "tinytunes.audio-perception/v1";

pub const BASS_CUTOFF_HZ: f64 = 250.0;
pub const TREBLE_CUTOFF_HZ: f64 = 2000.0;
const BUTTERWORTH_Q: [f64; 2] = [0.541196100146, 1.306562964876];

fn biquad(kind_lowpass: bool, frequency: f64, q: f64) -> [f64; 5] {
    let w0 = 2.0 * std::f64::consts::PI * frequency / SAMPLE_RATE as f64;
    let cos_w0 = w0.cos();
    let alpha = w0.sin() / (2.0 * q);
    let (b0, b1, b2) = if kind_lowpass {
        ((1.0 - cos_w0) / 2.0, 1.0 - cos_w0, (1.0 - cos_w0) / 2.0)
    } else {
        ((1.0 + cos_w0) / 2.0, -(1.0 + cos_w0), (1.0 + cos_w0) / 2.0)
    };
    let a0 = 1.0 + alpha;
    [b0 / a0, b1 / a0, b2 / a0, -2.0 * cos_w0 / a0, (1.0 - alpha) / a0]
}

fn band_coefficients() -> [[f64; 5]; 4] {
    [
        biquad(true, BASS_CUTOFF_HZ, BUTTERWORTH_Q[0]),
        biquad(true, BASS_CUTOFF_HZ, BUTTERWORTH_Q[1]),
        biquad(false, TREBLE_CUTOFF_HZ, BUTTERWORTH_Q[0]),
        biquad(false, TREBLE_CUTOFF_HZ, BUTTERWORTH_Q[1]),
    ]
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Bands {
    pub bass: f64,
    pub mid: f64,
    pub treble: f64,
}

pub struct BandFilters {
    state: [f64; 16],
    coeffs: [[f64; 5]; 4],
}

impl Default for BandFilters {
    fn default() -> Self {
        Self::new()
    }
}

impl BandFilters {
    pub fn new() -> Self {
        Self { state: [0.0; 16], coeffs: band_coefficients() }
    }

    /// Returns (bands, sum_sq, sub_rms[8]), same contract as Python.
    pub fn process_window(&mut self, samples: &[f64]) -> (Bands, f64, [f64; 8]) {
        let c = self.coeffs;
        let s = self.state;
        let (mut lx1_1, mut lx2_1, mut ly1_1, mut ly2_1) = (s[0], s[1], s[2], s[3]);
        let (mut lx1_2, mut lx2_2, mut ly1_2, mut ly2_2) = (s[4], s[5], s[6], s[7]);
        let (mut hx1_1, mut hx2_1, mut hy1_1, mut hy2_1) = (s[8], s[9], s[10], s[11]);
        let (mut hx1_2, mut hx2_2, mut hy1_2, mut hy2_2) = (s[12], s[13], s[14], s[15]);
        let mut bass_energy = 0.0;
        let mut treble_energy = 0.0;
        let mut sum_sq = 0.0;
        let sub_size = (samples.len() / 8).max(1);
        let mut sub_bounds: Vec<f64> = Vec::new();
        let mut sub_count = 0usize;
        for &x in samples {
            sum_sq += x * x;
            sub_count += 1;
            if sub_count >= sub_size {
                if sub_bounds.len() < 7 {
                    sub_bounds.push(sum_sq);
                }
                sub_count = 0;
            }
            let y1 = c[0][0] * x + c[0][1] * lx1_1 + c[0][2] * lx2_1
                - c[0][3] * ly1_1 - c[0][4] * ly2_1;
            lx2_1 = lx1_1; lx1_1 = x; ly2_1 = ly1_1; ly1_1 = y1;
            let y2 = c[1][0] * y1 + c[1][1] * lx1_2 + c[1][2] * lx2_2
                - c[1][3] * ly1_2 - c[1][4] * ly2_2;
            lx2_2 = lx1_2; lx1_2 = y1; ly2_2 = ly1_2; ly1_2 = y2;
            bass_energy += y2 * y2;
            let y1 = c[2][0] * x + c[2][1] * hx1_1 + c[2][2] * hx2_1
                - c[2][3] * hy1_1 - c[2][4] * hy2_1;
            hx2_1 = hx1_1; hx1_1 = x; hy2_1 = hy1_1; hy1_1 = y1;
            let y2 = c[3][0] * y1 + c[3][1] * hx1_2 + c[3][2] * hx2_2
                - c[3][3] * hy1_2 - c[3][4] * hy2_2;
            hx2_2 = hx1_2; hx1_2 = y1; hy2_2 = hy1_2; hy1_2 = y2;
            treble_energy += y2 * y2;
        }
        self.state = [
            lx1_1, lx2_1, ly1_1, ly2_1, lx1_2, lx2_2, ly1_2, ly2_2,
            hx1_1, hx2_1, hy1_1, hy2_1, hx1_2, hx2_2, hy1_2, hy2_2,
        ];
        let mut sub_sq: Vec<f64> = Vec::new();
        let mut previous = 0.0;
        for bound in &sub_bounds {
            sub_sq.push(bound - previous);
            previous = *bound;
        }
        sub_sq.push(sum_sq - previous);
        let mut sub_counts: Vec<usize> = vec![sub_size; sub_bounds.len()];
        sub_counts.push(samples.len() - sub_bounds.len() * sub_size);
        while sub_sq.len() < 8 {
            sub_sq.push(0.0);
            sub_counts.push(0);
        }
        let mut sub_rms = [0.0f64; 8];
        for i in 0..8 {
            sub_rms[i] = if sub_counts[i] > 0 {
                (sub_sq[i] / sub_counts[i] as f64).sqrt()
            } else {
                0.0
            };
        }
        let zero = Bands { bass: 0.0, mid: 0.0, treble: 0.0 };
        if sum_sq == 0.0 || samples.is_empty() {
            return (zero, sum_sq, sub_rms);
        }
        let rms_db = 20.0 * (sum_sq / samples.len() as f64).sqrt().log10();
        if rms_db <= -60.0 {
            return (zero, sum_sq, sub_rms);
        }
        let mid_energy = (sum_sq - bass_energy - treble_energy).max(0.0);
        let round4 = |v: f64| (v * 10000.0).round() / 10000.0;
        (
            Bands {
                bass: round4(bass_energy / sum_sq).min(1.0),
                mid: round4(mid_energy / sum_sq).min(1.0),
                treble: round4(treble_energy / sum_sq).min(1.0),
            },
            sum_sq,
            sub_rms,
        )
    }
}

pub const PICTURE_BINS: usize = 64;
pub const PICTURE_LOW_HZ: f64 = 50.0;
pub const PICTURE_HIGH_HZ: f64 = 8000.0;
pub const PICTURE_DB_FLOOR: f64 = -120.0;

pub fn picture_frequencies() -> Vec<f64> {
    let ratio = (PICTURE_HIGH_HZ / PICTURE_LOW_HZ).powf(1.0 / (PICTURE_BINS - 1) as f64);
    (0..PICTURE_BINS).map(|i| PICTURE_LOW_HZ * ratio.powi(i as i32)).collect()
}

pub fn picture_coefficients(frequencies: &[f64]) -> Vec<f64> {
    frequencies
        .iter()
        .map(|f| 2.0 * (2.0 * std::f64::consts::PI * f / SAMPLE_RATE as f64).cos())
        .collect()
}

pub fn picture_row(samples: &[f64], coeffs: &[f64]) -> Vec<f64> {
    let half = samples.len() as f64 / 2.0;
    coeffs
        .iter()
        .map(|&coeff| {
            let (mut s1, mut s2) = (0.0f64, 0.0f64);
            for &x in samples {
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
            ((db.max(PICTURE_DB_FLOOR)) * 10.0).round() / 10.0
        })
        .collect()
}

// ---------------------------------------------------------------------
// Melody ministry (port of ministries/melody.py): lattice-candidate
// Viterbi line-following per 50 ms frame (fixes job 3, v0.28.1.0).
// Stage A estimator: CMND cumulative mean from lag 1, r-parabolic
// YIN refinement, boundary AC peak rejected, 0.1-semitone grid with
// lambda_step 0.1 (effective 1.0/semitone). Stage B: top-2 lattice
// candidates (score, hz), centre-aligned 4096 frame, 50-880 Hz,
// harmonic suppression; YIN/AC fallback only with no candidate.
// Semantics: line-following, not dominant pitch; contested marks
// rival-line frames (polyphony unknown marking).
// ---------------------------------------------------------------------

pub const MELODY_FRAME_SEC: f64 = 0.05;
pub const MELODY_DECIMATE: usize = 4;
pub const MELODY_RATE: f64 = (SAMPLE_RATE / MELODY_DECIMATE as u32) as f64; // 4000 Hz
pub const MELODY_FMIN_HZ: f64 = 50.0;
pub const MELODY_FMAX_HZ: f64 = 800.0;
pub const MELODY_YIN_THRESHOLD: f64 = 0.1;
pub const MELODY_SILENCE_DB: f64 = -60.0;
pub const MELODY_W_YIN: f64 = 1.0;
pub const MELODY_W_AC: f64 = 0.3;
pub const MELODY_TRANSITION_LAMBDA: f64 = 0.1;
pub const MELODY_OBS_CAP: f64 = 25.0;
pub const MELODY_STATE_MIN: f64 = -40.0;
pub const MELODY_STATE_MAX: f64 = 12.0;
pub const MELODY_STATE_STEP: f64 = 0.1;
pub const MELODY_LATTICE_FRAME: usize = 4096;
pub const MELODY_LATTICE_FMIN_HZ: f64 = 50.0;
pub const MELODY_LATTICE_FMAX_HZ: f64 = 880.0;
pub const MELODY_CANDIDATE_SCORE_W: f64 = 1.5;
pub const MELODY_CANDIDATE_DIST_W: f64 = 0.7;
pub const MELODY_CONTESTED_RATIO: f64 = 0.5;
pub const MELODY_CONTESTED_CENTS: f64 = 200.0;

fn parabolic_peak(y0: f64, y1: f64, y2: f64) -> f64 {
    let denom = y0 - 2.0 * y1 + y2;
    if denom == 0.0 {
        return 0.0;
    }
    let shift = 0.5 * (y0 - y2) / denom;
    shift.max(-0.5).min(0.5)
}

/// Pitch of one frame: (YIN Hz or None, autocorrelation Hz or None).
/// Port of melody.py `_pitch_window` stage A.
pub fn pitch_window(samples: &[f64], rms_db: f64) -> (Option<f64>, Option<f64>) {
    if rms_db <= MELODY_SILENCE_DB {
        return (None, None);
    }
    let n = samples.len();
    let m = n / MELODY_DECIMATE;
    if m < 100 {
        return (None, None);
    }
    let mut dec: Vec<f64> = Vec::with_capacity(m);
    let mut acc = 0.0;
    for i in 0..m * MELODY_DECIMATE {
        acc += samples[i];
        if (i + 1) % MELODY_DECIMATE == 0 {
            dec.push(acc / MELODY_DECIMATE as f64);
            acc = 0.0;
        }
    }
    let l = dec.len();
    for (i, v) in dec.iter_mut().enumerate() {
        *v *= 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (l - 1) as f64).cos();
    }
    let mut prefix = vec![0.0f64; l + 1];
    for (i, v) in dec.iter().enumerate() {
        prefix[i + 1] = prefix[i] + v * v;
    }
    let total_e = prefix[l];
    if total_e <= 0.0 {
        return (None, None);
    }
    let lag_lo = ((MELODY_RATE / MELODY_FMAX_HZ) as usize).max(1);
    let lag_hi = (MELODY_RATE / MELODY_FMIN_HZ) as usize;
    let mut r_all = vec![0.0f64; lag_hi + 2];
    for tau in 1..=lag_hi {
        let mut s = 0.0;
        for t in 0..l - tau {
            s += dec[t] * dec[t + tau];
        }
        r_all[tau] = s;
    }
    let lags: Vec<usize> = (lag_lo..=lag_hi).collect();
    let r: Vec<f64> = lags.iter().map(|&tau| r_all[tau]).collect();
    if r.is_empty() || r.iter().cloned().fold(f64::NEG_INFINITY, f64::max) <= 0.0 {
        return (None, None);
    }
    // Autocorrelation pitch; boundary maximum rejected.
    let mut best_i = 0usize;
    for i in 1..r.len() {
        if r[i] > r[best_i] {
            best_i = i;
        }
    }
    let mut ac_hz: Option<f64> = None;
    if best_i > 0 && best_i < r.len() - 1 {
        let shift = parabolic_peak(r[best_i - 1], r[best_i], r[best_i + 1]);
        let lag = lags[best_i] as f64 + shift;
        if lag > 0.0 {
            ac_hz = Some(MELODY_RATE / lag);
        }
    }
    if let Some(f) = ac_hz {
        if !(MELODY_FMIN_HZ <= f && f <= MELODY_FMAX_HZ * 1.25) {
            ac_hz = None;
        }
    }
    // YIN: CMND cumulative mean from lag 1; dip refined on r.
    let mut dn_all = vec![1.0f64; lag_hi + 2];
    let mut run_sum = 0.0;
    for tau in 1..=lag_hi {
        let e = prefix[l - tau];
        let ep = total_e - prefix[tau];
        let mut d = e + ep - 2.0 * r_all[tau];
        if d < 0.0 {
            d = 0.0;
        }
        run_sum += d;
        let mean = run_sum / tau as f64;
        dn_all[tau] = if mean > 0.0 { d / mean } else { 1.0 };
    }
    let mut yin_hz: Option<f64> = None;
    for &tau in &lags {
        if dn_all[tau] < MELODY_YIN_THRESHOLD {
            let mut j = tau;
            while j + 1 <= lag_hi && dn_all[j + 1] < dn_all[j] {
                j += 1;
            }
            let lag = if j > lag_lo && j < lag_hi {
                j as f64 + parabolic_peak(r_all[j - 1], r_all[j], r_all[j + 1])
            } else {
                j as f64
            };
            if lag > 0.0 {
                let f = MELODY_RATE / lag;
                if MELODY_FMIN_HZ <= f && f <= MELODY_FMAX_HZ * 1.25 {
                    yin_hz = Some(f);
                }
            }
            break;
        }
    }
    (yin_hz, ac_hz)
}

/// Top-2 lattice candidates (score, hz) for one centred 4096 frame.
/// Port of melody.py `_lattice_candidates`.
pub fn lattice_candidates(frame_samples: &[f64]) -> Vec<(f64, f64)> {
    assert_eq!(frame_samples.len(), MELODY_LATTICE_FRAME);
    let window: Vec<f64> = (0..MELODY_LATTICE_FRAME)
        .map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64
            / (MELODY_LATTICE_FRAME - 1) as f64).cos())
        .collect();
    let peaks = crate::step4::mono_peaks(frame_samples, &[0], &window)
        .into_iter().next().unwrap_or_default();
    let mut scored: Vec<(f64, f64)> = peaks.iter()
        .filter(|&&(f, _, _)| (MELODY_LATTICE_FMIN_HZ..=MELODY_LATTICE_FMAX_HZ).contains(&f))
        .map(|&(f, _, _)| (crate::step4::lattice_score(&peaks, f), f))
        .collect();
    // Python sorted(..., reverse=True) on (score, f0) tuples.
    scored.sort_by(|a, b| b.partial_cmp(a).unwrap());
    let mut selected: Vec<(f64, f64)> = Vec::new();
    for (score, f0) in scored {
        if score <= 0.0 {
            continue;
        }
        let mut skip = false;
        for &(sel_score, sel_f0) in &selected {
            if (f0 / sel_f0).log2().abs() < 0.08 {
                skip = true;
                break;
            }
            let harmonic_dist = (f0 / (2.0 * sel_f0)).log2().abs()
                .min((f0 / (3.0 * sel_f0)).log2().abs());
            if harmonic_dist < 0.03 && score >= 0.5 * sel_score {
                skip = true;
                break;
            }
        }
        if !skip {
            selected.push((score, f0));
        }
        if selected.len() == 2 {
            break;
        }
    }
    selected
}

pub fn contested(candidates: &[(f64, f64)]) -> bool {
    if candidates.len() < 2 {
        return false;
    }
    let (s1, f1) = candidates[0];
    let (s2, f2) = candidates[1];
    s1 > 0.0 && s2 >= MELODY_CONTESTED_RATIO * s1
        && (1200.0 * (f2 / f1).log2()).abs() > MELODY_CONTESTED_CENTS
}

fn melody_states() -> Vec<f64> {
    let mut states = Vec::new();
    let mut v = MELODY_STATE_MIN;
    while v <= MELODY_STATE_MAX + 1e-9 {
        states.push((v * 100.0).round() / 100.0);
        v += MELODY_STATE_STEP;
    }
    states
}

fn distance_transform_min(d: &[f64], lam: f64) -> (Vec<f64>, Vec<usize>) {
    let n = d.len();
    let mut out = d.to_vec();
    let mut arg: Vec<usize> = (0..n).collect();
    for j in 1..n {
        if out[j - 1] + lam < out[j] {
            out[j] = out[j - 1] + lam;
            arg[j] = arg[j - 1];
        }
    }
    for j in (0..n.saturating_sub(1)).rev() {
        if out[j + 1] + lam < out[j] {
            out[j] = out[j + 1] + lam;
            arg[j] = arg[j + 1];
        }
    }
    (out, arg)
}

/// Viterbi line-following tracker; port of melody.py `_track_melody`.
/// Returns (pitch_hz, source yin/ac/interp, contested) per frame.
pub fn track_melody(
    yin_hz: &[Option<f64>],
    ac_hz: &[Option<f64>],
    candidates: &[Vec<(f64, f64)>],
) -> (Vec<f64>, Vec<&'static str>, Vec<bool>) {
    let states = melody_states();
    let n_states = states.len();
    let n = yin_hz.len();
    if n == 0 {
        return (Vec::new(), Vec::new(), Vec::new());
    }
    let obs_cost = |t: usize| -> Vec<f64> {
        let cand: &[(f64, f64)] = if t < candidates.len() { &candidates[t] } else { &[] };
        if !cand.is_empty() {
            let max_score = cand.iter().map(|c| c.0).fold(f64::NEG_INFINITY, f64::max);
            let terms: Vec<(f64, f64)> = cand.iter().map(|&(score, f)| {
                (MELODY_CANDIDATE_SCORE_W * (1.0 - score / max_score),
                 12.0 * (f / 440.0).log2())
            }).collect();
            return states.iter().map(|s| {
                terms.iter().map(|&(penalty, target)| {
                    penalty + MELODY_CANDIDATE_DIST_W
                        * (s - target).powi(2).min(MELODY_OBS_CAP)
                }).fold(f64::INFINITY, f64::min)
            }).collect();
        }
        let (target, w) = if let Some(y) = yin_hz[t] {
            (12.0 * (y / 440.0).log2(), MELODY_W_YIN)
        } else if let Some(a) = ac_hz[t] {
            (12.0 * (a / 440.0).log2(), MELODY_W_AC)
        } else {
            return vec![0.0; n_states];
        };
        states.iter().map(|s| w * (s - target).powi(2).min(MELODY_OBS_CAP)).collect()
    };
    let mut delta = obs_cost(0);
    let mut back: Vec<Vec<usize>> = Vec::new();
    for t in 1..n {
        let (best, arg) = distance_transform_min(&delta, MELODY_TRANSITION_LAMBDA);
        let obs = obs_cost(t);
        delta = (0..n_states).map(|j| obs[j] + best[j]).collect();
        back.push(arg);
    }
    let mut path = vec![0usize; n];
    let mut last = 0usize;
    for j in 1..n_states {
        if delta[j] < delta[last] {
            last = j;
        }
    }
    path[n - 1] = last;
    for t in (1..n).rev() {
        path[t - 1] = back[t - 1][path[t]];
    }
    let pitch_hz: Vec<f64> = path.iter()
        .map(|&p| 440.0 * 2.0f64.powf(states[p] / 12.0)).collect();
    let source: Vec<&'static str> = (0..n).map(|t| {
        if yin_hz[t].is_some() { "yin" }
        else if ac_hz[t].is_some() { "ac" }
        else { "interp" }
    }).collect();
    let contested_flags: Vec<bool> = (0..n).map(|t| {
        if t < candidates.len() { contested(&candidates[t]) } else { false }
    }).collect();
    (pitch_hz, source, contested_flags)
}

/// Streaming melody observations; port of melody.py MelodyFramer.
/// Centre-aligned lattice frames queued until context arrives;
/// finish() flushes with zero padding. Rolling 12000-sample tail.
#[derive(Default)]
pub struct MelodyFramer {
    pending: Option<Vec<f64>>,
    yin: Vec<Option<f64>>,
    ac: Vec<Option<f64>>,
    candidates: Vec<Vec<(f64, f64)>>,
    buffer: Vec<f64>,
    buffer_base: i64,
    received: i64,
    window_start: i64,
    queue: Vec<(i64, bool)>,
}

impl MelodyFramer {
    pub fn new() -> Self {
        Self::default()
    }

    fn pitch_frame(&mut self, seg: &[f64], start: i64) {
        let seg_sq: f64 = seg.iter().map(|x| x * x).sum();
        let seg_rms = if seg.is_empty() { 0.0 } else { (seg_sq / seg.len() as f64).sqrt() };
        let seg_db = 20.0 * seg_rms.max(1e-7).log10();
        let (yin, ac) = pitch_window(seg, seg_db);
        self.yin.push(yin);
        self.ac.push(ac);
        self.queue.push((start, seg_db <= MELODY_SILENCE_DB));
    }

    fn drain(&mut self, flush: bool) {
        let hop = (SAMPLE_RATE as f64 * MELODY_FRAME_SEC) as i64; // 800
        let half = (MELODY_LATTICE_FRAME / 2) as i64;
        while !self.queue.is_empty() {
            let (start, silent) = self.queue[0];
            let lattice_start = start + hop - half;
            let lattice_end = lattice_start + MELODY_LATTICE_FRAME as i64;
            if !flush && lattice_end > self.received {
                break;
            }
            self.queue.remove(0);
            if silent {
                self.candidates.push(Vec::new());
                continue;
            }
            let frame: Vec<f64> = (lattice_start..lattice_end).map(|idx| {
                let pos = idx - self.buffer_base;
                if pos >= 0 && (pos as usize) < self.buffer.len() {
                    self.buffer[pos as usize]
                } else {
                    0.0
                }
            }).collect();
            self.candidates.push(lattice_candidates(&frame));
        }
    }

    pub fn push_window(&mut self, samples: &[f64]) {
        let frame_len = (SAMPLE_RATE as f64 * 0.1) as usize; // 1600
        let hop = (SAMPLE_RATE as f64 * MELODY_FRAME_SEC) as usize; // 800
        self.buffer.extend_from_slice(samples);
        self.received += samples.len() as i64;
        if let Some(pending) = self.pending.take() {
            let take = hop.min(samples.len());
            let mut seg = pending;
            seg.extend_from_slice(&samples[..take]);
            let start = self.window_start - hop as i64;
            self.pitch_frame(&seg, start);
        }
        if samples.len() >= frame_len {
            let mut start = 0usize;
            while start + frame_len <= samples.len() {
                let seg: Vec<f64> = samples[start..start + frame_len].to_vec();
                let abs_start = self.window_start + start as i64;
                self.pitch_frame(&seg, abs_start);
                start += hop;
            }
        }
        let keep_from = samples.len().saturating_sub(hop);
        self.pending = Some(samples[keep_from..].to_vec());
        self.window_start += samples.len() as i64;
        self.drain(false);
        const KEEP: usize = 12000;
        if self.buffer.len() > KEEP {
            let drop = self.buffer.len() - KEEP;
            self.buffer.drain(..drop);
            self.buffer_base += drop as i64;
        }
    }

    pub fn finish(mut self) -> (Vec<f64>, Vec<&'static str>, Vec<bool>) {
        self.drain(true);
        track_melody(&self.yin, &self.ac, &self.candidates)
    }
}

// ---------------------------------------------------------------------
// Rhythm ministry (port of ministries/rhythm.py): onset detection in
// the 31.25 ms slice stream with swell guard, honest per-60 s-window
// tempo. Python `round` is half-to-even; mirrored via round_ties_even.
// ---------------------------------------------------------------------

pub const TEMPO_WINDOW_SEC: f64 = 60.0;
pub const TEMPO_WINDOW_STRIDE_SEC: f64 = 10.0;
pub const TEMPO_MIN_GAPS: usize = 8;
pub const TEMPO_MIN_COVERAGE: f64 = 0.5;
pub const TEMPO_SUPPORT_FRAC: f64 = 0.5;
pub const TEMPO_AGREE_BPM: i64 = 10;

pub const ONSET_SLICE_BASELINE: usize = 32;
pub const ONSET_MIN_RISE_DB: f64 = 2.5;
pub const ONSET_MIN_GAP_SEC: f64 = 0.40;
pub const ONSET_FAST_MIN_GAP_SEC: f64 = 0.20; // sweep 2026-12-14
pub const FAST_TEMPO_MIN_SUPPORT: f64 = 0.75;
pub const ONSET_SHARP_RISE_DB: f64 = 2.5;
pub const ONSET_SHARP_SLICES: usize = 4;
pub const ONSET_DECAY_START_SLICES: usize = 8;
pub const ONSET_DECAY_END_SLICES: usize = 16;

fn mean(values: &[f64]) -> f64 {
    values.iter().sum::<f64>() / values.len() as f64
}

fn median(values: &[f64]) -> f64 {
    let mut sorted = values.to_vec();
    sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let n = sorted.len();
    if n % 2 == 1 {
        sorted[n / 2]
    } else {
        (sorted[n / 2 - 1] + sorted[n / 2]) / 2.0
    }
}

fn py_round(x: f64) -> i64 {
    x.round_ties_even() as i64
}

/// Detect onsets from per-window sub_rms (8 slices per 0.25 s window)
/// and window start seconds. Returns (beat times, window indices
/// holding an onset, ascending). Port of rhythm.py `_detect_onsets`.
pub fn detect_onsets(sub_energies: &[[f64; 8]], starts: &[f64]) -> (Vec<f64>, Vec<usize>) {
    detect_onsets_gap(sub_energies, starts, ONSET_MIN_GAP_SEC)
}
pub fn detect_onsets_gap(sub_energies: &[[f64; 8]], starts: &[f64], min_gap_sec: f64) -> (Vec<f64>, Vec<usize>) {
    let mut times: Vec<f64> = Vec::new();
    let mut decibels: Vec<f64> = Vec::new();
    for (window_index, sub_rms) in sub_energies.iter().enumerate() {
        let slice_sec = WINDOW_SECONDS / sub_rms.len() as f64;
        for (slice_index, rms) in sub_rms.iter().enumerate() {
            times.push(starts[window_index] + slice_index as f64 * slice_sec);
            decibels.push(20.0 * rms.max(1e-7).log10());
        }
    }
    let mut beats: Vec<f64> = Vec::new();
    let mut last_beat = -10.0;
    if decibels.len() >= 3 {
        for index in 1..decibels.len() - 1 {
            let prev_start = index.saturating_sub(ONSET_SLICE_BASELINE);
            let previous = &decibels[prev_start..index];
            let baseline = if previous.is_empty() {
                decibels[index]
            } else {
                mean(previous)
            };
            let is_peak =
                decibels[index] >= decibels[index - 1] && decibels[index] >= decibels[index + 1];
            if is_peak && decibels[index] - baseline >= ONSET_MIN_RISE_DB {
                // Swell guard: reject points on a slow climb; near the
                // edges the missing side counts as satisfied.
                let after_start = (index + ONSET_DECAY_START_SLICES).min(decibels.len());
                let after_end = (index + ONSET_DECAY_END_SLICES).min(decibels.len());
                let after = &decibels[after_start..after_end];
                let decays = after.is_empty() || decibels[index] > mean(after);
                let sharp = index < ONSET_SHARP_SLICES
                    || decibels[index] - decibels[index - ONSET_SHARP_SLICES]
                        >= ONSET_SHARP_RISE_DB;
                if !(decays || sharp) {
                    continue;
                }
                let peak_db = decibels[index];
                let mut first = index;
                while first > 0 && decibels[first - 1] >= peak_db - 6.02 {
                    first -= 1;
                }
                if times[first] - last_beat >= min_gap_sec {
                    beats.push(times[first]);
                    last_beat = times[first];
                }
            }
        }
    }
    let mut windows: Vec<usize> = Vec::new();
    for time in &beats {
        let w = (time / WINDOW_SECONDS) as usize;
        if windows.last() != Some(&w) {
            windows.push(w);
        }
    }
    (beats, windows)
}

fn fold_tempo(mut tempo: i64) -> i64 {
    while tempo < 40 {
        tempo *= 2;
    }
    while tempo > 240 {
        tempo = py_round(tempo as f64 / 2.0);
    }
    tempo
}

/// (tempo, kept-gap count, fraction within 10% of median gap) or None.
fn window_tempo(beats: &[f64], start: f64, end: f64) -> Option<(i64, usize, f64)> {
    let gaps: Vec<f64> = beats
        .windows(2)
        .map(|pair| (pair[0], pair[1]))
        .filter(|&(a, b)| start <= a && b < end && (0.20..=1.5).contains(&(b - a)))
        .map(|(a, b)| b - a)
        .collect();
    if gaps.len() < TEMPO_MIN_GAPS {
        return None;
    }
    let in_window: Vec<f64> = beats
        .iter()
        .cloned()
        .filter(|b| start <= *b && *b < end)
        .collect();
    if in_window.is_empty()
        || in_window[in_window.len() - 1] - in_window[0] < TEMPO_MIN_COVERAGE * (end - start)
    {
        return None;
    }
    let med = median(&gaps);
    let within = gaps.iter().filter(|g| (*g - med).abs() <= 0.15 * med).count();
    let inliers: Vec<f64> = gaps.iter().cloned().filter(|g| (*g - med).abs() <= 0.15 * med).collect();
    let mean_gap = if inliers.is_empty() || (within as f64 / gaps.len() as f64) < 0.75 { med } else { inliers.iter().sum::<f64>() / inliers.len() as f64 };
    Some((
        fold_tempo(py_round(60.0 / mean_gap)),
        gaps.len(),
        within as f64 / gaps.len() as f64,
    ))
}

/// Estimate tempo from 60 s windows, or (None, None) when unknown.
/// Port of rhythm.py `_estimate_tempo`; returns (tempo_bpm, best
/// supporting window (start, end) seconds).
pub fn estimate_tempo_support(beat_times: &[f64], duration: f64) -> (Option<i64>, Option<(f64, f64)>, f64) {
    let mut windows: Vec<(f64, f64)> = Vec::new();
    if duration <= TEMPO_WINDOW_SEC {
        windows.push((0.0, duration));
    } else {
        let mut start = 0.0;
        while start < duration {
            let end = (start + TEMPO_WINDOW_SEC).min(duration);
            if end - start >= 10.0 {
                windows.push((start, end));
            }
            start += TEMPO_WINDOW_STRIDE_SEC;
        }
    }
    // (tempo, gaps, support fraction, start, end)
    let mut supporting: Vec<(i64, usize, f64, f64, f64)> = Vec::new();
    for (start, end) in windows {
        if let Some(result) = window_tempo(beat_times, start, end) {
            if result.2 >= TEMPO_SUPPORT_FRAC {
                supporting.push((result.0, result.1, result.2, start, end));
            }
        }
    }
    if supporting.is_empty() {
        return (None, None, 0.0);
    }
    let tempos: Vec<f64> = supporting.iter().map(|s| s.0 as f64).collect();
    let max_t = supporting.iter().map(|s| s.0).max().unwrap();
    let min_t = supporting.iter().map(|s| s.0).min().unwrap();
    if max_t - min_t > TEMPO_AGREE_BPM {
        return (None, None, 0.0);
    }
    // Best = max by (support fraction, gap count), first on ties.
    let mut best = &supporting[0];
    for s in &supporting[1..] {
        if s.2 > best.2 || (s.2 == best.2 && s.1 > best.1) {
            best = s;
        }
    }
    (Some(py_round(median(&tempos))), Some((best.3, best.4)), best.2)
}


// ---------------------------------------------------------------------
// Texture ministry (port of ministries/texture.py): separation balance
// + timbre fingerprint from picture. Holding vs hitting, texture not
// naming. Peakiness ministry (peakiness.py). Structure ministry
// (structure.py): sections/arc/self-check/unknowns/dynamic range.
// Unknowns here take source=None (binary contract has no decoder
// report yet); discard unknowns join when decoders port.
// ---------------------------------------------------------------------

pub fn round_dp(v: f64, dp: i32) -> f64 {
    let m = 10.0f64.powi(dp);
    (v * m).round_ties_even() / m
}

pub const SEPARATION_TIME_MEDIAN: usize = 5;
pub const SEPARATION_FREQ_MEDIAN: usize = 9;

fn picture_power(row: &[f64]) -> Vec<f64> {
    row.iter()
        .map(|&db| if db <= PICTURE_DB_FLOOR + 1.0 { 0.0 } else { 10.0f64.powf(db / 10.0) })
        .collect()
}

/// (harmonic_fraction per window, overall share or None)
pub fn separation(picture_rows: &[Vec<f64>]) -> (Vec<f64>, Option<f64>) {
    let n_win = picture_rows.len();
    if n_win == 0 {
        return (Vec::new(), None);
    }
    let n_bin = picture_rows[0].len();
    let power: Vec<Vec<f64>> = picture_rows.iter().map(|r| picture_power(r)).collect();
    let th = SEPARATION_TIME_MEDIAN / 2;
    let fh = SEPARATION_FREQ_MEDIAN / 2;
    let mut harmonic = vec![vec![0.0; n_bin]; n_win];
    for b in 0..n_bin {
        let column: Vec<f64> = (0..n_win).map(|w| power[w][b]).collect();
        for w in 0..n_win {
            let lo = w.saturating_sub(th);
            let hi = (w + th + 1).min(n_win);
            harmonic[w][b] = median(&column[lo..hi]);
        }
    }
    let mut percussive = vec![vec![0.0; n_bin]; n_win];
    for w in 0..n_win {
        for b in 0..n_bin {
            let lo = b.saturating_sub(fh);
            let hi = (b + fh + 1).min(n_bin);
            percussive[w][b] = median(&power[w][lo..hi]);
        }
    }
    let mut fractions = Vec::new();
    let (mut total_h, mut total_e) = (0.0, 0.0);
    for w in 0..n_win {
        let (mut wh, mut wt) = (0.0, 0.0);
        for b in 0..n_bin {
            let p = power[w][b];
            if p <= 0.0 { continue; }
            let h2 = harmonic[w][b] * harmonic[w][b];
            let p2 = percussive[w][b] * percussive[w][b];
            let denom = h2 + p2;
            let mask_h = if denom > 0.0 { h2 / denom } else { 0.5 };
            wh += mask_h * p;
            wt += p;
        }
        fractions.push(if wt > 0.0 { wh / wt } else { 0.5 });
        total_h += wh;
        total_e += wt;
    }
    (fractions, if total_e > 0.0 { Some(total_h / total_e) } else { None })
}

pub const TIMBRE_ROLLOFF_FRACTION: f64 = 0.85;

#[derive(Debug, Clone)]
pub struct Timbre {
    pub centroid_hz: Vec<Option<f64>>,
    pub flatness: Vec<Option<f64>>,
    pub rolloff_hz: Vec<Option<f64>>,
    pub median_centroid_hz: Option<f64>,
    pub median_flatness: Option<f64>,
    pub median_rolloff_hz: Option<f64>,
}

pub fn timbre(picture_rows: &[Vec<f64>], picture_freqs: &[f64]) -> Timbre {
    let (mut centroid, mut flatness, mut rolloff) = (Vec::new(), Vec::new(), Vec::new());
    for row in picture_rows {
        let power = picture_power(row);
        let total: f64 = power.iter().sum();
        if total <= 0.0 {
            centroid.push(None); flatness.push(None); rolloff.push(None);
            continue;
        }
        centroid.push(Some(
            power.iter().zip(picture_freqs).map(|(p, f)| p * f).sum::<f64>() / total,
        ));
        let positive: Vec<f64> = power.iter().cloned().filter(|p| *p > 0.0).collect();
        let geometric = (positive.iter().map(|p| p.ln()).sum::<f64>()
            / positive.len() as f64).exp();
        let arithmetic = total / positive.len() as f64;
        flatness.push(Some(geometric / arithmetic));
        let mut cumulative = 0.0;
        let mut edge = *picture_freqs.last().unwrap();
        for (p, f) in power.iter().zip(picture_freqs) {
            cumulative += p;
            if cumulative >= TIMBRE_ROLLOFF_FRACTION * total {
                edge = *f;
                break;
            }
        }
        rolloff.push(Some(edge));
    }
    let med = |values: &[Option<f64>]| -> Option<f64> {
        let sounding: Vec<f64> = values.iter().filter_map(|v| *v).collect();
        if sounding.is_empty() { None } else { Some(median(&sounding)) }
    };
    Timbre {
        median_centroid_hz: med(&centroid).map(|m| round_dp(m, 1)),
        median_flatness: med(&flatness).map(|m| round_dp(m, 4)),
        median_rolloff_hz: med(&rolloff).map(|m| round_dp(m, 1)),
        centroid_hz: centroid.iter().map(|v| v.map(|x| round_dp(x, 1))).collect(),
        flatness: flatness.iter().map(|v| v.map(|x| round_dp(x, 4))).collect(),
        rolloff_hz: rolloff.iter().map(|v| v.map(|x| round_dp(x, 1))).collect(),
    }
}

pub const PEAKINESS_SUBPOINTS: usize = 5;

pub fn peakiness_coefficients(frequencies: &[f64]) -> Vec<Vec<f64>> {
    let mut edges = vec![frequencies[0]];
    for pair in frequencies.windows(2) {
        edges.push((pair[0] * pair[1]).sqrt());
    }
    edges.push(*frequencies.last().unwrap());
    (0..frequencies.len())
        .map(|i| {
            let (lo, hi) = (edges[i], edges[i + 1]);
            (0..PEAKINESS_SUBPOINTS)
                .map(|j| {
                    let frac = (j as f64 + 0.5) / PEAKINESS_SUBPOINTS as f64;
                    let f = if hi > lo { lo * (hi / lo).powf(frac) } else { lo };
                    2.0 * (2.0 * std::f64::consts::PI * f / SAMPLE_RATE as f64).cos()
                })
                .collect()
        })
        .collect()
}

pub fn peakiness_and_position_row(
    samples: &[f64],
    groups: &[Vec<f64>],
) -> (Vec<f64>, Vec<f64>) {
    let (mut peak_row, mut pos_row) = (Vec::new(), Vec::new());
    for group in groups {
        let mut powers = Vec::new();
        for &coeff in group {
            let (mut s1, mut s2) = (0.0f64, 0.0f64);
            for &x in samples {
                let s = x + coeff * s1 - s2;
                s2 = s1;
                s1 = s;
            }
            powers.push((s1 * s1 + s2 * s2 - coeff * s1 * s2).max(0.0));
        }
        let med = median(&powers);
        let peak = powers.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
        peak_row.push(if med > 0.0 { round_dp(peak / med, 2) } else { 1.0 });
        let best = powers.iter().position(|p| *p == peak).unwrap();
        pos_row.push(round_dp(((best as f64 + 0.5) / group.len() as f64) * 2.0 - 1.0, 2));
    }
    (peak_row, pos_row)
}

#[derive(Debug, Clone)]
pub struct Frame {
    pub start_sec: f64,
    pub end_sec: f64,
    pub rms_db: f64,
    pub bands: Bands,
    pub onset: bool,
}

pub fn build_sections(energies: &[f64]) -> Vec<(usize, usize, &'static str)> {
    let n = energies.len();
    if n == 0 {
        return Vec::new();
    }
    let smoothed: Vec<f64> = (0..n)
        .map(|i| {
            let lo = i.saturating_sub(3);
            mean(&energies[lo..=i])
        })
        .collect();
    let mut cuts = vec![0usize];
    let mut section_sum = smoothed[0];
    let mut section_count = 1usize;
    let mut run = 0usize;
    for i in 1..n {
        let section_mean = section_sum / section_count as f64;
        if (smoothed[i] - section_mean).abs() >= 3.0 {
            run += 1;
        } else {
            run = 0;
        }
        if run >= 8 {
            let cut = i - 7;
            cuts.push(cut);
            section_sum = smoothed[cut..=i].iter().sum();
            section_count = i + 1 - cut;
            run = 0;
        } else {
            section_sum += smoothed[i];
            section_count += 1;
        }
    }
    cuts.push(n);
    let peak = energies.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
    let floor = energies.iter().cloned().fold(f64::INFINITY, f64::min);
    let mut result: Vec<(usize, usize, &'static str)> = Vec::new();
    for pair in cuts.windows(2) {
        let (start, end) = (pair[0], pair[1]);
        let mean_e = mean(&energies[start..end]);
        let label = if peak <= -60.0 {
            "quiet"
        } else if peak - floor < 3.0 {
            if mean_e <= -40.0 { "quiet" } else { "steady" }
        } else if mean_e <= peak - 12.0 {
            "quiet"
        } else if mean_e >= peak - 3.0 {
            "peak"
        } else {
            "steady"
        };
        result.push((start, end, label));
    }
    let mut merged: Vec<(usize, usize, &'static str)> = Vec::new();
    for (start, end, label) in result {
        if let Some(last) = merged.last_mut() {
            if last.2 == label {
                last.1 = end;
                continue;
            }
        }
        merged.push((start, end, label));
    }
    merged
}

#[derive(Debug, Clone)]
pub struct ArcPart {
    pub index: usize,
    pub start_sec: f64,
    pub end_sec: f64,
    pub duration_sec: f64,
    pub label: &'static str,
    pub mean_rms_db: f64,
    pub peak_rms_db: f64,
    pub bands: Bands,
    pub onset_count: usize,
    pub onsets_per_minute: f64,
    pub change_db: Option<f64>,
    pub bass_change: Option<f64>,
}

pub fn build_arc(frames: &[Frame], spans: &[(usize, usize, &'static str)]) -> Vec<ArcPart> {
    let mut parts: Vec<ArcPart> = Vec::new();
    for &(start, end, label) in spans {
        let seg = &frames[start..end];
        if seg.is_empty() {
            continue;
        }
        let mean_db = seg.iter().map(|f| f.rms_db).sum::<f64>() / seg.len() as f64;
        let peak_db = seg.iter().map(|f| f.rms_db).fold(f64::NEG_INFINITY, f64::max);
        let bands = Bands {
            bass: round_dp(seg.iter().map(|f| f.bands.bass).sum::<f64>() / seg.len() as f64, 3),
            mid: round_dp(seg.iter().map(|f| f.bands.mid).sum::<f64>() / seg.len() as f64, 3),
            treble: round_dp(seg.iter().map(|f| f.bands.treble).sum::<f64>() / seg.len() as f64, 3),
        };
        let onsets = seg.iter().filter(|f| f.onset).count();
        let duration = seg.last().unwrap().end_sec - seg[0].start_sec;
        let mut part = ArcPart {
            index: parts.len(),
            start_sec: seg[0].start_sec,
            end_sec: seg.last().unwrap().end_sec,
            duration_sec: round_dp(duration, 2),
            label,
            mean_rms_db: round_dp(mean_db, 2),
            peak_rms_db: round_dp(peak_db, 2),
            bands,
            onset_count: onsets,
            onsets_per_minute: if duration > 0.0 {
                round_dp(onsets as f64 / (duration / 60.0), 1)
            } else {
                0.0
            },
            change_db: None,
            bass_change: None,
        };
        if let Some(prev) = parts.last() {
            part.change_db = Some(round_dp(mean_db - prev.mean_rms_db, 2));
            part.bass_change = Some(round_dp(bands.bass - prev.bands.bass, 3));
        }
        parts.push(part);
    }
    parts
}

#[derive(Debug, Clone)]
pub struct Check {
    pub name: &'static str,
    pub passed: bool,
    pub detail: String,
}

fn py_float(v: f64) -> String {
    // Python str(float): integral values keep ".0".
    if v == v.trunc() && v.abs() < 1e16 {
        format!("{:.1}", v)
    } else {
        format!("{}", v)
    }
}

pub fn self_check(
    frames: &[Frame],
    duration: f64,
    beats: &[f64],
    sections: &[(f64, f64, &'static str)],
    arc: &[ArcPart],
    picture_freqs: &[f64],
    picture_rows: &[Vec<f64>],
) -> (bool, Vec<Check>) {
    let mut checks: Vec<Check> = Vec::new();
    let mut add = |name: &'static str, passed: bool, detail: String| {
        checks.push(Check { name, passed, detail });
    };
    let mx = frames.iter()
        .map(|f| f.bands.bass.max(f.bands.mid).max(f.bands.treble))
        .fold(0.0f64, f64::max);
    let mx_sum = frames.iter()
        .map(|f| f.bands.bass + f.bands.mid + f.bands.treble)
        .fold(0.0f64, f64::max);
    add(
        "bands_in_range",
        frames.iter().all(|f| {
            [f.bands.bass, f.bands.mid, f.bands.treble]
                .iter().all(|v| (0.0..=1.0).contains(v))
        }),
        format!("max share {}, max sum {}", py_float(mx), py_float(round_dp(mx_sum, 4))),
    );
    let silent: Vec<&Frame> = frames.iter().filter(|f| f.rms_db <= -60.0).collect();
    add(
        "silent_windows_zero",
        silent.iter().all(|f| f.bands == Bands { bass: 0.0, mid: 0.0, treble: 0.0 }),
        format!("{} silent windows", silent.len()),
    );
    add(
        "timeline_complete",
        frames.is_empty()
            || (frames[0].start_sec == 0.0
                && (1..frames.len()).all(|i| {
                    (frames[i].start_sec - frames[i - 1].end_sec).abs() <= 0.001
                })
                && (0.0..0.25).contains(&round_dp(duration - frames.last().unwrap().end_sec, 3))),
        format!(
            "{} windows, last ends {}, duration {}",
            frames.len(),
            frames.last().map(|f| py_float(f.end_sec)).unwrap_or_else(|| "None".into()),
            py_float(round_dp(duration, 3))
        ),
    );
    let flags = frames.iter().filter(|f| f.onset).count();
    add(
        "onsets_in_range",
        beats.iter().all(|b| (0.0..=duration).contains(b)) && flags == beats.len(),
        format!("{} beats, {} onset flags", beats.len(), flags),
    );
    add(
        "sections_cover_timeline",
        sections.is_empty()
            || (sections[0].0 == 0.0
                && (1..sections.len()).all(|i| (sections[i].0 - sections[i - 1].1).abs() <= 0.001)
                && (frames.is_empty()
                    || (sections.last().unwrap().1 - frames.last().unwrap().end_sec).abs() <= 0.001)),
        format!("{} sections", sections.len()),
    );
    add(
        "arc_matches_sections",
        arc.len() == sections.len()
            && arc.iter().zip(sections).all(|(a, s)| {
                a.start_sec == s.0 && a.end_sec == s.1 && a.label == s.2
            }),
        format!("{} arc parts, {} sections", arc.len(), sections.len()),
    );
    add(
        "picture_shape",
        picture_freqs.len() == PICTURE_BINS
            && picture_rows.len() == frames.len()
            && picture_rows.iter().all(|r| r.len() == PICTURE_BINS)
            && picture_rows.iter().flatten()
                .all(|v| (PICTURE_DB_FLOOR..=0.0).contains(v)),
        format!("{} freqs, {} rows", picture_freqs.len(), picture_rows.len()),
    );
    (checks.iter().all(|c| c.passed), checks)
}

#[derive(Debug, Clone)]
pub struct Unknown {
    pub topic: &'static str,
    pub what: String,
    pub evidence: String,
}

/// Stage 1 unknowns, source=None path (no discard unknowns until
/// decoders port). tempo_window is the rounded [start, end] pair
/// audio_perception.py passes in.
pub fn build_unknowns(
    frames: &[Frame],
    duration: f64,
    beats: &[f64],
    tempo_bpm: Option<i64>,
    tempo_window: Option<(f64, f64)>,
    sections: &[(f64, f64, &'static str)],
    picture_freqs: &[f64],
    picture_rows: &[Vec<f64>],
) -> (Vec<Unknown>, Vec<(f64, Vec<&'static str>)>) {
    let mut unknowns: Vec<Unknown> = Vec::new();
    match tempo_bpm {
        None => unknowns.push(Unknown {
            topic: "tempo",
            what: "tempo unknown".into(),
            evidence: "no 60-second window supported a single steady tempo, so none is reported".into(),
        }),
        Some(tempo) => {
            let coverage = tempo_window
                .map(|w| round_dp(100.0 * (w.1 - w.0) / duration, 1))
                .unwrap_or(0.0);
            let window_str = tempo_window
                .map(|w| format!("[{}, {}]", py_float(w.0), py_float(w.1)))
                .unwrap_or_else(|| "None".into());
            unknowns.push(Unknown {
                topic: "tempo",
                what: format!("tempo {} BPM is unverified", tempo),
                evidence: format!(
                    "read from the best supporting window {} s, which covers {}% of the file; no ground truth for this file was checked, and windows outside it did not set the number",
                    window_str, py_float(coverage)
                ),
            });
        }
    }
    unknowns.push(Unknown {
        topic: "content",
        what: "words, voices, instruments, and sound events not determined".into(),
        evidence: format!(
            "the tool measured shape only for this file: {} windows, {} onsets, {} sections",
            frames.len(), beats.len(), sections.len()
        ),
    });
    let gaps: Vec<f64> = beats.windows(2).map(|p| round_dp(p[1] - p[0], 3)).collect();
    let near_floor: Vec<f64> = gaps.iter().cloned()
        .filter(|g| *g <= ONSET_MIN_GAP_SEC + 0.05).collect();
    if !gaps.is_empty() {
        let fastest = gaps.iter().cloned().fold(f64::INFINITY, f64::min);
        unknowns.push(Unknown {
            topic: "fast_beats",
            what: "a pulse faster than 240 BPM cannot be ruled out".into(),
            evidence: if !near_floor.is_empty() {
                format!(
                    "fastest beat gap {} s; {} of {} gaps sit at the 0.40 s primary detector floor; fast pass found no tight >150 BPM support",
                    py_float(fastest), near_floor.len(), gaps.len()
                )
            } else {
                format!(
                    "fastest beat gap {} s; no gaps sit at the 0.40 s primary detector floor; fast pass resolves tight pulses to 240 BPM",
                    py_float(fastest)
                )
            },
        });
    } else {
        unknowns.push(Unknown {
            topic: "fast_beats",
            what: "no beat grid at all, so no tempo or pulse can be ruled in or out".into(),
            evidence: "0 onsets detected in this file".into(),
        });
    }
    let silent = frames.iter().filter(|f| f.rms_db <= -60.0).count();
    if silent > 0 {
        unknowns.push(Unknown {
            topic: "silent_windows",
            what: "content of near-silent windows not determined".into(),
            evidence: format!(
                "{} of {} windows at or below -60.0 dB report 0/0/0 bands; very quiet sound and true silence read the same",
                silent, frames.len()
            ),
        });
    }
    unknowns.push(Unknown {
        topic: "picture_range",
        what: "sound outside the picture's range not separated".into(),
        evidence: format!(
            "picture covers {:.0}-{:.0} Hz in {} bins over {} windows; content below {:.0} Hz, above {:.0} Hz, and tones closer than about 4 Hz apart are not pictured",
            PICTURE_LOW_HZ, PICTURE_HIGH_HZ, picture_freqs.len(), picture_rows.len(),
            PICTURE_LOW_HZ, PICTURE_HIGH_HZ
        ),
    });
    unknowns.push(Unknown {
        topic: "sections",
        what: "musical structure not determined".into(),
        evidence: format!(
            "{} section{} mark sustained loudness changes only; where verse, chorus, or any named part falls is not known",
            sections.len(), if sections.len() != 1 { "s" } else { "" }
        ),
    });
    unknowns.push(Unknown {
        topic: "stereo_space",
        what: "left/right placement and content above 8000 Hz not measured".into(),
        evidence: format!(
            "decoded to mono {} Hz; channel placement and anything above {} Hz is lost before measuring",
            SAMPLE_RATE, SAMPLE_RATE / 2
        ),
    });
    let mut floor_windows: Vec<usize> = Vec::new();
    for (i, gap) in gaps.iter().enumerate() {
        if *gap <= ONSET_MIN_GAP_SEC + 0.05 {
            let w = ((beats[i + 1] / WINDOW_SECONDS) as usize)
                .min(frames.len().saturating_sub(1));
            if !floor_windows.contains(&w) {
                floor_windows.push(w);
            }
        }
    }
    let mut timeline: Vec<(f64, Vec<&'static str>)> = Vec::new();
    for (i, f) in frames.iter().enumerate() {
        let mut kinds: Vec<&'static str> = Vec::new();
        if f.rms_db <= -60.0 {
            kinds.push("silent");
        }
        if floor_windows.contains(&i) {
            kinds.push("floor_gap");
        }
        let row = &picture_rows[i];
        let peak = row.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
        let peak_bin = row.iter().position(|v| *v == peak).unwrap();
        if peak_bin == 0 || peak_bin == row.len() - 1 {
            kinds.push("picture_edge");
        }
        if !kinds.is_empty() {
            timeline.push((f.start_sec, kinds));
        }
    }
    (unknowns, timeline)
}

pub fn dynamic_range_db(energies: &[f64]) -> f64 {
    let mut sounding: Vec<f64> = energies.iter().cloned().filter(|v| *v > -60.0).collect();
    if sounding.is_empty() {
        return 0.0;
    }
    sounding.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let peak = *sounding.last().unwrap();
    let floor = sounding[(0.05 * (sounding.len() - 1) as f64) as usize];
    round_dp((peak - floor).max(0.0), 2)
}


#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn silence_bands_zero_picture_floor() {
        let samples = vec![0.0; 4000];
        let mut f = BandFilters::new();
        let (bands, sum_sq, _) = f.process_window(&samples);
        assert_eq!(bands, Bands { bass: 0.0, mid: 0.0, treble: 0.0 });
        assert_eq!(sum_sq, 0.0);
        let row = picture_row(&samples, &picture_coefficients(&picture_frequencies()));
        assert!(row.iter().all(|&v| v == -120.0));
    }

    #[test]
    fn bass_tone_reads_bass() {
        let samples: Vec<f64> = (0..4000)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 100.0 * i as f64 / 16000.0).sin())
            .collect();
        let mut f = BandFilters::new();
        let (bands, _, _) = f.process_window(&samples);
        assert!(bands.bass > 0.8, "bass={}", bands.bass);
    }
    #[test]
    fn pitch_440hz_yin_and_tracked() {
        let seg: Vec<f64> = (0..1600)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 16000.0).sin())
            .collect();
        let rms_db = 20.0 * (seg.iter().map(|x| x * x).sum::<f64>() / seg.len() as f64)
            .sqrt()
            .log10();
        let (yin, ac) = pitch_window(&seg, rms_db);
        let yin = yin.expect("YIN pitch for 440 Hz sine");
        // Stage A r-parabolic refinement: raw YIN reads ~440.2 Hz
        // (was 444.74 with dn-parabolic). Bound: 1 semitone.
        assert!((12.0 * (yin / 440.0).log2()).abs() < 1.0, "yin={yin}");
        assert!(ac.is_some());
        // Full framer over 1 s (4 windows): 5*4-1 = 19 frames, all yin,
        // tracked pitch on the 0.5-semitone grid near 440.
        let samples: Vec<f64> = (0..16000)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 16000.0).sin())
            .collect();
        let mut framer = MelodyFramer::new();
        for chunk in samples.chunks(4000) {
            framer.push_window(chunk);
        }
        let (pitch, source, contested) = framer.finish();
        assert_eq!(pitch.len(), 19);
        assert!(source.iter().all(|s| *s == "yin"), "{source:?}");
        assert!(pitch.iter().all(|p| (p - 440.0).abs() < 0.01), "{pitch:?}");
        assert!(contested.iter().all(|c| !c), "{contested:?}");
    }

    #[test]
    fn silence_pitch_none_interp() {
        let seg = vec![0.0; 1600];
        assert_eq!(pitch_window(&seg, -140.0), (None, None));
        let mut framer = MelodyFramer::new();
        for _ in 0..4 {
            framer.push_window(&vec![0.0; 4000]);
        }
        let (pitch, source, contested) = framer.finish();
        assert_eq!(pitch.len(), 19);
        assert!(source.iter().all(|s| *s == "interp"), "{source:?}");
        assert!(contested.iter().all(|c| !c));
    }

    #[test]
    fn melody_lattice_gates() {
        // Fixes job 3 gates: single/two-voice median cents < 10,
        // alt-dominance switches <= 6 (target 0), 55 Hz sine not
        // 800, single-voice contested false.
        fn voice(f0: f64, t: f64, gain: f64) -> f64 {
            gain * (1..9).map(|k| (2.0 * std::f64::consts::PI * f0 * k as f64 * t).sin() / k as f64).sum::<f64>()
        }
        fn run<F: Fn(f64) -> f64>(dur: f64, f: F) -> (Vec<f64>, Vec<bool>) {
            let samples: Vec<f64> = (0..(dur * 16000.0) as usize)
                .map(|i| f(i as f64 / 16000.0)).collect();
            let mut framer = MelodyFramer::new();
            for chunk in samples.chunks(4000) { framer.push_window(chunk); }
            let (pitch, _source, contested) = framer.finish();
            (pitch, contested)
        }
        fn median_cents(pitch: &[f64], trues: &[f64]) -> f64 {
            let mut cents: Vec<f64> = pitch.iter().map(|p| {
                trues.iter().map(|t| (1200.0 * (p / t).log2()).abs())
                    .fold(f64::INFINITY, f64::min)
            }).collect();
            cents.sort_by(|a, b| a.partial_cmp(b).unwrap());
            cents[cents.len() / 2]
        }
        let (pitch, contested) = run(6.0, |t| voice(220.0, t, 0.3));
        assert!(median_cents(&pitch, &[220.0]) < 10.0);
        assert!(contested.iter().all(|c| !c));
        let (pitch, contested) = run(6.0, |t| voice(220.0, t, 0.3) + voice(330.0, t, 0.3));
        assert!(median_cents(&pitch, &[220.0, 330.0]) < 10.0);
        assert!(contested.iter().all(|c| *c));
        let (pitch, _) = run(6.0, |t| 0.5 * (2.0 * std::f64::consts::PI * 55.0 * t).sin());
        assert!(pitch.iter().all(|p| (p - 55.0).abs() < 1.0), "{pitch:?}");
        let (pitch, _) = run(12.0, |t| {
            let a = 0.15 + 0.3 * (0.5 + 0.5 * (2.0 * std::f64::consts::PI * t).sin());
            let b = 0.15 + 0.3 * (0.5 - 0.5 * (2.0 * std::f64::consts::PI * t).sin());
            voice(220.0, t, a) + voice(330.0, t, b)
        });
        let switches = pitch.windows(2)
            .filter(|w| (1200.0 * (w[1] / w[0]).log2()).abs() > 200.0).count();
        assert!(switches <= 6, "switches={switches}");
        assert!(median_cents(&pitch, &[220.0, 330.0]) < 10.0);
    }

    #[test]
    fn onset_clicks_and_tempo_120() {
        // 10 s of sub_rms: silence slices, one loud slice every
        // 16 slices (0.5 s) starting at slice 16 -> 120 BPM clicks.
        let mut sub: Vec<[f64; 8]> = vec![[0.001; 8]; 40];
        let starts: Vec<f64> = (0..40).map(|w| w as f64 * 0.25).collect();
        let mut slice = 16usize;
        while slice < 40 * 8 {
            sub[slice / 8][slice % 8] = 0.5;
            slice += 16;
        }
        let (beats, windows) = detect_onsets(&sub, &starts);
        assert_eq!(beats.len(), 19, "{beats:?}");
        assert!((beats[0] - 0.5).abs() < 1e-9, "{beats:?}");
        assert!((beats[18] - 9.5).abs() < 1e-9, "{beats:?}");
        assert_eq!(windows.len(), beats.len());
        let (tempo, window) = estimate_tempo(&beats, 10.0);
        assert_eq!(tempo, Some(120));
        assert_eq!(window, Some((0.0, 10.0)));
        // Direct tempo check + honest unknown on too few beats.
        let direct: Vec<f64> = (0..20).map(|i| i as f64 * 0.5).collect();
        assert_eq!(estimate_tempo(&direct, 10.0).0, Some(120));
        assert_eq!(estimate_tempo(&[0.5, 1.0], 10.0), (None, None));
        assert_eq!(estimate_tempo(&[], 10.0), (None, None));
    }

    #[test]
    fn swell_guard_rejects_slow_climb() {
        // Steady dB climb: no sharp rise, never decays -> no onsets.
        let mut sub: Vec<[f64; 8]> = Vec::new();
        for w in 0..40 {
            let mut row = [0.0; 8];
            for (s, v) in row.iter_mut().enumerate() {
                let db = -50.0 + (w * 8 + s) as f64 * 0.1;
                *v = 10.0f64.powf(db / 20.0);
            }
            sub.push(row);
        }
        let starts: Vec<f64> = (0..40).map(|w| w as f64 * 0.25).collect();
        let (beats, _) = detect_onsets(&sub, &starts);
        assert!(beats.is_empty(), "{beats:?}");
    }

    #[test]
    fn texture_peakiness_structure_silence_and_tone() {
        let freqs = picture_frequencies();
        let coeffs = picture_coefficients(&freqs);
        let pk = peakiness_coefficients(&freqs);
        let silence = vec![0.0; 4000];
        let row = picture_row(&silence, &coeffs);
        let (frac, overall) = separation(&[row.clone()]);
        assert_eq!(frac, vec![0.5]);
        assert_eq!(overall, None);
        let t = timbre(&[row], &freqs);
        assert_eq!(t.centroid_hz, vec![None]);
        assert_eq!(t.median_flatness, None);
        let (pk_row, pos_row) = peakiness_and_position_row(&silence, &pk);
        assert!(pk_row.iter().all(|v| *v == 1.0));
        assert!(pos_row.iter().all(|v| (-1.0..=1.0).contains(v)));
        // Held 440 tone: harmonic fraction high, peakiness > 1 somewhere.
        let tone: Vec<f64> = (0..4000)
            .map(|i| 0.5 * (2.0 * std::f64::consts::PI * 440.0 * i as f64 / 16000.0).sin())
            .collect();
        let rows: Vec<Vec<f64>> = (0..8).map(|_| picture_row(&tone, &coeffs)).collect();
        let (frac, overall) = separation(&rows);
        assert!(frac.iter().all(|f| *f > 0.9), "{frac:?}");
        assert!(overall.unwrap() > 0.9);
        let (pk_row, _) = peakiness_and_position_row(&tone, &pk);
        assert!(pk_row.iter().cloned().fold(0.0f64, f64::max) > 2.0);
        // Sections: quiet then loud sustained -> two labels merged.
        let mut energies = vec![-50.0; 16];
        energies.extend(vec![-10.0; 16]);
        let spans = build_sections(&energies);
        assert_eq!(spans.len(), 2, "{spans:?}");
        assert_eq!(spans[0].2, "quiet");
        assert_eq!(dynamic_range_db(&energies), 40.0);
        assert_eq!(dynamic_range_db(&[]), 0.0);
        assert!(build_sections(&[]).is_empty());
    }
}
pub mod ml;

pub fn estimate_tempo(beat_times: &[f64], duration: f64) -> (Option<i64>, Option<(f64, f64)>) {
    estimate_tempo_fast(beat_times, duration, None)
}
pub fn estimate_tempo_fast(beat_times: &[f64], duration: f64, fast: Option<&[f64]>) -> (Option<i64>, Option<(f64, f64)>) {
    let (tempo, window, _) = estimate_tempo_support(beat_times, duration);
    if let Some(fast_beats) = fast {
        let (f_tempo, f_window, f_support) = estimate_tempo_support(fast_beats, duration);
        if let Some(ft) = f_tempo {
            if ft > 150 && f_support >= FAST_TEMPO_MIN_SUPPORT {
                return (f_tempo, f_window);
            }
        }
    }
    (tempo, window)
}
