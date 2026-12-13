//! TinyTunes Rust core, steps 1-2 of Rust+TypeScript hybrid.
//! Port of Python ministries/core.py, bands.py, picture.py,
//! melody.py, rhythm.py.
//! Python remains reference oracle; behaviour recorded and
//! replayed (rust-anything method). Std only, no crates.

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
// Melody ministry (port of ministries/melody.py): YIN + autocorrelation
// pitch per 50 ms frame, Viterbi tracking. Constants and operation
// order mirror the Python oracle exactly, including passing
// MELODY_TRANSITION_LAMBDA per state step (0.5-semitone grid) to the
// distance transform, as the Python code does.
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
pub const MELODY_TRANSITION_LAMBDA: f64 = 0.5;
pub const MELODY_OBS_CAP: f64 = 25.0;
pub const MELODY_STATE_MIN: f64 = -40.0;
pub const MELODY_STATE_MAX: f64 = 12.0;
pub const MELODY_STATE_STEP: f64 = 0.5;

fn parabolic_peak(y0: f64, y1: f64, y2: f64) -> f64 {
    let denom = y0 - 2.0 * y1 + y2;
    if denom == 0.0 {
        return 0.0;
    }
    let shift = 0.5 * (y0 - y2) / denom;
    shift.max(-0.5).min(0.5)
}

