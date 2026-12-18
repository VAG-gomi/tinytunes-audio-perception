//! ML export ministry (Rust): safetensors-compatible .ttml v2,
//! spec docs/ml-format.md. Construction partials quantized
//! top-16/frame/channel + neighbour ratios I8 + residual bands;
//! description tensors from analysis JSON. Std-only.
use crate::step4::{band_ids_bands, fft, hann, Cplx};
use crate::step6::{json_quote, Json};

const SR: usize = 44100;
const FRAME: usize = 2048;
const HOP: usize = 512;
const TOP_K: usize = 16;
const BANDS: usize = 24;
const NEIGHBOUR_SCALE: f64 = 64.0;

fn f16_bits(v: f64) -> u16 {
    let x = v as f32;
    let bits = x.to_bits();
    let sign = ((bits >> 16) & 0x8000) as u16;
    let exp = ((bits >> 23) & 0xff) as i32 - 112;
    let frac = bits & 0x7fffff;
    if exp >= 31 { return sign | 0x7c00; }
    if exp <= 0 {
        if exp < -10 { return sign; }
        let m = frac | 0x800000;
        let shift = (14 - exp) as u32;
        let mut half = (m >> shift) as u16;
        if (m >> (shift - 1)) & 1 == 1 && ((m & ((1 << (shift - 1)) - 1)) != 0 || half & 1 == 1) { half += 1; }
        return sign | half;
    }
    let mut half = sign | ((exp as u16) << 10) | ((frac >> 13) as u16);
    if frac & 0x1000 != 0 && (frac & 0xfff != 0 || half & 1 == 1) { half += 1; }
    half
}

struct Tensor { name: &'static str, dtype: &'static str, shape: Vec<usize>, payload: Vec<u8> }
fn t_f32(name: &'static str, shape: Vec<usize>, vals: &[f64]) -> Tensor {
    let mut p = Vec::new();
    for v in vals { p.extend_from_slice(&(*v as f32).to_le_bytes()); }
    Tensor { name, dtype: "F32", shape, payload: p }
}
fn t_f16(name: &'static str, shape: Vec<usize>, vals: &[f64]) -> Tensor {
    let mut p = Vec::new();
    for v in vals { p.extend_from_slice(&f16_bits(*v).to_le_bytes()); }
    Tensor { name, dtype: "F16", shape, payload: p }
}
fn arr_nums(j: Option<&Json>) -> Vec<f64> {
    j.and_then(|v| v.as_arr()).map(|a| a.iter().map(|v| v.as_f64().unwrap_or(0.0)).collect()).unwrap_or_default()
}

