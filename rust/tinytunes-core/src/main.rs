//! tinytunes-core binary: f32le mono 16 kHz samples in,
//! JSON bands+picture per 0.25 s window out. Same contract
//! the TypeScript wrapper exposes; Python is reference oracle.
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
    let window = (SAMPLE_RATE as f64 * WINDOW_SECONDS) as usize;
    let freqs = picture_frequencies();
    let coeffs = picture_coefficients(&freqs);
    let mut filters = BandFilters::new();
    let mut windows_json: Vec<String> = Vec::new();
    for chunk in samples.chunks(window) {
        if chunk.len() < window / 2 {
            break;
        }
        let (bands, sum_sq, sub_rms) = filters.process_window(chunk);
        let row = picture_row(chunk, &coeffs);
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
    println!(
        "{{\"schema_version\":\"{}\",\"sample_rate\":{},\"window_seconds\":{},\"engine\":\"rust\",\"frequencies_hz\":[{}],\"windows\":[{}]}}",
        SCHEMA_VERSION,
        SAMPLE_RATE,
        WINDOW_SECONDS,
        freqs.iter().map(|v| format!("{:.4}", v)).collect::<Vec<_>>().join(","),
        windows_json.join(",")
    );
}