/// Pitch of one frame: (YIN Hz or None, autocorrelation Hz or None).
/// Faithful port of melody.py `_pitch_window` (decimate 4x boxcar,
/// Hann window, autocorrelation lags 50-800 Hz at 4 kHz, YIN
/// difference via d(tau) = E + E' - 2R(tau), first cumulative-mean-
/// normalised dip below threshold, pitch from the dip minimum).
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
    let lags: Vec<usize> = (lag_lo..=lag_hi).collect();
    let mut r: Vec<f64> = Vec::with_capacity(lags.len());
    for &tau in &lags {
        let mut s = 0.0;
        for t in 0..l - tau {
            s += dec[t] * dec[t + tau];
        }
        r.push(s);
    }
    if r.is_empty() || r.iter().cloned().fold(f64::NEG_INFINITY, f64::max) <= 0.0 {
        return (None, None);
    }
    // Autocorrelation pitch: highest peak (first maximum, as Python
    // max), parabolic interpolation.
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
    } else {
        let lag = lags[best_i] as f64;
        if lag > 0.0 {
            ac_hz = Some(MELODY_RATE / lag);
        }
    }
    if let Some(f) = ac_hz {
        if !(MELODY_FMIN_HZ <= f && f <= MELODY_FMAX_HZ * 1.25) {
            ac_hz = None;
        }
    }
    // YIN pitch: first dip of cumulative-mean-normalised difference
    // below threshold; pitch from the dip's local minimum.
    let mut dn_vals: Vec<f64> = Vec::with_capacity(lags.len());
    let mut run_sum = 0.0;
    for (i, &tau) in lags.iter().enumerate() {
        let e = prefix[l - tau];
        let ep = total_e - prefix[tau];
        let mut d = e + ep - 2.0 * r[i];
        if d < 0.0 {
            d = 0.0;
        }
        run_sum += d;
        let mean = run_sum / (i + 1) as f64;
        dn_vals.push(if mean > 0.0 { d / mean } else { 1.0 });
    }
    let mut yin_hz: Option<f64> = None;
    for i in 0..dn_vals.len() {
        if dn_vals[i] < MELODY_YIN_THRESHOLD {
            let mut j = i;
            while j + 1 < dn_vals.len() && dn_vals[j + 1] < dn_vals[j] {
                j += 1;
            }
            let lag = if j > 0 && j < dn_vals.len() - 1 {
                lags[j] as f64 + parabolic_peak(dn_vals[j - 1], dn_vals[j], dn_vals[j + 1])
            } else {
                lags[j] as f64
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

fn melody_states() -> Vec<f64> {
    let mut states = Vec::new();
    let mut v = MELODY_STATE_MIN;
    while v <= MELODY_STATE_MAX + 1e-9 {
        states.push((v * 100.0).round() / 100.0);
        v += MELODY_STATE_STEP;
    }
    states
}

/// Min-plus convolution with an L1 kernel, O(n), with argmin
/// (first minimum on ties, as Python's strict `<` updates).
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

/// Viterbi melody tracker; port of melody.py `_track_melody`.
/// Returns (pitch_hz per frame, source per frame yin/ac/interp).
pub fn track_melody(
    yin_hz: &[Option<f64>],
    ac_hz: &[Option<f64>],
) -> (Vec<f64>, Vec<&'static str>) {
    let states = melody_states();
    let n_states = states.len();
    let n = yin_hz.len();
    if n == 0 {
        return (Vec::new(), Vec::new());
    }
    let obs_cost = |t: usize| -> Vec<f64> {
        let (target, w) = if let Some(y) = yin_hz[t] {
            (12.0 * (y / 440.0).log2(), MELODY_W_YIN)
        } else if let Some(a) = ac_hz[t] {
            (12.0 * (a / 440.0).log2(), MELODY_W_AC)
        } else {
            return vec![0.0; n_states];
        };
        states
            .iter()
            .map(|s| w * (s - target).powi(2).min(MELODY_OBS_CAP))
            .collect()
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
    let pitch_hz: Vec<f64> = path
        .iter()
        .map(|&p| 440.0 * 2.0f64.powf(states[p] / 12.0))
        .collect();
    let source: Vec<&'static str> = (0..n)
        .map(|t| {
            if yin_hz[t].is_some() {
                "yin"
            } else if ac_hz[t].is_some() {
                "ac"
            } else {
                "interp"
            }
        })
        .collect();
    (pitch_hz, source)
}

/// Per-window pitch framing exactly as audio_perception.py: 0.1 s
/// analysis frame, 0.05 s hop; four frames inside each 0.25 s window,
/// the fifth (starting at 0.20 s) deferred via `pending` into the
/// next window; the final pending half-frame is never flushed.
/// Frame RMS is from the frame's own samples (silence check).
#[derive(Default)]
pub struct MelodyFramer {
    pending: Option<Vec<f64>>,
    yin: Vec<Option<f64>>,
    ac: Vec<Option<f64>>,
}

impl MelodyFramer {
    pub fn new() -> Self {
        Self::default()
    }

    fn pitch_frame(&mut self, seg: &[f64]) {
        let seg_sq: f64 = seg.iter().map(|x| x * x).sum();
        let seg_rms = if seg.is_empty() {
            0.0
        } else {
            (seg_sq / seg.len() as f64).sqrt()
        };
        let seg_db = 20.0 * seg_rms.max(1e-7).log10();
        let (yin, ac) = pitch_window(seg, seg_db);
        self.yin.push(yin);
        self.ac.push(ac);
    }

    pub fn push_window(&mut self, samples: &[f64]) {
        let frame_len = (SAMPLE_RATE as f64 * 0.1) as usize; // 1600
        let hop = (SAMPLE_RATE as f64 * MELODY_FRAME_SEC) as usize; // 800
        if let Some(pending) = self.pending.take() {
            let take = hop.min(samples.len());
            let mut seg = pending;
            seg.extend_from_slice(&samples[..take]);
            self.pitch_frame(&seg);
        }
        if samples.len() >= frame_len {
            let mut start = 0usize;
            while start + frame_len <= samples.len() {
                let seg: Vec<f64> = samples[start..start + frame_len].to_vec();
                self.pitch_frame(&seg);
                start += hop;
            }
        }
        let keep_from = samples.len().saturating_sub(hop);
        self.pending = Some(samples[keep_from..].to_vec());
    }

    pub fn finish(self) -> (Vec<f64>, Vec<&'static str>) {
        track_melody(&self.yin, &self.ac)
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
                if times[first] - last_beat >= ONSET_MIN_GAP_SEC {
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
    while tempo > 220 {
        tempo = py_round(tempo as f64 / 2.0);
    }
    tempo
}

/// (tempo, kept-gap count, fraction within 10% of median gap) or None.
fn window_tempo(beats: &[f64], start: f64, end: f64) -> Option<(i64, usize, f64)> {
    let gaps: Vec<f64> = beats
        .windows(2)
        .map(|pair| (pair[0], pair[1]))
        .filter(|&(a, b)| start <= a && b < end && (0.27..=1.5).contains(&(b - a)))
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
    let within = gaps.iter().filter(|g| (*g - med).abs() <= 0.10 * med).count();
    Some((
        fold_tempo(py_round(60.0 / med)),
        gaps.len(),
        within as f64 / gaps.len() as f64,
    ))
}

/// Estimate tempo from 60 s windows, or (None, None) when unknown.
/// Port of rhythm.py `_estimate_tempo`; returns (tempo_bpm, best
/// supporting window (start, end) seconds).
pub fn estimate_tempo(beat_times: &[f64], duration: f64) -> (Option<i64>, Option<(f64, f64)>) {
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
        return (None, None);
    }
    let tempos: Vec<f64> = supporting.iter().map(|s| s.0 as f64).collect();
    let max_t = supporting.iter().map(|s| s.0).max().unwrap();
    let min_t = supporting.iter().map(|s| s.0).min().unwrap();
    if max_t - min_t > TEMPO_AGREE_BPM {
        return (None, None);
    }
    // Best = max by (support fraction, gap count), first on ties.
    let mut best = &supporting[0];
    for s in &supporting[1..] {
        if s.2 > best.2 || (s.2 == best.2 && s.1 > best.1) {
            best = s;
        }
    }
    (Some(py_round(median(&tempos))), Some((best.3, best.4)))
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
        // Raw YIN reads 444.74 Hz here in BOTH the Python oracle and
        // this port (short-lag dip interpolation); the tracked grid
        // pitch below is exactly 440. Bound: 1 semitone.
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
        let (pitch, source) = framer.finish();
        assert_eq!(pitch.len(), 19);
        assert!(source.iter().all(|s| *s == "yin"), "{source:?}");
        assert!(pitch.iter().all(|p| (p - 440.0).abs() < 0.01), "{pitch:?}");
    }

    #[test]
    fn silence_pitch_none_interp() {
        let seg = vec![0.0; 1600];
        assert_eq!(pitch_window(&seg, -140.0), (None, None));
        let mut framer = MelodyFramer::new();
        for _ in 0..4 {
            framer.push_window(&vec![0.0; 4000]);
        }
        let (pitch, source) = framer.finish();
        assert_eq!(pitch.len(), 19);
        assert!(source.iter().all(|s| *s == "interp"), "{source:?}");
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
}
