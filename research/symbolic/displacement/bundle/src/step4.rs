//! Step 4: split (HPSS), partials (stereo adaptive + .ttp),
//! lattice. Port of ministries/split.py, partials.py,
//! partials_data.py, lattice.py. Std only.
//! Deviations named: .ttp body written with stored-block zlib
//! (valid zlib, Python-loadable, larger than level-9); reading
//! implements full inflate. Python Random (MT19937 + gauss)
//! replicated so residual noise matches the oracle exactly.
use std::collections::HashMap;
use std::sync::OnceLock;

pub const SR16: usize = 16000;
pub const STEREO_SR: usize = 44100;

#[derive(Clone, Copy, Default)]
pub struct Cplx {
    pub re: f64,
    pub im: f64,
}
impl Cplx {
    pub fn new(re: f64, im: f64) -> Self {
        Cplx { re, im }
    }
    pub fn abs(self) -> f64 {
        (self.re * self.re + self.im * self.im).sqrt()
    }
    fn conj(self) -> Self {
        Cplx::new(self.re, -self.im)
    }
    fn scale(self, s: f64) -> Self {
        Cplx::new(self.re * s, self.im * s)
    }
}
impl std::ops::Add for Cplx {
    type Output = Self;
    fn add(self, o: Self) -> Self {
        Cplx::new(self.re + o.re, self.im + o.im)
    }
}
impl std::ops::Sub for Cplx {
    type Output = Self;
    fn sub(self, o: Self) -> Self {
        Cplx::new(self.re - o.re, self.im - o.im)
    }
}
impl std::ops::Mul for Cplx {
    type Output = Self;
    fn mul(self, o: Self) -> Self {
        Cplx::new(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
    }
}

fn twiddle_table(n: usize, invert: bool, length: usize) -> &'static [Cplx] {
    // Bundle exact optimisation: cache twiddles per (size,
    // direction); same f64 formula/values as recomputation.
    static CACHE: OnceLock<std::sync::Mutex<HashMap<(usize, bool), &'static Vec<Vec<Cplx>>>>> =
        OnceLock::new();
    let cache = CACHE.get_or_init(|| std::sync::Mutex::new(HashMap::new()));
    let table: &'static Vec<Vec<Cplx>> = {
        let mut guard = cache.lock().unwrap();
        if let Some(t) = guard.get(&(n, invert)) {
            *t
        } else {
            let sign = if invert { 1.0 } else { -1.0 };
            let mut stages = Vec::new();
            let mut len = 2usize;
            while len <= n {
                stages.push(
                    (0..len / 2)
                        .map(|k| {
                            let ang =
                                sign * 2.0 * std::f64::consts::PI * k as f64 / len as f64;
                            Cplx::new(ang.cos(), ang.sin())
                        })
                        .collect(),
                );
                len <<= 1;
            }
            let leaked: &'static Vec<Vec<Cplx>> = Box::leak(Box::new(stages));
            guard.insert((n, invert), leaked);
            leaked
        }
    };
    &table[length.trailing_zeros() as usize - 1]
}

pub fn fft(a: &mut [Cplx], invert: bool) {
    // Bundle exact optimisation: SoA butterfly layout, thread-local
    // twiddle/buffer caches; per-element f64 operations identical
    // to the AoS form.
    let n = a.len();
    thread_local! {
        static BUF: std::cell::RefCell<(Vec<f64>, Vec<f64>)> =
            std::cell::RefCell::new((Vec::new(), Vec::new()));
        static TW: std::cell::RefCell<
            std::collections::HashMap<(usize, bool), std::rc::Rc<Vec<(Vec<f64>, Vec<f64>)>>>> =
            std::cell::RefCell::new(std::collections::HashMap::new());
    }
    let stages = TW.with(|tw| {
        let mut tw = tw.borrow_mut();
        tw.entry((n, invert))
            .or_insert_with(|| {
                let sign = if invert { 1.0 } else { -1.0 };
                let mut stages = Vec::new();
                let mut len = 2usize;
                while len <= n {
                    let mut tre = Vec::with_capacity(len / 2);
                    let mut tim = Vec::with_capacity(len / 2);
                    for k in 0..len / 2 {
                        let ang = sign * 2.0 * std::f64::consts::PI * k as f64 / len as f64;
                        tre.push(ang.cos());
                        tim.push(ang.sin());
                    }
                    stages.push((tre, tim));
                    len <<= 1;
                }
                std::rc::Rc::new(stages)
            })
            .clone()
    });
    BUF.with(|buf| {
        let mut buf = buf.borrow_mut();
        let (re_all, im_all) = &mut *buf;
        if re_all.len() < n {
            re_all.resize(n, 0.0);
            im_all.resize(n, 0.0);
        }
        let re = &mut re_all[..n];
        let im = &mut im_all[..n];
        let bits = n.trailing_zeros();
        for i in 0..n {
            let r = ((i as u32).reverse_bits() >> (32 - bits)) as usize;
            re[r] = a[i].re;
            im[r] = a[i].im;
        }
        let mut length = 2usize;
        for (tre, tim) in stages.iter() {
            let half = length / 2;
            for (chunk_re, chunk_im) in
                re.chunks_mut(length).zip(im.chunks_mut(length))
            {
                let (u_re, v_re) = chunk_re.split_at_mut(half);
                let (u_im, v_im) = chunk_im.split_at_mut(half);
                for (((ur, vrp), (ui, vip)), (twr, twi)) in u_re
                    .iter_mut()
                    .zip(v_re.iter_mut())
                    .zip(u_im.iter_mut().zip(v_im.iter_mut()))
                    .zip(tre.iter().zip(tim.iter()))
                {
                    let vr = *vrp * twr - *vip * twi;
                    let vi = *vrp * twi + *vip * twr;
                    *vrp = *ur - vr;
                    *vip = *ui - vi;
                    *ur += vr;
                    *ui += vi;
                }
            }
            length <<= 1;
        }
        if invert {
            let inv = 1.0 / n as f64;
            for i in 0..n {
                a[i] = Cplx::new(re[i] * inv, im[i] * inv);
            }
        } else {
            for i in 0..n {
                a[i] = Cplx::new(re[i], im[i]);
            }
        }
    });
}

pub fn hann(win: usize) -> &'static [f64] {
    static CACHE: std::sync::OnceLock<std::sync::Mutex<std::collections::HashMap<usize, &'static [f64]>>> =
        std::sync::OnceLock::new();
    let cache = CACHE.get_or_init(|| std::sync::Mutex::new(std::collections::HashMap::new()));
    let mut guard = cache.lock().unwrap();
    if let Some(w) = guard.get(&win) { return w; }
    let leaked: &'static [f64] = Box::leak(
        (0..win).map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / (win - 1) as f64).cos()).collect::<Vec<_>>().into_boxed_slice());
    guard.insert(win, leaked);
    leaked
}

fn median_of(vals: &mut [f64]) -> f64 {
    vals.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let n = vals.len();
    if n % 2 == 1 {
        vals[n / 2]
    } else {
        (vals[n / 2 - 1] + vals[n / 2]) / 2.0
    }
}

fn py_round(x: f64) -> i64 {
    x.round_ties_even() as i64
}

// ---------- split (HPSS) ----------
pub fn split_samples(samples: &[f64]) -> (Vec<f64>, Vec<f64>) {
    let win = 1024usize;
    let hop = 512usize;
    let window = hann(win);
    if samples.len() <= win {
        return (samples.to_vec(), vec![0.0; samples.len()]);
    }
    let starts: Vec<usize> = (0..samples.len() - win).step_by(hop).collect();
    let bins = win / 2 + 1;
    let mut frames: Vec<Vec<Cplx>> = Vec::with_capacity(starts.len());
    for &s in &starts {
        let mut seg: Vec<Cplx> = (0..win)
            .map(|i| Cplx::new(samples[s + i] * window[i], 0.0))
            .collect();
        fft(&mut seg, false);
        frames.push(seg);
    }
    let mag: Vec<Vec<f64>> = frames
        .iter()
        .map(|fr| fr[..bins].iter().map(|c| c.abs()).collect())
        .collect();
    let half = 8usize;
    let nf = frames.len();
    let mut hold = vec![vec![0.0; bins]; nf];
    let mut hit = vec![vec![0.0; bins]; nf];
    let mut buf: Vec<f64> = Vec::with_capacity(17);
    for f in 0..nf {
        let lo = f.saturating_sub(half);
        let hi = (f + half + 1).min(nf);
        for b in 0..bins {
            buf.clear();
            buf.extend((lo..hi).map(|g| mag[g][b]));
            hold[f][b] = median_of(&mut buf);
        }
    }
    for f in 0..nf {
        for b in 0..bins {
            let lo = b.saturating_sub(half);
            let hi = (b + half + 1).min(bins);
            buf.clear();
            buf.extend_from_slice(&mag[f][lo..hi]);
            hit[f][b] = median_of(&mut buf);
        }
    }
    let mut outs = [vec![0.0; samples.len() + win], vec![0.0; samples.len() + win]];
    let mut wsum = vec![0.0; samples.len() + win];
    for (f, &s) in starts.iter().enumerate() {
        for li in 0..2 {
            let mut spec = vec![Cplx::default(); win];
            for b in 0..bins {
                let h2 = hold[f][b] * hold[f][b];
                let p2 = hit[f][b] * hit[f][b];
                let mask = (if li == 0 { h2 } else { p2 }) / (h2 + p2 + 1e-18);
                spec[b] = frames[f][b].scale(mask);
                if b > 0 && b < win / 2 {
                    spec[win - b] = spec[b].conj();
                }
            }
            fft(&mut spec, true);
            for i in 0..win {
                outs[li][s + i] += spec[i].re * window[i];
            }
        }
        for i in 0..win {
            wsum[s + i] += window[i] * window[i];
        }
    }
    let result: Vec<Vec<f64>> = (0..2)
        .map(|li| {
            (0..samples.len())
                .map(|i| if wsum[i] > 1e-8 { outs[li][i] / wsum[i] } else { 0.0 })
                .collect()
        })
        .collect();
    (result[0].clone(), result[1].clone())
}