pub fn ml_export(analysis: &Json, left: &[f64], right: &[f64]) -> (Vec<u8>, usize, usize) {
    let mut tensors: Vec<Tensor> = Vec::new();
    let pic = analysis.get("picture");
    let rows = pic.and_then(|p| p.get("windows_db")).and_then(|v| v.as_arr());
    if let Some(rows) = rows {
        if !rows.is_empty() {
            let cols = rows[0].as_arr().map(|a| a.len()).unwrap_or(0);
            let vals: Vec<f64> = rows.iter().flat_map(|r| arr_nums(Some(r))).collect();
            tensors.push(t_f16("picture_db", vec![rows.len(), cols], &vals));
            let freqs = arr_nums(pic.and_then(|p| p.get("frequencies_hz")));
            tensors.push(t_f32("picture_frequencies_hz", vec![freqs.len()], &freqs));
        }
    }
    let pitch = arr_nums(analysis.get("melody").and_then(|m| m.get("pitch_hz")));
    if !pitch.is_empty() { tensors.push(t_f32("melody_pitch_hz", vec![pitch.len()], &pitch)); }
    if let Some(tl) = analysis.get("timeline").and_then(|v| v.as_arr()) {
        if !tl.is_empty() {
            let keys = ["rms_db", "bass", "mid", "treble"];
            let present: Vec<&str> = keys.iter().copied().filter(|k| tl[0].get(k).is_some()).collect();
            if !present.is_empty() {
                let vals: Vec<f64> = tl.iter().flat_map(|t| present.iter().map(move |k| t.get(k).and_then(|v| v.as_f64()).unwrap_or(0.0))).collect();
                tensors.push(t_f32("timeline", vec![tl.len(), present.len()], &vals));
            }
        }
    }
    let mut vocab: Vec<String> = Vec::new();
    if let Some(wins) = analysis.get("naming").and_then(|n| n.get("timeline")).and_then(|t| t.get("windows")).and_then(|v| v.as_arr()) {
        for w in wins {
            let name = w.get("name").and_then(|v| v.as_str()).unwrap_or("").to_string();
            if !vocab.contains(&name) { vocab.push(name); }
        }
        vocab.sort();
        let mut p = Vec::new();
        for w in wins {
            let name = w.get("name").and_then(|v| v.as_str()).unwrap_or("");
            let id = vocab.iter().position(|v| v == name).unwrap_or(0) as i64;
            p.extend_from_slice(&id.to_le_bytes());
        }
        tensors.push(Tensor { name: "naming_label_ids", dtype: "I64", shape: vec![wins.len()], payload: p });
    }
    let mut conf_names: Vec<String> = Vec::new();
    if let Some(Json::Obj(m)) = analysis.get("confidence") {
        conf_names = m.iter().map(|(k, _)| k.clone()).collect();
        conf_names.sort();
        let vals: Vec<f64> = conf_names.iter().map(|k| analysis.get("confidence").and_then(|c| c.get(k)).and_then(|v| v.get("confidence")).and_then(|v| v.as_f64()).unwrap_or(0.0)).collect();
        tensors.push(t_f32("confidence", vec![vals.len()], &vals));
    }
    if let Some(wins) = analysis.get("stereo").and_then(|s| s.get("windows")).and_then(|v| v.as_arr()) {
        if !wins.is_empty() {
            let keys = ["balance", "correlation", "width_side_share", "centroid_full_hz"];
            let present: Vec<&str> = keys.iter().copied().filter(|k| wins[0].get(k).is_some()).collect();
            let vals: Vec<f64> = wins.iter().flat_map(|w| present.iter().map(move |k| w.get(k).and_then(|v| v.as_f64()).unwrap_or(0.0))).collect();
            tensors.push(t_f32("stereo", vec![wins.len(), present.len()], &vals));
        }
    }
    let harm = arr_nums(analysis.get("fingerprint").and_then(|f| f.get("harmonics_rel")));
    if !harm.is_empty() { tensors.push(t_f32("fingerprint_harmonics", vec![harm.len()], &harm)); }

    // Construction tensors.
    let n = left.len().min(right.len());
    let starts: Vec<usize> = (0..n.saturating_sub(FRAME)).step_by(HOP).collect();
    let window = hann(FRAME);
    let wsum: f64 = window.iter().sum();
    let bids = band_ids_bands(FRAME, BANDS);
    let bins = FRAME / 2 + 1;
    let (mut p_bin, mut p_amp, mut p_phase, mut p_neigh, mut resid) = (Vec::new(), Vec::new(), Vec::new(), Vec::new(), Vec::new());
    let channels = [left, right];
    let mut spec = vec![Cplx::default(); FRAME];
    let mut mag = vec![0.0; bins];
    let mut keep = vec![false; bins];
    for &s in &starts {
        for ch in 0..2 {
            for i in 0..FRAME {
                spec[i] = Cplx::new(channels[ch][s + i] * window[i], 0.0);
            }
            fft(&mut spec, false);
            for i in 0..bins {
                mag[i] = spec[i].abs() * 2.0 / wsum;
            }
            let mut peaks: Vec<usize> = (2..bins - 2).filter(|&b| mag[b] > mag[b - 1] && mag[b] >= mag[b + 1]).collect();
            if peaks.len() > TOP_K {
                peaks.select_nth_unstable_by(TOP_K - 1, |a, b| {
                    mag[*b].partial_cmp(&mag[*a]).unwrap().then_with(|| a.cmp(b))
                });
                peaks.truncate(TOP_K);
            }
            peaks.sort_unstable();
            keep.iter_mut().for_each(|k| *k = false);
            for &b in &peaks { keep[b - 1] = true; keep[b] = true; if b + 1 < bins { keep[b + 1] = true; } }
            let (mut power, mut count) = ([0.0; BANDS], [0usize; BANDS]);
            for b in 0..bins {
                if !keep[b] { let band = bids[b]; power[band] += mag[b] * mag[b]; count[band] += 1; }
            }
            for band in 0..BANDS {
                let rms = if count[band] > 0 { (power[band] / count[band] as f64).sqrt() } else { 0.0 };
                let db = if rms > 0.0 { 20.0 * rms.log10() } else { -80.0 };
                resid.push((((db + 80.0) / 80.0 * 255.0).round_ties_even()).clamp(0.0, 255.0) as u8);
            }
            for k in 0..TOP_K {
                if k < peaks.len() {
                    let b = peaks[k];
                    let db: f64 = if mag[b] > 0.0 { 20.0 * mag[b].log10() } else { -80.0 };
                    p_bin.extend_from_slice(&(b as i16).to_le_bytes());
                    p_amp.push((((db + 80.0) / 80.0 * 255.0).round_ties_even()).clamp(0.0, 255.0) as u8);
                    let phase = spec[b].im.atan2(spec[b].re);
                    p_phase.push((((phase + std::f64::consts::PI) / (2.0 * std::f64::consts::PI) * 255.0).round_ties_even() as i64).rem_euclid(256) as u8);
                    let peak = spec[b];
                    let denom = peak.re * peak.re + peak.im * peak.im;
                    for nb in [b - 1, b + 1] {
                        let v = spec[nb];
                        let (rr, ri) = if denom > 0.0 {
                            ((v.re * peak.re + v.im * peak.im) / denom,
                             (v.im * peak.re - v.re * peak.im) / denom)
                        } else { (0.0, 0.0) };
                        p_neigh.push((rr * NEIGHBOUR_SCALE).round_ties_even().clamp(-127.0, 127.0) as i8 as u8);
                        p_neigh.push((ri * NEIGHBOUR_SCALE).round_ties_even().clamp(-127.0, 127.0) as i8 as u8);
                    }
                } else {
                    p_bin.extend_from_slice(&(-1i16).to_le_bytes());
                    p_amp.push(0); p_phase.push(0);
                    p_neigh.extend_from_slice(&[0, 0, 0, 0]);
                }
            }
        }
    }
    let frames = starts.len();
    tensors.push(Tensor { name: "partial_bin", dtype: "I16", shape: vec![frames, 2, TOP_K], payload: p_bin });
    tensors.push(Tensor { name: "partial_amp_q", dtype: "U8", shape: vec![frames, 2, TOP_K], payload: p_amp });
    tensors.push(Tensor { name: "partial_phase_q", dtype: "U8", shape: vec![frames, 2, TOP_K], payload: p_phase });
    tensors.push(Tensor { name: "residual_band_q", dtype: "U8", shape: vec![frames, 2, BANDS], payload: resid });
    tensors.push(Tensor { name: "partial_neigh_q", dtype: "I8", shape: vec![frames, 2, TOP_K, 4], payload: p_neigh });

    let duration = n as f64 / SR as f64;
    let vocab_json = format!("[{}]", vocab.iter().map(|v| json_quote(v)).collect::<Vec<_>>().join(","));
    let conf_json = format!("[{}]", conf_names.iter().map(|v| json_quote(v)).collect::<Vec<_>>().join(","));
    let meta: Vec<(&str, String)> = vec![
        ("format", "tinytunes-ml/v2 safetensors-compatible".into()),
        ("spec", "docs/ml-format.md".into()),
        ("sample_rate", SR.to_string()), ("frame", FRAME.to_string()),
        ("hop", HOP.to_string()), ("top_k", TOP_K.to_string()),
        ("residual_bands", BANDS.to_string()), ("channels", "2".into()),
        ("duration_sec", format!("{:.3}", duration)),
        ("construction_frames", frames.to_string()),
        ("amp_db_min", "-80.0".into()), ("amp_db_max", "0.0".into()),
        ("neighbour_scale", "64".into()),
        ("neighbour_order", "left_re,left_im,right_re,right_im".into()),
        ("naming_vocab_json", vocab_json), ("confidence_names_json", conf_json),
        ("quantization_discards", "partial amplitude 8-bit log dB, phase 8-bit, top-16 peaks/frame/channel, neighbour ratios I8 scale 64, residual 24 log bands; rebuild is construction/enhancement, not waveform identity".into()),
        ("judgement", "owner ear is the final bar".into()),
        ("label_proof_state", "tuned-on-known".into()),
        ("label_proof_detail", "texture-only names; rules tuned on known kinds/songs; blind naming test owed (docs/blind-naming-protocol.md); identity/words UNKNOWN".into()),
        ("confidence_calibration", "calibrated-on-fixtures".into()),
        ("confidence_proof_detail", "calibrated on known-truth synthetic fixtures 2026-12-14 (docs/confidence-calibration.md); not blind-tested probability".into()),
        ("tensor_proof_states_json", "{\"confidence\": \"calibrated-on-fixtures\", \"fingerprint_harmonics\": \"measured\", \"melody_pitch_hz\": \"measured\", \"naming_label_ids\": \"tuned-on-known\", \"partial_amp_q\": \"measured\", \"partial_bin\": \"measured\", \"partial_neigh_q\": \"measured\", \"partial_phase_q\": \"measured\", \"picture_db\": \"measured\", \"picture_frequencies_hz\": \"measured\", \"residual_band_q\": \"measured\", \"stereo\": \"measured\", \"timeline\": \"measured\"}".into()),
        ("proof_state_law", "unproven labels must not be trusted as ground truth by ML consumers".into()),
    ];
    let mut header = String::from("{\"__metadata__\":{");
    header.push_str(&meta.iter().map(|(k, v)| format!("{}:{}", json_quote(k), json_quote(v))).collect::<Vec<_>>().join(","));
    header.push('}');
    let mut offset = 0usize;
    for t in &tensors {
        header.push_str(&format!(",{}:{{\"dtype\":{},\"shape\":[{}],\"data_offsets\":[{},{}]}}",
            json_quote(t.name), json_quote(t.dtype),
            t.shape.iter().map(|v| v.to_string()).collect::<Vec<_>>().join(","),
            offset, offset + t.payload.len()));
        offset += t.payload.len();
    }
    header.push('}');
    let mut out = Vec::new();
    out.extend_from_slice(&(header.len() as u64).to_le_bytes());
    out.extend_from_slice(header.as_bytes());
    for t in &tensors { out.extend_from_slice(&t.payload); }
    let size = out.len();
    (out, size, frames)
}
