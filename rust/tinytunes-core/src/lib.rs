//! TinyTunes Rust core, step 1 of Rust+TypeScript hybrid.
//! Port of Python ministries/core.py, bands.py, picture.py.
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
}
