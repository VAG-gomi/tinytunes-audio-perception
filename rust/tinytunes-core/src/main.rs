//! tinytunes-core binary: f32le mono 16 kHz samples in, JSON out:
//! bands+picture per 0.25 s window (step 1, unchanged), plus melody
//! pitch/source per 50 ms frame and rhythm beats/tempo (step 2).
//! Same contract the TypeScript wrapper exposes; Python is oracle.
use std::io::Read;
use tinytunes_core::*;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut bytes: Vec<u8> = Vec::new();
    if args.len() > 1 && args[1] != "-" {
        bytes = std::fs::read(&args[1]).unwrap_or_else(|e| {
            eprintln!("{{\"error\": \"cannot read {}: {}\"}}", args[1], e);
            std::process::exit(2);
        });
    } else {
        std::io::stdin().read_to_end(&mut bytes).expect("read stdin");
    }
    let samples: Vec<f64> = bytes
        .chunks_exact(4)
        .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]) as f64)
        .collect();
    // Python decoded_seconds counts every decoded sample, including a
    // short tail that is not a window; tempo windows use it.
    let duration = samples.len() as f64 / SAMPLE_RATE as f64;
    let window = (SAMPLE_RATE as f64 * WINDOW_SECONDS) as usize;
    let freqs = picture_frequencies();
    let coeffs = picture_coefficients(&freqs);
    let mut filters = BandFilters::new();
    let mut framer = MelodyFramer::new();
    let mut sub_energies: Vec<[f64; 8]> = Vec::new();
    let mut starts: Vec<f64> = Vec::new();
    let mut start_sec = 0.0f64;
    let mut windows_json: Vec<String> = Vec::new();
    for chunk in samples.chunks(window) {
        if chunk.len() < window / 2 {
            break;
        }
        let (bands, sum_sq, sub_rms) = filters.process_window(chunk);
        let row = picture_row(chunk, &coeffs);
        framer.push_window(chunk);
        sub_energies.push(sub_rms);
        // audio_perception.py rounds frame start_sec to 3 decimals and
        // the onset detector consumes those rounded starts.
        starts.push((start_sec * 1000.0).round_ties_even() / 1000.0);
        start_sec += chunk.len() as f64 / SAMPLE_RATE as f64;
        let rms_db = if sum_sq > 0.0 {
            20.0 * (sum_sq / chunk.len() as f64).sqrt().log10()
        } else {
            -140.0
        };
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
    let (pitch_hz, source) = framer.finish();
    let (beats, _onset_windows) = detect_onsets(&sub_energies, &starts);
    let (tempo_bpm, tempo_window) = estimate_tempo(&beats, duration);
    let tempo_json = match tempo_bpm {
        Some(t) => t.to_string(),
        None => "null".to_string(),
    };
    let tempo_window_json = match tempo_window {
        Some((a, b)) => format!("[{:.2},{:.2}]", a, b),
        None => "null".to_string(),
    };
    println!(
        "{{\"schema_version\":\"{}\",\"sample_rate\":{},\"window_seconds\":{},\"engine\":\"rust\",\"frequencies_hz\":[{}],\"windows\":[{}],\"melody\":{{\"frame_sec\":{},\"pitch_hz\":[{}],\"source\":[{}]}},\"rhythm\":{{\"beats_sec\":[{}],\"tempo_bpm\":{},\"tempo_window\":{}}}}}",
        SCHEMA_VERSION,
        SAMPLE_RATE,
        WINDOW_SECONDS,
        freqs.iter().map(|v| format!("{:.4}", v)).collect::<Vec<_>>().join(","),
        windows_json.join(","),
        MELODY_FRAME_SEC,
        pitch_hz.iter().map(|v| format!("{:.2}", v)).collect::<Vec<_>>().join(","),
        source.iter().map(|s| format!("\"{}\"", s)).collect::<Vec<_>>().join(","),
        beats.iter().map(|v| format!("{:.3}", v)).collect::<Vec<_>>().join(","),
        tempo_json,
        tempo_window_json
    );
}