/// Block processing identical to split_audio_file (30 s, 1 s ctx).
pub fn split_blocked(samples: &[f64]) -> (Vec<f64>, Vec<f64>, Option<f64>) {
    let block = 30 * SR16;
    let context = SR16;
    let mut holding = Vec::new();
    let mut hitting = Vec::new();
    let mut start = 0;
    while start < samples.len() {
        let lo = start.saturating_sub(context);
        let hi = (start + block + context).min(samples.len());
        let (h, p) = split_samples(&samples[lo..hi]);
        let keep_lo = start - lo;
        let keep = block.min(samples.len() - start);
        holding.extend_from_slice(&h[keep_lo..keep_lo + keep]);
        hitting.extend_from_slice(&p[keep_lo..keep_lo + keep]);
        start += block;
    }
    let e_hold: f64 = holding.iter().map(|v| v * v).sum();
    let e_hit: f64 = hitting.iter().map(|v| v * v).sum();
    let total = e_hold + e_hit;
    let frac = if total > 0.0 {
        Some(crate::round_dp(e_hold / total, 3))
    } else {
        None
    };
    (holding, hitting, frac)
}

// ---------- mono peaks + lattice ----------
pub const FRAME: usize = 4096;
pub const HOP: usize = 800;
pub const TOP_K: usize = 96;

pub fn mono_peaks(samples: &[f64], starts: &[usize], window: &[f64]) -> Vec<Vec<(f64, f64, usize)>> {
    let bins = FRAME / 2 + 1;
    let wsum: f64 = window.iter().sum();
    starts
        .iter()
        .map(|&s| {
            let mut seg: Vec<Cplx> = (0..FRAME)
                .map(|i| Cplx::new(samples[s + i] * window[i], 0.0))
                .collect();
            fft(&mut seg, false);
            let mag: Vec<f64> = seg[..bins].iter().map(|c| c.abs() * 2.0 / wsum).collect();
            let mut peaks: Vec<(f64, f64, usize)> = Vec::new();
            for j in 2..bins - 2 {
                if mag[j] > mag[j - 1] && mag[j] >= mag[j + 1] && mag[j] > 0.0005 {
                    let (a, b, c) = (mag[j - 1], mag[j], mag[j + 1]);
                    let denom = a - 2.0 * b + c;
                    let shift = if denom != 0.0 { 0.5 * (a - c) / denom } else { 0.0 };
                    let freq = (j as f64 + shift) * SR16 as f64 / FRAME as f64;
                    let amp = b - 0.25 * (a - c) * shift;
                    if (40.0..=8000.0).contains(&freq) {
                        peaks.push((freq, amp, j));
                    }
                }
            }
            peaks.sort_by(|x, y| y.1.partial_cmp(&x.1).unwrap());
            peaks.truncate(TOP_K);
            peaks
        })
        .collect()
}

pub fn lattice_score(peaks: &[(f64, f64, usize)], f0: f64) -> f64 {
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

pub fn lattice_layers(samples: &[f64]) -> ([Vec<f64>; 3], Option<[f64; 3]>) {
    let window = hann(FRAME);
    if samples.len() <= FRAME {
        return (
            [samples.to_vec(), vec![0.0; samples.len()], vec![0.0; samples.len()]],
            None,
        );
    }
    let starts: Vec<usize> = (0..samples.len() - FRAME).step_by(HOP).collect();
    let all_peaks = mono_peaks(samples, &starts, &window);
    let mut layers = [
        vec![0.0; samples.len() + FRAME],
        vec![0.0; samples.len() + FRAME],
        vec![0.0; samples.len() + FRAME],
    ];
    let mut norms = [
        vec![0.0; samples.len() + FRAME],
        vec![0.0; samples.len() + FRAME],
        vec![0.0; samples.len() + FRAME],
    ];
    let mut phases: HashMap<(usize, i64), f64> = HashMap::new();
    let mut last: [Option<f64>; 2] = [None, None];
    let mut counts = [0usize; 3];
    let wsum: f64 = window.iter().sum();
    for (fi, &s) in starts.iter().enumerate() {
        let peaks = &all_peaks[fi];
        let candidates: Vec<f64> = peaks
            .iter()
            .map(|p| p.0)
            .filter(|f| (60.0..=600.0).contains(f))
            .collect();
        let mut scored: Vec<(f64, f64)> =
            candidates.iter().map(|&f0| (lattice_score(peaks, f0), f0)).collect();
        scored.sort_by(|a, b| b.partial_cmp(a).unwrap());
        let mut lattices: Vec<f64> = Vec::new();
        for &(_, f0) in &scored {
            if lattices.iter().all(|g| (f0 / g).log2().abs() > 0.08) {
                lattices.push(f0);
            }
            if lattices.len() == 2 {
                break;
            }
        }
        if !lattices.is_empty() && last.iter().any(|x| x.is_some()) {
            let mut ordered: Vec<f64> = Vec::new();
            let mut remaining = lattices.clone();
            for li in 0..2 {
                if let Some(l) = last[li] {
                    if !remaining.is_empty() {
                        let best_i = remaining
                            .iter()
                            .enumerate()
                            .min_by(|a, b| {
                                (a.1 / l).log2().abs().partial_cmp(&(b.1 / l).log2().abs()).unwrap()
                            })
                            .map(|(i, _)| i)
                            .unwrap();
                        if (remaining[best_i] / l).log2().abs() < 0.25 {
                            ordered.push(remaining.remove(best_i));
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
        last = [
            lattices.first().copied(),
            lattices.get(1).copied(),
        ];
        let mut specs = [
            vec![Cplx::default(); FRAME],
            vec![Cplx::default(); FRAME],
            vec![Cplx::default(); FRAME],
        ];
        for &(freq, amp, b) in peaks {
            let mut best_layer = 2usize;
            let mut best_dist = 1.0f64;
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
            counts[layer] += 1;
            let key = (layer, py_round(freq / 4.0));
            let phase = *phases.get(&key).unwrap_or(&0.0);
            specs[layer][b] = specs[layer][b]
                + Cplx::new(phase.cos(), phase.sin()).scale(amp * wsum / 2.0);
            if b > 0 && b < FRAME / 2 {
                specs[layer][FRAME - b] = specs[layer][b].conj();
            }
            phases.insert(
                key,
                phase + 2.0 * std::f64::consts::PI * freq * HOP as f64 / SR16 as f64,
            );
        }
        for li in 0..3 {
            fft(&mut specs[li], true);
            for i in 0..FRAME {
                layers[li][s + i] += specs[li][i].re * window[i];
                norms[li][s + i] += window[i];
            }
        }
    }
    let result: [Vec<f64>; 3] = [0, 1, 2].map(|li| {
        (0..samples.len())
            .map(|i| {
                if norms[li][i] > 0.2 {
                    layers[li][i] / norms[li][i]
                } else {
                    0.0
                }
            })
            .collect()
    });
    let total: usize = counts.iter().sum();
    let total = if total == 0 { 1 } else { total } as f64;
    (
        result,
        Some([0, 1, 2].map(|i| crate::round_dp(counts[i] as f64 / total, 3))),
    )
}

/// Block processing identical to lattice_audio_file.
pub fn lattice_blocked(samples: &[f64]) -> ([Vec<f64>; 3], Option<[f64; 3]>) {
    let block = 30 * SR16;
    let mut outs: [Vec<f64>; 3] = [Vec::new(), Vec::new(), Vec::new()];
    let mut fractions: Vec<[f64; 3]> = Vec::new();
    let mut start = 0;
    while start < samples.len() {
        let lo = start.saturating_sub(FRAME);
        let hi = (start + block + FRAME).min(samples.len());
        let (layers, st) = lattice_layers(&samples[lo..hi]);
        if let Some(f) = st {
            fractions.push(f);
        }
        let keep_lo = start - lo;
        let keep = block.min(samples.len() - start);
        for li in 0..3 {
            outs[li].extend_from_slice(&layers[li][keep_lo..keep_lo + keep]);
        }
        start += block;
    }
    let mean = if fractions.is_empty() {
        None
    } else {
        Some([0, 1, 2].map(|i| {
            crate::round_dp(
                fractions.iter().map(|f| f[i]).sum::<f64>() / fractions.len() as f64,
                3,
            )
        }))
    };
    (outs, mean)
}

// ---------- Python Random replication (MT19937) ----------
pub struct PyRandom {
    mt: [u32; 624],
    index: usize,
    gauss_next: Option<f64>,
}
impl PyRandom {
    pub fn new(seed: u64) -> Self {
        // CPython seed(int): init_by_array with little-endian
        // 32-bit chunks of abs(seed); seed 0 -> [0].
        let mut key: Vec<u32> = Vec::new();
        let mut s = seed;
        if s == 0 {
            key.push(0);
        }
        while s > 0 {
            key.push((s & 0xffffffff) as u32);
            s >>= 32;
        }
        let mut r = PyRandom {
            mt: [0; 624],
            index: 624,
            gauss_next: None,
        };
        r.init_genrand(19650218);
        let mut i = 1usize;
        let mut j = 0usize;
        let k = 624.max(key.len());
        for _ in 0..k {
            let prev = r.mt[i - 1];
            r.mt[i] = (r.mt[i] ^ ((prev ^ (prev >> 30)).wrapping_mul(1664525)))
                .wrapping_add(key[j])
                .wrapping_add(j as u32);
            i += 1;
            j += 1;
            if i >= 624 {
                r.mt[0] = r.mt[623];
                i = 1;
            }
            if j >= key.len() {
                j = 0;
            }
        }
        for _ in 0..623 {
            let prev = r.mt[i - 1];
            r.mt[i] = (r.mt[i] ^ ((prev ^ (prev >> 30)).wrapping_mul(1566083941)))
                .wrapping_sub(i as u32);
            i += 1;
            if i >= 624 {
                r.mt[0] = r.mt[623];
                i = 1;
            }
        }
        r.mt[0] = 0x80000000;
        r.index = 624;
        r
    }
    fn init_genrand(&mut self, seed: u32) {
        self.mt[0] = seed;
        for i in 1..624 {
            let prev = self.mt[i - 1];
            self.mt[i] = 1812433253u32
                .wrapping_mul(prev ^ (prev >> 30))
                .wrapping_add(i as u32);
        }
        self.index = 624;
    }
    fn genrand_u32(&mut self) -> u32 {
        if self.index >= 624 {
            for i in 0..624 {
                let y = (self.mt[i] & 0x80000000) | (self.mt[(i + 1) % 624] & 0x7fffffff);
                let mut xa = y >> 1;
                if y % 2 != 0 {
                    xa ^= 0x9908b0df;
                }
                self.mt[i] = self.mt[(i + 397) % 624] ^ xa;
            }
            self.index = 0;
        }
        let mut y = self.mt[self.index];
        self.index += 1;
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c5680;
        y ^= (y << 15) & 0xefc60000;
        y ^= y >> 18;
        y
    }
    fn random(&mut self) -> f64 {
        let a = (self.genrand_u32() >> 5) as f64;
        let b = (self.genrand_u32() >> 6) as f64;
        (a * 67108864.0 + b) * (1.0 / 9007199254740992.0)
    }
    fn gauss(&mut self) -> f64 {
        if let Some(z) = self.gauss_next.take() {
            return z;
        }
        let x2pi = self.random() * 2.0 * std::f64::consts::PI;
        let g2rad = (-2.0 * (1.0 - self.random()).ln()).sqrt();
        self.gauss_next = Some(x2pi.sin() * g2rad);
        x2pi.cos() * g2rad
    }
    fn randrange(&mut self, n: usize) -> usize {
        // _randbelow_with_getrandbits
        let k = (usize::BITS - n.leading_zeros()) as usize; // CPython: n.bit_length()
        loop {
            let r = if k <= 32 {
                (self.genrand_u32() >> (32 - k)) as usize
            } else {
                unreachable!()
            };
            if r < n {
                return r;
            }
        }
    }
}

fn gauss_table() -> &'static Vec<f64> {
    static TABLE: OnceLock<Vec<f64>> = OnceLock::new();
    TABLE.get_or_init(|| {
        let mut rng = PyRandom::new(7);
        (0..(1 << 20)).map(|_| rng.gauss()).collect()
    })
}

// ---------- stereo partials + residual ----------
pub const STEREO_FRAME: usize = 4096;
pub const STEREO_HOP: usize = 1024;
pub const STEREO_TOP_K: usize = 128;
pub const SHORT_FRAME: usize = 1024;
pub const SHORT_HOP: usize = 256;
pub const SHORT_TOP_K: usize = 64;
pub const RESIDUAL_BANDS: usize = 48;
pub const SEED: u64 = 7;
const ADAPTIVE_BLOCK: usize = STEREO_SR;
const ADAPTIVE_CONTEXT: usize = STEREO_SR / 4;
const ADAPTIVE_XFADE: usize = 2205;

pub fn band_ids(frame: usize) -> &'static [usize] {
    static CACHE: OnceLock<std::sync::Mutex<HashMap<usize, &'static [usize]>>> =
        OnceLock::new();
    let cache = CACHE.get_or_init(|| std::sync::Mutex::new(HashMap::new()));
    let mut guard = cache.lock().unwrap();
    if let Some(v) = guard.get(&frame) { return v; }
    let leaked: &'static [usize] =
        Box::leak(band_ids_bands(frame, RESIDUAL_BANDS).into_boxed_slice());
    guard.insert(frame, leaked);
    leaked
}

pub fn band_ids_bands(frame: usize, bands: usize) -> Vec<usize> {
    let bins = frame / 2 + 1;
    let edges: Vec<f64> = (0..=bands)
        .map(|i| 30.0 * (20000.0f64 / 30.0).powf(i as f64 / bands as f64))
        .collect();
    let mut ids = Vec::with_capacity(bins);
    let mut band = 0usize;
    for b in 0..bins {
        let freq = b as f64 * STEREO_SR as f64 / frame as f64;
        while band < bands - 1 && freq >= edges[band + 1] {
            band += 1;
        }
        ids.push(band);
    }
    ids
}

fn peak_bins(mag: &[f64], frame: usize, top_k: usize) -> Vec<usize> {
    let bins = frame / 2 + 1;
    let lo_bin = (40.0 * frame as f64 / STEREO_SR as f64) as usize;
    let hi_bin = (18000.0 * frame as f64 / STEREO_SR as f64) as usize;
    let mut peaks: Vec<usize> = (lo_bin.max(1)..hi_bin.min(bins - 1))
        .filter(|&b| mag[b] > mag[b - 1] && mag[b] >= mag[b + 1] && mag[b] > 0.0)
        .collect();
    if peaks.len() > top_k {
        // Same top set as stable sort by mag desc (ties: lower bin
        // first); caller sorts ascending afterwards.
        peaks.select_nth_unstable_by(top_k - 1, |&a, &b| {
            mag[b].partial_cmp(&mag[a]).unwrap().then_with(|| a.cmp(&b))
        });
        peaks.truncate(top_k);
    }
    peaks
}

struct ChanStats {
    frames: usize,
    mean_partials: f64,
    partial_energy_frac: f64,
}

fn reconstruct_channel(
    samples: &[f64],
    window: &[f64],
    band_ids: &[usize],
    rng: &mut PyRandom,
    frame: usize,
    hop: usize,
    top_k: usize,
) -> (Vec<f64>, ChanStats) {
    let bins = frame / 2 + 1;
    let mut padded = vec![0.0; frame];
    padded.extend_from_slice(samples);
    padded.extend(vec![0.0; frame]);
    let starts: Vec<usize> = (0..=padded.len() - frame).step_by(hop).collect();
    let mut out = vec![0.0; padded.len() + frame];
    let mut norm = vec![0.0; padded.len() + frame];
    let w2: Vec<f64> = window.iter().map(|w| w * w).collect();
    let mut total_power = 0.0;
    let mut partial_power = 0.0;
    let mut peak_count = 0usize;
    let table = gauss_table();
    let table_len = table.len();
    let mut table_pos = rng.randrange(table_len);
    for &s in &starts {
        let mut spec: Vec<Cplx> = (0..frame)
            .map(|i| Cplx::new(padded[s + i] * window[i], 0.0))
            .collect();
        fft(&mut spec, false);
        let mag: Vec<f64> = spec[..bins].iter().map(|c| c.abs()).collect();
        let peaks = peak_bins(&mag, frame, top_k);
        peak_count += peaks.len();
        let mut keep = vec![false; bins];
        for &b in &peaks {
            keep[b] = true;
            if b > 0 {
                keep[b - 1] = true;
            }
            if b < bins - 1 {
                keep[b + 1] = true;
            }
        }
        let mut resid_power = [0.0; RESIDUAL_BANDS];
        let mut resid_count = [0usize; RESIDUAL_BANDS];
        for b in 0..bins {
            let power = mag[b] * mag[b];
            total_power += power;
            if keep[b] {
                partial_power += power;
            } else {
                resid_power[band_ids[b]] += power;
                resid_count[band_ids[b]] += 1;
            }
        }
        let band_rms: Vec<f64> = (0..RESIDUAL_BANDS)
            .map(|i| {
                if resid_count[i] > 0 {
                    (resid_power[i] / resid_count[i] as f64).sqrt()
                } else {
                    0.0
                }
            })
            .collect();
        let mut noise_spec = vec![Cplx::default(); bins];
        let mut noise_power = [0.0; RESIDUAL_BANDS];
        for b in 0..bins {
            if !keep[b] {
                let next = if table_pos + 1 >= table_len { 0 } else { table_pos + 1 };
                let value = Cplx::new(table[table_pos], table[next]);
                table_pos += 2;
                if table_pos >= table_len {
                    table_pos -= table_len;
                }
                noise_spec[b] = value;
                noise_power[band_ids[b]] += value.re * value.re + value.im * value.im;
            }
        }
        let scale: Vec<f64> = (0..RESIDUAL_BANDS)
            .map(|i| {
                if resid_count[i] > 0 && noise_power[i] > 0.0 {
                    band_rms[i] / (noise_power[i] / resid_count[i] as f64).sqrt()
                } else {
                    0.0
                }
            })
            .collect();
        let mut out_spec = vec![Cplx::default(); frame];
        for b in 0..bins {
            let value = if keep[b] {
                spec[b]
            } else {
                noise_spec[b].scale(scale[band_ids[b]])
            };
            out_spec[b] = value;
            if b > 0 && b < frame / 2 {
                out_spec[frame - b] = value.conj();
            }
        }
        fft(&mut out_spec, true);
        for i in 0..frame {
            out[s + i] += out_spec[i].re * window[i];
            norm[s + i] += w2[i];
        }
    }
    let result: Vec<f64> = (frame..frame + samples.len())
        .map(|i| if norm[i] > 1e-8 { out[i] / norm[i] } else { 0.0 })
        .collect();
    (
        result,
        ChanStats {
            frames: starts.len(),
            mean_partials: if starts.is_empty() {
                0.0
            } else {
                peak_count as f64 / starts.len() as f64
            },
            partial_energy_frac: if total_power > 0.0 {
                partial_power / total_power
            } else {
                0.0
            },
        },
    )
}

#[derive(Clone, Debug)]
pub struct PartialsStats {
    pub mean_partials: Option<f64>,
    pub partial_energy_frac: Option<f64>,
    pub decoder_gain_db: Option<f64>,
    pub adaptive_blocks: usize,
    pub short_blocks: usize,
    pub long_blocks: usize,
}

fn gain_match(
    left: &[f64],
    right: &[f64],
    out_l: &mut [f64],
    out_r: &mut [f64],
) -> f64 {
    let in_power: f64 = left.iter().chain(right).map(|v| v * v).sum();
    let out_power: f64 = out_l.iter().chain(out_r.iter()).map(|v| v * v).sum();
    let gain = if out_power > 0.0 {
        (in_power / out_power).sqrt()
    } else {
        1.0
    };
    if gain != 1.0 {
        for v in out_l.iter_mut().chain(out_r.iter_mut()) {
            *v *= gain;
        }
    }
    gain
}

pub fn partials_stereo(
    left: &[f64],
    right: &[f64],
    seed: u64,
    frame: usize,
    hop: usize,
    top_k: usize,
) -> (Vec<f64>, Vec<f64>, PartialsStats) {
    let window = hann(frame);
    let bids = band_ids(frame);
    let mut rng = PyRandom::new(seed);
    let (mut out_l, sl) = reconstruct_channel(left, &window, &bids, &mut rng, frame, hop, top_k);
    let (mut out_r, sr) = reconstruct_channel(right, &window, &bids, &mut rng, frame, hop, top_k);
    let gain = gain_match(left, right, &mut out_l, &mut out_r);
    let _ = sl.frames;
    (
        out_l,
        out_r,
        PartialsStats {
            mean_partials: Some(crate::round_dp(
                (sl.mean_partials + sr.mean_partials) / 2.0,
                1,
            )),
            partial_energy_frac: Some(crate::round_dp(
                (sl.partial_energy_frac + sr.partial_energy_frac) / 2.0,
                4,
            )),
            decoder_gain_db: if gain > 0.0 {
                Some(crate::round_dp(20.0 * gain.log10(), 2))
            } else {
                None
            },
            adaptive_blocks: 0,
            short_blocks: 0,
            long_blocks: 0,
        },
    )
}

pub fn partials_adaptive(
    left: &[f64],
    right: &[f64],
    seed: u64,
) -> (Vec<f64>, Vec<f64>, PartialsStats) {
    let n = left.len();
    let mut out_l = vec![0.0; n];
    let mut out_r = vec![0.0; n];
    let mut weight = vec![0.0; n];
    let mut choices: Vec<&str> = Vec::new();
    let mut stats_list: Vec<PartialsStats> = Vec::new();
    let mut index = 0usize;
    let mut start = 0usize;
    while start < n {
        let lo = start.saturating_sub(ADAPTIVE_CONTEXT);
        let hi = (start + ADAPTIVE_BLOCK + ADAPTIVE_CONTEXT).min(n);
        let keep = ADAPTIVE_BLOCK.min(n - start);
        let body_lo = start - lo;
        let mut best: Option<(f64, &str, Vec<f64>, Vec<f64>, PartialsStats)> = None;
        for (name, frame, hop, top_k) in [
            ("long", STEREO_FRAME, STEREO_HOP, STEREO_TOP_K),
            ("short", SHORT_FRAME, SHORT_HOP, SHORT_TOP_K),
        ] {
            let (rec_l, rec_r, st) = partials_stereo(
                &left[lo..hi],
                &right[lo..hi],
                seed + index as u64,
                frame,
                hop,
                top_k,
            );
            let err: f64 = (0..keep)
                .map(|i| {
                    (left[start + i] - rec_l[body_lo + i]).powi(2)
                        + (right[start + i] - rec_r[body_lo + i]).powi(2)
                })
                .sum();
            if best.as_ref().map_or(true, |(e, ..)| err < *e) {
                best = Some((err, name, rec_l, rec_r, st));
            }
        }
        let (_, choice, rec_l, rec_r, st) = best.unwrap();
        choices.push(choice);
        stats_list.push(st);
        for i in 0..keep {
            let mut w = 1.0;
            if start > 0 && i < ADAPTIVE_XFADE {
                w *= 0.5 - 0.5 * (std::f64::consts::PI * i as f64 / ADAPTIVE_XFADE as f64).cos();
            }
            if start + ADAPTIVE_BLOCK < n && i >= keep - ADAPTIVE_XFADE {
                let j = i - (keep - ADAPTIVE_XFADE);
                w *= 0.5 + 0.5 * (std::f64::consts::PI * j as f64 / ADAPTIVE_XFADE as f64).cos();
            }
            out_l[start + i] += rec_l[body_lo + i] * w;
            out_r[start + i] += rec_r[body_lo + i] * w;
            weight[start + i] += w;
        }
        index += 1;
        start += ADAPTIVE_BLOCK;
    }
    for i in 0..n {
        if weight[i] > 1e-8 {
            out_l[i] /= weight[i];
            out_r[i] /= weight[i];
        } else {
            out_l[i] = 0.0;
            out_r[i] = 0.0;
        }
    }
    let gain = gain_match(left, right, &mut out_l, &mut out_r);
    let mean = |f: fn(&PartialsStats) -> Option<f64>| -> Option<f64> {
        if stats_list.is_empty() {
            None
        } else {
            Some(stats_list.iter().filter_map(f).sum::<f64>() / stats_list.len() as f64)
        }
    };
    (
        out_l,
        out_r,
        PartialsStats {
            mean_partials: mean(|s| s.mean_partials).map(|v| crate::round_dp(v, 1)),
            partial_energy_frac: mean(|s| s.partial_energy_frac)
                .map(|v| crate::round_dp(v, 4)),
            decoder_gain_db: if gain > 0.0 {
                Some(crate::round_dp(20.0 * gain.log10(), 2))
            } else {
                None
            },
            adaptive_blocks: choices.len(),
            short_blocks: choices.iter().filter(|c| **c == "short").count(),
            long_blocks: choices.iter().filter(|c| **c == "long").count(),
        },
    )
}

/// Block processing identical to partials_audio_file.
pub fn partials_blocked(left: &[f64], right: &[f64]) -> (Vec<f64>, Vec<f64>, PartialsStats) {
    let block = 30 * STEREO_SR;
    let mut out_l = Vec::new();
    let mut out_r = Vec::new();
    let mut stats: Vec<PartialsStats> = Vec::new();
    let mut index = 0usize;
    let mut start = 0usize;
    while start < left.len() {
        let lo = start.saturating_sub(STEREO_FRAME);
        let hi = (start + block + STEREO_FRAME).min(left.len());
        let (rec_l, rec_r, st) =
            partials_adaptive(&left[lo..hi], &right[lo..hi], SEED + index as u64);
        stats.push(st);
        let keep_lo = start - lo;
        let keep = block.min(left.len() - start);
        out_l.extend_from_slice(&rec_l[keep_lo..keep_lo + keep]);
        out_r.extend_from_slice(&rec_r[keep_lo..keep_lo + keep]);
        index += 1;
        start += block;
    }
    let agg = PartialsStats {
        mean_partials: if stats.is_empty() {
            None
        } else {
            Some(crate::round_dp(
                stats.iter().filter_map(|s| s.mean_partials).sum::<f64>() / stats.len() as f64,
                1,
            ))
        },
        partial_energy_frac: if stats.is_empty() {
            None
        } else {
            Some(crate::round_dp(
                stats.iter().filter_map(|s| s.partial_energy_frac).sum::<f64>()
                    / stats.len() as f64,
                4,
            ))
        },
        decoder_gain_db: None,
        adaptive_blocks: stats.iter().map(|s| s.adaptive_blocks).sum(),
        short_blocks: stats.iter().map(|s| s.short_blocks).sum(),
        long_blocks: stats.iter().map(|s| s.long_blocks).sum(),
    };
    (out_l, out_r, agg)
}

// ---------- .ttp saved partials ----------
pub type TtpFrame = (Vec<usize>, Vec<Cplx>, Vec<f64>);
pub struct TtpBlock {
    pub name: String,
    pub lo: usize,
    pub hi: usize,
    pub frames_l: Vec<TtpFrame>,
    pub frames_r: Vec<TtpFrame>,
}
pub struct TtpData {
    pub n: usize,
    pub seed: u64,
    pub gain: f64,
    pub blocks: Vec<TtpBlock>,
}

fn config(name: &str) -> (usize, usize, usize) {
    if name == "short" {
        (SHORT_FRAME, SHORT_HOP, SHORT_TOP_K)
    } else {
        (STEREO_FRAME, STEREO_HOP, STEREO_TOP_K)
    }
}

fn encode_channel(samples: &[f64], frame: usize, hop: usize, top_k: usize) -> Vec<TtpFrame> {
    let bins = frame / 2 + 1;
    let window = hann(frame);
    let bids = band_ids(frame);
    let mut padded = vec![0.0; frame];
    padded.extend_from_slice(samples);
    padded.extend(vec![0.0; frame]);
    let mut frames = Vec::new();
    let mut spec = vec![Cplx::default(); frame];
    let mut mag = vec![0.0; bins];
    let mut keep = vec![false; bins];
    let mut s = 0usize;
    while s + frame <= padded.len() {
        for i in 0..frame {
            spec[i] = Cplx::new(padded[s + i] * window[i], 0.0);
        }
        fft(&mut spec, false);
        for i in 0..bins {
            mag[i] = spec[i].abs();
        }
        let mut peaks = peak_bins(&mag, frame, top_k);
        peaks.sort_unstable();
        keep.iter_mut().for_each(|k| *k = false);
        for &b in &peaks {
            keep[b] = true;
            keep[b - 1] = true;
            if b < bins - 1 {
                keep[b + 1] = true;
            }
        }
        let mut resid_power = [0.0; RESIDUAL_BANDS];
        let mut resid_count = [0usize; RESIDUAL_BANDS];
        for b in 0..bins {
            if !keep[b] {
                resid_power[bids[b]] += mag[b] * mag[b];
                resid_count[bids[b]] += 1;
            }
        }
        let band_rms: Vec<f64> = (0..RESIDUAL_BANDS)
            .map(|i| {
                if resid_count[i] > 0 {
                    (resid_power[i] / resid_count[i] as f64).sqrt()
                } else {
                    0.0
                }
            })
            .collect();
        let mut values = Vec::with_capacity(peaks.len() * 3);
        for &b in &peaks {
            values.extend([spec[b - 1], spec[b], spec[b + 1]]);
        }
        frames.push((peaks, values, band_rms));
        s += hop;
    }
    frames
}

fn decode_channel(frames: &[TtpFrame], n: usize, frame: usize, hop: usize, seed: u64) -> Vec<f64> {
    let bins = frame / 2 + 1;
    let window = hann(frame);
    let w2: Vec<f64> = window.iter().map(|w| w * w).collect();
    let bids = band_ids(frame);
    let table = gauss_table();
    let table_len = table.len();
    let mut table_pos = PyRandom::new(seed).randrange(table_len);
    let padded_len = n + 2 * frame;
    let mut out = vec![0.0; padded_len + frame];
    let mut norm = vec![0.0; padded_len + frame];
    let starts: Vec<usize> = (0..=padded_len - frame).step_by(hop).collect();
    let mut keep = vec![false; bins];
    let mut noise_spec = vec![Cplx::default(); bins];
    let mut out_spec = vec![Cplx::default(); frame];
    for (fi, (peaks, values, band_rms)) in frames.iter().enumerate() {
        if fi >= starts.len() {
            break;
        }
        let s = starts[fi];
        keep.iter_mut().for_each(|k| *k = false);
        for &b in peaks {
            keep[b] = true;
            keep[b - 1] = true;
            if b < bins - 1 {
                keep[b + 1] = true;
            }
        }
        let mut resid_count = [0usize; RESIDUAL_BANDS];
        for b in 0..bins {
            if !keep[b] {
                resid_count[bids[b]] += 1;
            }
        }
        noise_spec.iter_mut().for_each(|v| *v = Cplx::default());
        let mut noise_power = [0.0; RESIDUAL_BANDS];
        for b in 0..bins {
            if !keep[b] {
                let value = Cplx::new(table[table_pos], table[(table_pos + 1) % table_len]);
                table_pos = (table_pos + 2) % table_len;
                noise_spec[b] = value;
                noise_power[bids[b]] += value.re * value.re + value.im * value.im;
            }
        }
        let scale: Vec<f64> = (0..RESIDUAL_BANDS)
            .map(|i| {
                if resid_count[i] > 0 && noise_power[i] > 0.0 {
                    band_rms[i] / (noise_power[i] / resid_count[i] as f64).sqrt()
                } else {
                    0.0
                }
            })
            .collect();
        out_spec.iter_mut().for_each(|v| *v = Cplx::default());
        for b in 0..bins {
            if !keep[b] {
                let value = noise_spec[b].scale(scale[bids[b]]);
                out_spec[b] = value;
                if b > 0 && b < frame / 2 {
                    out_spec[frame - b] = value.conj();
                }
            }
        }
        for (i, &b) in peaks.iter().enumerate() {
            for (j, bin_index) in [b - 1, b, b + 1].iter().enumerate() {
                let value = values[3 * i + j];
                out_spec[*bin_index] = value;
                if *bin_index > 0 && *bin_index < frame / 2 {
                    out_spec[frame - bin_index] = value.conj();
                }
            }
        }
        fft(&mut out_spec, true);
        for i in 0..frame {
            out[s + i] += out_spec[i].re * window[i];
            norm[s + i] += w2[i];
        }
    }
    (frame..frame + n)
        .map(|i| if norm[i] > 1e-8 { out[i] / norm[i] } else { 0.0 })
        .collect()
}

pub fn encode_partials(left: &[f64], right: &[f64], seed: u64) -> TtpData {
    let n = left.len();
    let mut blocks = Vec::new();
    let mut index = 0usize;
    let mut start = 0usize;
    while start < n {
        let lo = start.saturating_sub(ADAPTIVE_CONTEXT);
        let hi = (start + ADAPTIVE_BLOCK + ADAPTIVE_CONTEXT).min(n);
        let keep = ADAPTIVE_BLOCK.min(n - start);
        let body = start - lo;
        let mut best: Option<(f64, TtpBlock)> = None;
        for name in ["long", "short"] {
            let (frame, hop, top_k) = config(name);
            let frames_l = encode_channel(&left[lo..hi], frame, hop, top_k);
            let frames_r = encode_channel(&right[lo..hi], frame, hop, top_k);
            let rec_l = decode_channel(&frames_l, hi - lo, frame, hop, seed + index as u64);
            let rec_r = decode_channel(&frames_r, hi - lo, frame, hop, seed + index as u64 + 999);
            let err: f64 = (0..keep)
                .map(|i| {
                    (left[start + i] - rec_l[body + i]).powi(2)
                        + (right[start + i] - rec_r[body + i]).powi(2)
                })
                .sum();
            if best.as_ref().map_or(true, |(e, _)| err < *e) {
                best = Some((
                    err,
                    TtpBlock {
                        name: name.to_string(),
                        lo,
                        hi,
                        frames_l,
                        frames_r,
                    },
                ));
            }
        }
        blocks.push(best.unwrap().1);
        index += 1;
        start += ADAPTIVE_BLOCK;
    }
    let mut data = TtpData {
        n,
        seed,
        gain: 1.0,
        blocks,
    };
    let (rec_l, rec_r) = decode_partials(&data);
    let in_power: f64 = left.iter().chain(right).map(|v| v * v).sum();
    let out_power: f64 = rec_l.iter().chain(&rec_r).map(|v| v * v).sum();
    data.gain = if out_power > 0.0 {
        (in_power / out_power).sqrt()
    } else {
        1.0
    };
    data
}


/// Frozen .ttp frame-choice rule (owner ruling 2026-12-16, bundle):
/// per 1 s block, spectral flux + envelope CV on the block body
/// (mono mix). Long only for stationary blocks; short otherwise.
/// Thresholds frozen in MANIFEST.json; changing them is a manifest
/// amendment + rehash before seed.
pub const FRAME_FLUX_MAX_LONG: f64 = 0.01;
pub const FRAME_ENV_CV_MAX_LONG: f64 = 0.35;
pub const FRAME_CENTROID_MAX_LONG_HZ: f64 = 250.0;

pub struct FrameChoice {
    pub name: &'static str,
    pub flux: f64,
    pub env_cv: f64,
    pub centroid_hz: f64,
}

pub fn frame_choice(left: &[f64], right: &[f64]) -> FrameChoice {
    let n = left.len().min(right.len());
    if n == 0 {
        return FrameChoice { name: "long", flux: 0.0, env_cv: 0.0, centroid_hz: 0.0 };
    }
    let mono: Vec<f64> = (0..n).map(|i| (left[i] + right[i]) * 0.5).collect();
    // Envelope CV, 10 ms frames (441 samples at 44.1 kHz).
    let w = 441usize;
    let mut env = Vec::new();
    let mut st = 0usize;
    while st + w <= n {
        env.push((mono[st..st + w].iter().map(|v| v * v).sum::<f64>() / w as f64 + 1e-18).sqrt());
        st += w;
    }
    let env_cv = if env.is_empty() {
        0.0
    } else {
        let mean = env.iter().sum::<f64>() / env.len() as f64;
        if mean == 0.0 {
            0.0
        } else {
            let var = env.iter().map(|e| (e - mean) * (e - mean)).sum::<f64>() / env.len() as f64;
            var.sqrt() / mean
        }
    };
    // Spectral flux: 2048 FFT, hop 1024, Hann; mean normalised
    // magnitude change between consecutive frames.
    let frame = 2048usize;
    let hop = 1024usize;
    let window = hann(frame);
    let bins = frame / 2 + 1;
    let mut prev: Option<Vec<f64>> = None;
    let (mut flux_sum, mut flux_n) = (0.0f64, 0usize);
    let (mut cent_num, mut cent_den) = (0.0f64, 0.0f64);
    let mut s = 0usize;
    while s + frame <= n {
        let mut spec: Vec<Cplx> = (0..frame)
            .map(|i| Cplx::new(mono[s + i] * window[i], 0.0))
            .collect();
        fft(&mut spec, false);
        let mag: Vec<f64> = spec[..bins].iter().map(|c| c.abs()).collect();
        for (b, m) in mag.iter().enumerate() {
            let p = m * m;
            cent_num += p * (b as f64 * 44100.0 / frame as f64);
            cent_den += p;
        }
        for (b, m) in mag.iter().enumerate() {
            let p = m * m;
            cent_num += p * (b as f64 * 44100.0 / frame as f64);
            cent_den += p;
        }
        if let Some(p) = &prev {
            let denom: f64 = mag.iter().sum::<f64>() + p.iter().sum::<f64>();
            if denom > 0.0 {
                let diff: f64 = mag.iter().zip(p).map(|(a, b)| (a - b).abs()).sum();
                flux_sum += diff / denom;
                flux_n += 1;
            }
        }
        prev = Some(mag);
        s += hop;
    }
    let flux = if flux_n > 0 { flux_sum / flux_n as f64 } else { 0.0 };
    let centroid_hz = if cent_den > 0.0 { cent_num / cent_den } else { 0.0 };
    // Long only for stationary low-centroid blocks (hum-like, where
    // trial decoding historically wins long); stationary pad/stepped
    // blocks reconstruct better short (declared-fixture agreement).
    let name = if flux <= FRAME_FLUX_MAX_LONG
        && env_cv <= FRAME_ENV_CV_MAX_LONG
        && centroid_hz <= FRAME_CENTROID_MAX_LONG_HZ
    {
        "long"
    } else {
        "short"
    };
    FrameChoice { name, flux, env_cv, centroid_hz }
}

/// Bundle .ttp encode: frozen frame choice per block, chosen
/// config only, no trial decode, gain left 1.0 (caller decodes
/// the quantized round-trip once for gain + NPC).
pub fn encode_partials_bundle(
    left: &[f64],
    right: &[f64],
    seed: u64,
) -> (TtpData, Vec<FrameChoice>) {
    let n = left.len();
    let mut blocks = Vec::new();
    let mut choices = Vec::new();
    let mut start = 0usize;
    while start < n {
        let lo = start.saturating_sub(ADAPTIVE_CONTEXT);
        let hi = (start + ADAPTIVE_BLOCK + ADAPTIVE_CONTEXT).min(n);
        let keep = ADAPTIVE_BLOCK.min(n - start);
        let choice = frame_choice(&left[start..start + keep], &right[start..start + keep]);
        let (frame, hop, top_k) = config(choice.name);
        let frames_l = encode_channel(&left[lo..hi], frame, hop, top_k);
        let frames_r = encode_channel(&right[lo..hi], frame, hop, top_k);
        blocks.push(TtpBlock {
            name: choice.name.to_string(),
            lo,
            hi,
            frames_l,
            frames_r,
        });
        choices.push(choice);
        start += ADAPTIVE_BLOCK;
    }
    (TtpData { n, seed, gain: 1.0, blocks }, choices)
}

pub fn decode_partials(data: &TtpData) -> (Vec<f64>, Vec<f64>) {
    let n = data.n;
    let mut out_l = vec![0.0; n];
    let mut out_r = vec![0.0; n];
    let mut weight = vec![0.0; n];
    for (index, block) in data.blocks.iter().enumerate() {
        let (frame, hop, _) = config(&block.name);
        let start = index * ADAPTIVE_BLOCK;
        let keep = ADAPTIVE_BLOCK.min(n - start);
        let body = start - block.lo;
        let rec_l = decode_channel(
            &block.frames_l,
            block.hi - block.lo,
            frame,
            hop,
            data.seed + index as u64,
        );
        let rec_r = decode_channel(
            &block.frames_r,
            block.hi - block.lo,
            frame,
            hop,
            data.seed + index as u64 + 999,
        );
        for i in 0..keep {
            let mut w = 1.0;
            if start > 0 && i < ADAPTIVE_XFADE {
                w *= 0.5 - 0.5 * (std::f64::consts::PI * i as f64 / ADAPTIVE_XFADE as f64).cos();
            }
            if start + ADAPTIVE_BLOCK < n && i >= keep - ADAPTIVE_XFADE {
                let j = i - (keep - ADAPTIVE_XFADE);
                w *= 0.5 + 0.5 * (std::f64::consts::PI * j as f64 / ADAPTIVE_XFADE as f64).cos();
            }
            out_l[start + i] += rec_l[body + i] * w;
            out_r[start + i] += rec_r[body + i] * w;
            weight[start + i] += w;
        }
    }
    for i in 0..n {
        if weight[i] > 1e-8 {
            out_l[i] = out_l[i] / weight[i] * data.gain;
            out_r[i] = out_r[i] / weight[i] * data.gain;
        } else {
            out_l[i] = 0.0;
            out_r[i] = 0.0;
        }
    }
    (out_l, out_r)
}

fn quantize_byte(ratio: f64) -> u8 {
    if ratio <= 0.0 {
        return 0;
    }
    let scaled = (ratio.log10() + 4.0) / 4.0;
    (255.0 * scaled).round_ties_even().clamp(0.0, 255.0) as u8
}
fn dequantize_byte(byte: u8) -> f64 {
    10f64.powf(byte as f64 / 255.0 * 4.0 - 4.0)
}

/// zlib stream with stored blocks (valid, Python-loadable).
fn zlib_store(data: &[u8]) -> Vec<u8> {
    let mut out = vec![0x78u8, 0x01];
    if data.is_empty() {
        out.extend([1, 0, 0, 0xff, 0xff]);
    }
    for (i, chunk) in data.chunks(65535).enumerate() {
        let last = (i + 1) * 65535 >= data.len();
        out.push(if last { 1 } else { 0 });
        let len = chunk.len() as u16;
        out.extend(len.to_le_bytes());
        out.extend((!len).to_le_bytes());
        out.extend_from_slice(chunk);
    }
    let mut a: u32 = 1;
    let mut b: u32 = 0;
    for &byte in data {
        a = (a + byte as u32) % 65521;
        b = (b + a) % 65521;
    }
    out.extend(((b << 16) | a).to_be_bytes());
    out
}


/// In-memory .ttp quantization round-trip: exactly the transform
/// save_partials + load_partials applies (frame_max f32, amp/phase
/// bytes, neighbour i8 ratios, band bytes), without file bytes.
/// NPC provenance preserved: decode consumes only stored values.
pub fn quantize_partials(data: &TtpData) -> TtpData {
    quantize_partials_with_body(data).0
}

/// Single pass: quantized data + .ttp body bytes (identical to
/// save_partials body), so bundle saves without re-quantizing.
pub fn quantize_partials_with_body(data: &TtpData) -> (TtpData, Vec<u8>) {
    let mut body: Vec<u8> = Vec::new();
    let mut blocks = Vec::new();
    for block in &data.blocks {
        let mut channels: Vec<Vec<TtpFrame>> = Vec::new();
        for frames in [&block.frames_l, &block.frames_r] {
            let mut qframes = Vec::new();
            for (peaks, values, band_rms) in frames {
                let peak_values: Vec<Cplx> =
                    values.iter().skip(1).step_by(3).copied().collect();
                let amps: Vec<f64> = peak_values.iter().map(|v| v.abs()).collect();
                let frame_max = amps.iter().cloned().fold(0.0f64, f64::max);
                let frame_max = if amps.is_empty() { 1.0 } else { frame_max };
                let frame_max_q = frame_max as f32 as f64;
                body.extend((frame_max as f32).to_le_bytes());
                for &pk in peaks {
                    body.extend((pk as i16).to_le_bytes());
                }
                let amp_bytes: Vec<u8> = amps
                    .iter()
                    .map(|&amp| {
                        quantize_byte(if frame_max != 0.0 { amp / frame_max } else { 0.0 })
                    })
                    .collect();
                body.extend_from_slice(&amp_bytes);
                let amps_q: Vec<f64> = amp_bytes
                    .iter()
                    .map(|&b| frame_max_q * dequantize_byte(b))
                    .collect();
                let phase_bytes: Vec<u8> = peak_values
                    .iter()
                    .map(|v| {
                        let phase = v.im.atan2(v.re);
                        ((phase + std::f64::consts::PI) / (2.0 * std::f64::consts::PI)
                            * 255.0)
                            .round_ties_even()
                            .clamp(0.0, 255.0) as u8
                    })
                    .collect();
                body.extend_from_slice(&phase_bytes);
                let peak_q: Vec<Cplx> = phase_bytes
                    .iter()
                    .enumerate()
                    .map(|(i, &byte)| {
                        let phase_q = byte as f64 / 255.0 * 2.0 * std::f64::consts::PI
                            - std::f64::consts::PI;
                        Cplx::new(phase_q.cos(), phase_q.sin()).scale(amps_q[i])
                    })
                    .collect();
                let mut values_q = vec![Cplx::default(); 3 * peaks.len()];
                for i in 0..peaks.len() {
                    values_q[3 * i + 1] = peak_q[i];
                    for j in [0usize, 2] {
                        let denom = peak_values[i];
                        let ratio = if denom.re != 0.0 || denom.im != 0.0 {
                            let d = denom.re * denom.re + denom.im * denom.im;
                            let num = values[3 * i + j] * denom.conj();
                            Cplx::new(num.re / d, num.im / d)
                        } else {
                            values[3 * i + j]
                        };
                        let real = (ratio.re * 64.0).round_ties_even().clamp(-127.0, 127.0);
                        let imag = (ratio.im * 64.0).round_ties_even().clamp(-127.0, 127.0);
                        body.push(real as i8 as u8);
                        body.push(imag as i8 as u8);
                        values_q[3 * i + j] =
                            peak_q[i] * Cplx::new(real / 64.0, imag / 64.0);
                    }
                }
                let band_max = band_rms.iter().cloned().fold(0.0f64, f64::max);
                let band_max = if band_rms.is_empty() { 1.0 } else { band_max };
                let band_max_q = band_max as f32 as f64;
                body.extend((band_max as f32).to_le_bytes());
                let band_bytes: Vec<u8> = band_rms
                    .iter()
                    .map(|&level| {
                        quantize_byte(if band_max != 0.0 { level / band_max } else { 0.0 })
                    })
                    .collect();
                body.extend_from_slice(&band_bytes);
                let band_q: Vec<f64> = band_bytes
                    .iter()
                    .map(|&b| band_max_q * dequantize_byte(b))
                    .collect();
                qframes.push((peaks.clone(), values_q, band_q));
            }
            channels.push(qframes);
        }
        let mut it = channels.into_iter();
        blocks.push(TtpBlock {
            name: block.name.clone(),
            lo: block.lo,
            hi: block.hi,
            frames_l: it.next().unwrap(),
            frames_r: it.next().unwrap(),
        });
    }
    (
        TtpData { n: data.n, seed: data.seed, gain: data.gain, blocks },
        body,
    )
}

pub fn save_partials(data: &TtpData) -> Vec<u8> {
    let blocks_json: Vec<String> = data
        .blocks
        .iter()
        .map(|b| {
            format!(
                "{{\"frame\": \"{}\", \"lo\": {}, \"hi\": {}, \"peaks_l\": [{}], \"peaks_r\": [{}]}}",
                b.name,
                b.lo,
                b.hi,
                b.frames_l.iter().map(|f| f.0.len().to_string()).collect::<Vec<_>>().join(", "),
                b.frames_r.iter().map(|f| f.0.len().to_string()).collect::<Vec<_>>().join(", ")
            )
        })
        .collect();
    let header = format!(
        "{{\"format\": \"tinytunes-partials\", \"version\": 2, \"sample_rate\": {}, \"n\": {}, \"seed\": {}, \"gain\": {}, \"residual_bands\": {}, \"blocks\": [{}]}}\n",
        STEREO_SR,
        data.n,
        data.seed,
        data.gain,
        RESIDUAL_BANDS,
        blocks_json.join(", ")
    );
    let mut body: Vec<u8> = Vec::new();
    for block in &data.blocks {
        for frames in [&block.frames_l, &block.frames_r] {
            for (peaks, values, band_rms) in frames {
                let peak_values: Vec<Cplx> = values.iter().skip(1).step_by(3).copied().collect();
                let amps: Vec<f64> = peak_values.iter().map(|v| v.abs()).collect();
                let frame_max = amps.iter().cloned().fold(0.0f64, f64::max);
                let frame_max = if amps.is_empty() { 1.0 } else { frame_max };
                body.extend((frame_max as f32).to_le_bytes());
                for &p in peaks {
                    body.extend((p as i16).to_le_bytes());
                }
                for &amp in &amps {
                    body.push(quantize_byte(if frame_max != 0.0 { amp / frame_max } else { 0.0 }));
                }
                for v in &peak_values {
                    let phase = v.im.atan2(v.re);
                    body.push(
                        ((phase + std::f64::consts::PI) / (2.0 * std::f64::consts::PI) * 255.0)
                            .round_ties_even()
                            .clamp(0.0, 255.0) as u8,
                    );
                }
                for i in 0..peaks.len() {
                    for j in [0usize, 2] {
                        let denom = peak_values[i];
                        let ratio = if denom.re != 0.0 || denom.im != 0.0 {
                            let d = denom.re * denom.re + denom.im * denom.im;
                            let num = values[3 * i + j] * denom.conj();
                            Cplx::new(num.re / d, num.im / d)
                        } else {
                            values[3 * i + j]
                        };
                        body.push((ratio.re * 64.0).round_ties_even().clamp(-127.0, 127.0) as i8 as u8);
                        body.push((ratio.im * 64.0).round_ties_even().clamp(-127.0, 127.0) as i8 as u8);
                    }
                }
                let band_max = band_rms.iter().cloned().fold(0.0f64, f64::max);
                let band_max = if band_rms.is_empty() { 1.0 } else { band_max };
                body.extend((band_max as f32).to_le_bytes());
                for &level in band_rms {
                    body.push(quantize_byte(if band_max != 0.0 { level / band_max } else { 0.0 }));
                }
            }
        }
    }
    let mut out = header.into_bytes();
    out.extend(zlib_store(&body));
    out
}

/// save_partials with a precomputed body (identical bytes).
pub fn save_partials_with_body(data: &TtpData, body: &[u8]) -> Vec<u8> {
    let blocks_json: Vec<String> = data
        .blocks
        .iter()
        .map(|b| {
            format!(
                "{{\"frame\": \"{}\", \"lo\": {}, \"hi\": {}, \"peaks_l\": [{}], \"peaks_r\": [{}]}}",
                b.name,
                b.lo,
                b.hi,
                b.frames_l.iter().map(|f| f.0.len().to_string()).collect::<Vec<_>>().join(", "),
                b.frames_r.iter().map(|f| f.0.len().to_string()).collect::<Vec<_>>().join(", ")
            )
        })
        .collect();
    let header = format!(
        "{{\"format\": \"tinytunes-partials\", \"version\": 2, \"sample_rate\": {}, \"n\": {}, \"seed\": {}, \"gain\": {}, \"residual_bands\": {}, \"blocks\": [{}]}}\n",
        STEREO_SR, data.n, data.seed, data.gain, RESIDUAL_BANDS,
        blocks_json.join(", ")
    );
    let mut out = header.into_bytes();
    out.extend(zlib_store(body));
    out
}

// Minimal header field extraction (header is our own format).
fn header_int(header: &str, key: &str) -> Option<i64> {
    let pat = format!("\"{}\":", key);
    let pos = header.find(&pat)? + pat.len();
    let rest = header[pos..].trim_start();
    let end = rest.find(|c: char| !(c.is_ascii_digit() || c == '-'))?;
    rest[..end].parse().ok()
}
fn header_float(header: &str, key: &str) -> Option<f64> {
    let pat = format!("\"{}\":", key);
    let pos = header.find(&pat)? + pat.len();
    let rest = header[pos..].trim_start();
    let end = rest
        .find(|c: char| !(c.is_ascii_digit() || matches!(c, '-' | '.' | 'e' | 'E' | '+')))
        .unwrap_or(rest.len());
    rest[..end].parse().ok()
}

pub fn load_partials(bytes: &[u8]) -> Result<TtpData, String> {
    let nl = bytes.iter().position(|&b| b == b'\n').ok_or("no header")?;
    let header = String::from_utf8_lossy(&bytes[..nl]).to_string();
    if !header.contains("\"tinytunes-partials\"") {
        return Err("not a tinytunes-partials (.ttp) file".into());
    }
    let body = inflate_zlib(&bytes[nl + 1..])?;
    let version = header_int(&header, "version").unwrap_or(1);
    // Parse blocks array entries in order.
    let mut blocks_meta: Vec<(String, usize, usize, Vec<usize>, Vec<usize>)> = Vec::new();
    let mut rest = header.as_str();
    while let Some(pos) = rest.find("\"frame\":") {
        rest = &rest[pos..];
        let name = if rest[..40.min(rest.len())].contains("\"short\"") {
            "short"
        } else {
            "long"
        }
        .to_string();
        let lo = header_int(rest, "lo").unwrap_or(0) as usize;
        let hi = header_int(rest, "hi").unwrap_or(0) as usize;
        let parse_list = |s: &str, key: &str| -> Vec<usize> {
            let pat = format!("\"{}\": [", key);
            if let Some(p) = s.find(&pat) {
                let after = &s[p + pat.len()..];
                if let Some(e) = after.find(']') {
                    return after[..e]
                        .split(',')
                        .filter_map(|t| t.trim().parse().ok())
                        .collect();
                }
            }
            Vec::new()
        };
        let peaks_l = parse_list(rest, "peaks_l");
        let peaks_r = parse_list(rest, "peaks_r");
        blocks_meta.push((name, lo, hi, peaks_l, peaks_r));
        rest = &rest[8..];
    }
    let mut offset = 0usize;
    let mut blocks = Vec::new();
    for (name, lo, hi, peaks_l, peaks_r) in blocks_meta {
        let mut channels: Vec<Vec<TtpFrame>> = Vec::new();
        for counts in [&peaks_l, &peaks_r] {
            let mut frames = Vec::new();
            for &count in counts {
                if version >= 2 {
                    let frame_max =
                        f32::from_le_bytes(body[offset..offset + 4].try_into().unwrap()) as f64;
                    offset += 4;
                    let peaks: Vec<usize> = (0..count)
                        .map(|i| {
                            i16::from_le_bytes(
                                body[offset + 2 * i..offset + 2 * i + 2].try_into().unwrap(),
                            ) as usize
                        })
                        .collect();
                    offset += 2 * count;
                    let amps: Vec<f64> = (0..count)
                        .map(|i| frame_max * dequantize_byte(body[offset + i]))
                        .collect();
                    offset += count;
                    let mut peak_values = Vec::new();
                    for i in 0..count {
                        let phase = body[offset + i] as f64 / 255.0 * 2.0
                            * std::f64::consts::PI
                            - std::f64::consts::PI;
                        peak_values.push(Cplx::new(phase.cos(), phase.sin()).scale(amps[i]));
                    }
                    offset += count;
                    let mut values = vec![Cplx::default(); 3 * count];
                    for i in 0..count {
                        values[3 * i + 1] = peak_values[i];
                        for j in [0usize, 2] {
                            let real = body[offset] as i8 as f64;
                            let imag = body[offset + 1] as i8 as f64;
                            offset += 2;
                            values[3 * i + j] =
                                peak_values[i] * Cplx::new(real / 64.0, imag / 64.0);
                        }
                    }
                    let band_max =
                        f32::from_le_bytes(body[offset..offset + 4].try_into().unwrap()) as f64;
                    offset += 4;
                    let band: Vec<f64> = (0..RESIDUAL_BANDS)
                        .map(|i| band_max * dequantize_byte(body[offset + i]))
                        .collect();
                    offset += RESIDUAL_BANDS;
                    frames.push((peaks, values, band));
                } else {
                    let peaks: Vec<usize> = (0..count)
                        .map(|i| {
                            i16::from_le_bytes(
                                body[offset + 2 * i..offset + 2 * i + 2].try_into().unwrap(),
                            ) as usize
                        })
                        .collect();
                    offset += 2 * count;
                    let mut values = Vec::new();
                    for _ in 0..count * 3 {
                        let re =
                            f32::from_le_bytes(body[offset..offset + 4].try_into().unwrap()) as f64;
                        let im = f32::from_le_bytes(
                            body[offset + 4..offset + 8].try_into().unwrap(),
                        ) as f64;
                        offset += 8;
                        values.push(Cplx::new(re, im));
                    }
                    let band: Vec<f64> = (0..RESIDUAL_BANDS)
                        .map(|i| {
                            f32::from_le_bytes(
                                body[offset + 4 * i..offset + 4 * i + 4].try_into().unwrap(),
                            ) as f64
                        })
                        .collect();
                    offset += 4 * RESIDUAL_BANDS;
                    frames.push((peaks, values, band));
                }
            }
            channels.push(frames);
        }
        let frames_r = channels.pop().unwrap();
        let frames_l = channels.pop().unwrap();
        blocks.push(TtpBlock {
            name,
            lo,
            hi,
            frames_l,
            frames_r,
        });
    }
    Ok(TtpData {
        n: header_int(&header, "n").unwrap_or(0) as usize,
        seed: header_int(&header, "seed").unwrap_or(SEED as i64) as u64,
        gain: header_float(&header, "gain").unwrap_or(1.0),
        blocks,
    })
}

// ---------- inflate (RFC 1951) + zlib wrapper ----------
struct BitReader<'a> {
    data: &'a [u8],
    pos: usize,
    bit: u32,
}
impl<'a> BitReader<'a> {
    fn bits(&mut self, n: u32) -> Result<u32, String> {
        let mut v = 0u32;
        for i in 0..n {
            if self.pos >= self.data.len() {
                return Err("inflate: truncated".into());
            }
            let b = (self.data[self.pos] >> self.bit) & 1;
            v |= (b as u32) << i;
            self.bit += 1;
            if self.bit == 8 {
                self.bit = 0;
                self.pos += 1;
            }
        }
        Ok(v)
    }
    fn align(&mut self) {
        if self.bit != 0 {
            self.bit = 0;
            self.pos += 1;
        }
    }
}

struct Huffman {
    counts: [u16; 16],
    symbols: Vec<u16>,
}
impl Huffman {
    fn new(lengths: &[u8]) -> Self {
        let mut counts = [0u16; 16];
        for &l in lengths {
            counts[l as usize] += 1;
        }
        counts[0] = 0;
        let mut offsets = [0u16; 16];
        for i in 1..16 {
            offsets[i] = offsets[i - 1] + counts[i - 1];
        }
        let mut symbols = vec![0u16; lengths.iter().filter(|&&l| l > 0).count()];
        for (sym, &l) in lengths.iter().enumerate() {
            if l > 0 {
                symbols[offsets[l as usize] as usize] = sym as u16;
                offsets[l as usize] += 1;
            }
        }
        Huffman { counts, symbols }
    }
    fn decode(&self, br: &mut BitReader) -> Result<u16, String> {
        let mut code: i32 = 0;
        let mut first: i32 = 0;
        let mut index: i32 = 0;
        for len in 1..16 {
            code |= br.bits(1)? as i32;
            let count = self.counts[len] as i32;
            if code - first < count {
                return Ok(self.symbols[(index + (code - first)) as usize]);
            }
            index += count;
            first = (first + count) << 1;
            code <<= 1;
        }
        Err("inflate: bad huffman code".into())
    }
}

const LENGTH_BASE: [usize; 29] = [
    3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131,
    163, 195, 227, 258,
];
const LENGTH_EXTRA: [u32; 29] = [
    0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0,
];
const DIST_BASE: [usize; 30] = [
    1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537,
    2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577,
];
const DIST_EXTRA: [u32; 30] = [
    0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13,
    13,
];

pub fn inflate_zlib(data: &[u8]) -> Result<Vec<u8>, String> {
    if data.len() < 2 {
        return Err("zlib: truncated".into());
    }
    let mut br = BitReader {
        data: &data[2..],
        pos: 0,
        bit: 0,
    };
    let mut out: Vec<u8> = Vec::new();
    loop {
        let bfinal = br.bits(1)?;
        let btype = br.bits(2)?;
        match btype {
            0 => {
                br.align();
                if br.pos + 4 > br.data.len() {
                    return Err("inflate: truncated stored".into());
                }
                let len = u16::from_le_bytes(br.data[br.pos..br.pos + 2].try_into().unwrap())
                    as usize;
                br.pos += 4;
                out.extend_from_slice(&br.data[br.pos..br.pos + len]);
                br.pos += len;
            }
            1 | 2 => {
                let (lit, dist) = if btype == 1 {
                    let mut lit_len = [8u8; 288];
                    for l in lit_len.iter_mut().take(144).skip(0) {
                        *l = 8;
                    }
                    for l in lit_len.iter_mut().take(256).skip(144) {
                        *l = 9;
                    }
                    for l in lit_len.iter_mut().take(280).skip(256) {
                        *l = 7;
                    }
                    for l in lit_len.iter_mut().skip(280) {
                        *l = 8;
                    }
                    (Huffman::new(&lit_len), Huffman::new(&[5u8; 30]))
                } else {
                    let hlit = br.bits(5)? as usize + 257;
                    let hdist = br.bits(5)? as usize + 1;
                    let hclen = br.bits(4)? as usize + 4;
                    const ORDER: [usize; 19] = [
                        16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15,
                    ];
                    let mut code_len = [0u8; 19];
                    for i in 0..hclen {
                        code_len[ORDER[i]] = br.bits(3)? as u8;
                    }
                    let code_huff = Huffman::new(&code_len);
                    let total = hlit + hdist;
                    let mut lengths = vec![0u8; total];
                    let mut i = 0;
                    while i < total {
                        let sym = code_huff.decode(&mut br)?;
                        match sym {
                            0..=15 => {
                                lengths[i] = sym as u8;
                                i += 1;
                            }
                            16 => {
                                let prev = lengths[i - 1];
                                let rep = 3 + br.bits(2)? as usize;
                                for _ in 0..rep {
                                    lengths[i] = prev;
                                    i += 1;
                                }
                            }
                            17 => {
                                let rep = 3 + br.bits(3)? as usize;
                                i += rep;
                            }
                            18 => {
                                let rep = 11 + br.bits(7)? as usize;
                                i += rep;
                            }
                            _ => return Err("inflate: bad length symbol".into()),
                        }
                    }
                    (
                        Huffman::new(&lengths[..hlit]),
                        Huffman::new(&lengths[hlit..]),
                    )
                };
                loop {
                    let sym = lit.decode(&mut br)?;
                    match sym {
                        0..=255 => out.push(sym as u8),
                        256 => break,
                        257..=285 => {
                            let idx = (sym - 257) as usize;
                            let length = LENGTH_BASE[idx] + br.bits(LENGTH_EXTRA[idx])? as usize;
                            let dsym = dist.decode(&mut br)? as usize;
                            if dsym >= 30 {
                                return Err("inflate: bad distance".into());
                            }
                            let distance =
                                DIST_BASE[dsym] + br.bits(DIST_EXTRA[dsym])? as usize;
                            if distance > out.len() {
                                return Err("inflate: distance too far".into());
                            }
                            let start = out.len() - distance;
                            for k in 0..length {
                                let byte = out[start + k];
                                out.push(byte);
                            }
                        }
                        _ => return Err("inflate: bad literal".into()),
                    }
                }
            }
            _ => return Err("inflate: bad btype".into()),
        }
        if bfinal == 1 {
            break;
        }
    }
    Ok(out)
}

// ---------- WAV writers (same header as Python) ----------
pub fn write_float_wav(path: &str, samples: &[f64], sample_rate: u32, channels: u16) {
    let mut data: Vec<u8> = Vec::with_capacity(samples.len() * 4);
    for &v in samples {
        data.extend((v as f32).to_le_bytes());
    }
    let block_align = channels * 4;
    let mut out: Vec<u8> = Vec::new();
    out.extend(b"RIFF");
    out.extend((36 + data.len() as u32 + 2).to_le_bytes());
    out.extend(b"WAVEfmt ");
    out.extend(18u32.to_le_bytes());
    out.extend(3u16.to_le_bytes());
    out.extend(channels.to_le_bytes());
    out.extend(sample_rate.to_le_bytes());
    out.extend((sample_rate * block_align as u32).to_le_bytes());
    out.extend(block_align.to_le_bytes());
    out.extend(32u16.to_le_bytes());
    out.extend(0u16.to_le_bytes());
    out.extend(b"data");
    out.extend((data.len() as u32).to_le_bytes());
    out.extend(data);
    std::fs::write(path, out).expect("write wav");
}

#[cfg(test)]
mod tests4 {
    use super::*;

    #[test]
    fn pyrandom_matches_cpython() {
        let mut r = PyRandom::new(7);
        let g: Vec<f64> = (0..3).map(|_| r.gauss()).collect();
        assert!((g[0] - -0.2558802884476004).abs() < 1e-12, "{:?}", g);
        assert!((g[1] - 0.511431512516514).abs() < 1e-12);
        assert_eq!(PyRandom::new(7).randrange(1 << 20), 679126);
    }

    #[test]
    fn split_layers_sum_to_original() {
        let samples: Vec<f64> = (0..16000)
            .map(|i| {
                0.5 * (2.0 * std::f64::consts::PI * 220.0 * i as f64 / 16000.0).sin()
                    + if i % 4000 == 0 { 0.8 } else { 0.0 }
            })
            .collect();
        let (h, p) = split_samples(&samples);
        let err = (2000..14000)
            .map(|i| (h[i] + p[i] - samples[i]).abs())
            .fold(0.0f64, f64::max);
        assert!(err < 1e-6, "err {}", err);
    }

    #[test]
    fn ttp_round_trip() {
        let left: Vec<f64> = (0..44100)
            .map(|i| 0.4 * (2.0 * std::f64::consts::PI * 330.0 * i as f64 / 44100.0).sin())
            .collect();
        let right = left.clone();
        let data = encode_partials(&left, &right, SEED);
        let bytes = save_partials(&data);
        let loaded = load_partials(&bytes).expect("load own ttp");
        assert_eq!(loaded.n, 44100);
        let (l, _r) = decode_partials(&loaded);
        let err: f64 = left
            .iter()
            .zip(&l)
            .map(|(a, b)| (a - b) * (a - b))
            .sum::<f64>()
            / left.len() as f64;
        assert!(err.sqrt() < 0.05, "rms err {}", err.sqrt());
    }
}
