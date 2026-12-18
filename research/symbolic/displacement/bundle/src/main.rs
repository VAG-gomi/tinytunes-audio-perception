//! tinytunes-core binary: f32le mono 16 kHz samples in, JSON out:
//! bands+picture per 0.25 s window (step 1, unchanged), melody
//! pitch/source and rhythm beats/tempo (step 2), texture
//! separation/timbre, peakiness+position, structure
//! sections/arc/self-check/unknowns/dynamic-range (step 3).
//! Same contract the TypeScript wrapper exposes; Python is oracle.
use std::io::Read;
use tinytunes_core::*;

/// CLI honest refusal (B3 parity with audio_perception.py):
/// structured JSON on stdout, exit 1, never a panic/traceback
/// for missing/fake/undecodable input or missing arguments.
fn refuse(error: &str, error_kind: &str, path: Option<&str>) -> ! {
    let q = tinytunes_core::step6::json_quote;
    println!("{{\"ok\":false,\"refusal\":true,\"error\":{},\"error_kind\":{},\"audio_path\":{}}}",
        q(error), q(error_kind),
        path.map(|p| q(p)).unwrap_or_else(|| "null".into()));
    std::process::exit(1);
}

fn read_bytes(path: &str) -> Vec<u8> {
    std::fs::read(path).unwrap_or_else(|e| {
        refuse(&format!("cannot read {}: {}", path, e), "IoError", Some(path))
    })
}

/// B2/B8 float sanitise for raw f32 input (decoder.py bound):
/// non-finite -> 0.0, magnitude clamped to +/-4.0, so NaN/Inf
/// can never reach the JSON output.
fn sanitize(samples: &mut [f64]) {
    for v in samples.iter_mut() {
        if !v.is_finite() { *v = 0.0; }
        else if *v > 4.0 { *v = 4.0; }
        else if *v < -4.0 { *v = -4.0; }
    }
}

fn read_f32(path: &str) -> Vec<f64> {
    let bytes = read_bytes(path);
    let mut samples: Vec<f64> = bytes.chunks_exact(4)
        .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]) as f64)
        .collect();
    sanitize(&mut samples);
    samples
}

fn write_or_refuse(path: &str, bytes: &[u8]) {
    if let Err(e) = std::fs::write(path, bytes) {
        refuse(&format!("cannot write {}: {}", path, e), "IoError", Some(path));
    }
}

fn opt(v: Option<f64>) -> String {
    v.map(|x| format!("{}", x)).unwrap_or_else(|| "null".into())
}

/// Step 4 modes: split|lattice <mono16.f32> <prefix>;
/// partials|ttp-encode <stereo44.f32> <prefix>;
/// ttp-decode <file.ttp> <out.wav>. JSON summary on stdout,
/// same fields as the Python ministries where they exist.
fn step4_mode(args: &[String]) -> bool {
    use tinytunes_core::step4::*;
    match args.get(1).map(|s| s.as_str()) {
        Some("split") => {
            let samples = read_f32(&args[2]);
            let (holding, hitting, frac) = split_blocked(&samples);
            write_float_wav(&format!("{}-holding.wav", args[3]), &holding, 16000, 1);
            write_float_wav(&format!("{}-hitting.wav", args[3]), &hitting, 16000, 1);
            println!("{{\"engine\":\"rust\",\"holding_wav\":\"{}-holding.wav\",\"hitting_wav\":\"{}-hitting.wav\",\"duration_sec\":{},\"holding_energy_fraction\":{}}}",
                args[3], args[3],
                tinytunes_core::round_dp(samples.len() as f64 / 16000.0, 3), opt(frac));
            true
        }
        Some("lattice") => {
            let samples = read_f32(&args[2]);
            let (layers, frac) = lattice_blocked(&samples);
            for (li, name) in ["lattice-1", "lattice-2", "lattice-residual"].iter().enumerate() {
                write_float_wav(&format!("{}-{}.wav", args[3], name), &layers[li], 16000, 1);
            }
            let frac_json = frac.map(|f| format!("[{},{},{}]", f[0], f[1], f[2]))
                .unwrap_or_else(|| "null".into());
            println!("{{\"engine\":\"rust\",\"duration_sec\":{},\"assigned_fraction\":{}}}",
                tinytunes_core::round_dp(samples.len() as f64 / 16000.0, 3), frac_json);
            true
        }
        Some("partials") => {
            let inter = read_f32(&args[2]);
            let left: Vec<f64> = inter.iter().step_by(2).copied().collect();
            let right: Vec<f64> = inter.iter().skip(1).step_by(2).copied().collect();
            let n = left.len().min(right.len());
            let (out_l, out_r, st) = partials_blocked(&left[..n], &right[..n]);
            let mut interleaved = Vec::with_capacity(n * 2);
            for i in 0..n { interleaved.push(out_l[i]); interleaved.push(out_r[i]); }
            write_float_wav(&format!("{}-partials.wav", args[3]), &interleaved, 44100, 2);
            println!("{{\"engine\":\"rust\",\"partials_wav\":\"{}-partials.wav\",\"duration_sec\":{},\"sample_rate\":44100,\"channels\":2,\"mean_partials\":{},\"partial_energy_frac\":{},\"short_blocks\":{},\"long_blocks\":{}}}",
                args[3], tinytunes_core::round_dp(n as f64 / 44100.0, 3),
                opt(st.mean_partials), opt(st.partial_energy_frac),
                st.short_blocks, st.long_blocks);
            true
        }
        Some("ttp-encode") => {
            let inter = read_f32(&args[2]);
            let left: Vec<f64> = inter.iter().step_by(2).copied().collect();
            let right: Vec<f64> = inter.iter().skip(1).step_by(2).copied().collect();
            let n = left.len().min(right.len());
            let data = encode_partials(&left[..n], &right[..n], SEED);
            let bytes = save_partials(&data);
            let path = format!("{}-partials.ttp", args[3]);
            write_or_refuse(&path, &bytes);
            println!("{{\"engine\":\"rust\",\"partials_data_file\":\"{}\",\"file_bytes\":{},\"duration_sec\":{},\"blocks\":{},\"short_blocks\":{},\"long_blocks\":{}}}",
                path, bytes.len(), tinytunes_core::round_dp(n as f64 / 44100.0, 3),
                data.blocks.len(),
                data.blocks.iter().filter(|b| b.name == "short").count(),
                data.blocks.iter().filter(|b| b.name == "long").count());
            true
        }
        Some("ttp-decode") => {
            let bytes = read_bytes(&args[2]);
            let data = load_partials(&bytes).unwrap_or_else(|e| {
                eprintln!("{{\"error\": \"{}\"}}", e);
                std::process::exit(2);
            });
            let (out_l, out_r) = decode_partials(&data);
            let mut interleaved = Vec::with_capacity(data.n * 2);
            for i in 0..data.n { interleaved.push(out_l[i]); interleaved.push(out_r[i]); }
            write_float_wav(&args[3], &interleaved, 44100, 2);
            println!("{{\"engine\":\"rust\",\"wav\":\"{}\",\"duration_sec\":{},\"blocks\":{}}}",
                args[3], tinytunes_core::round_dp(data.n as f64 / 44100.0, 3), data.blocks.len());
            true
        }
        _ => false,
    }
}


/// Step 5 mode: decode <file> <out.f32> [rate] [channels]
/// Owned WAV/FLAC/MP3/MP4-AAC decode + resample + discards +
/// discard unknowns (joined). Honest fallback: JSON error with
/// FALLBACK reason, exit 3, never guessed samples.
fn decode_mode(args: &[String]) -> bool {
    if args.get(1).map(|s| s.as_str()) != Some("decode") { return false; }
    use tinytunes_core::dec_wav_flac::*;
    let bytes = read_bytes(&args[2]);
    let rate: u32 = args.get(4).and_then(|s| s.parse().ok()).unwrap_or(44100);
    let target: usize = args.get(5).and_then(|s| s.parse().ok()).unwrap_or(2);
    let decoded: Result<Decoded, String> = (|| {
        if let Some(d) = decode_wav_flac(&bytes)? { return Ok(d); }
        if tinytunes_core::dec_mp3::is_owned_mp3(&bytes) {
            let d = tinytunes_core::dec_mp3::decode_mp3(&bytes)?;
            return Ok(Decoded { channels: d.channels, sample_rate: d.sample_rate,
                decoder: "tinytunes-mp3", discards_json: d.discards_json,
                report_json: d.report_json });
        }
        if tinytunes_core::dec_aac::is_mp4(&bytes) {
            let d = tinytunes_core::dec_aac::decode_mp4_aac(&bytes)?;
            return Ok(Decoded { channels: d.channels, sample_rate: d.sample_rate,
                decoder: "tinytunes-aac", discards_json: d.discards_json,
                report_json: d.report_json });
        }
        // Try MP3/AAC anyway to surface exact fallback reason.
        if let Err(e) = tinytunes_core::dec_mp3::decode_mp3(&bytes) {
            if e.starts_with("FALLBACK:") { return Err(e); }
        }
        if let Err(e) = tinytunes_core::dec_aac::decode_mp4_aac(&bytes) {
            if e.starts_with("FALLBACK:") { return Err(e); }
        }
        Err("FALLBACK: format not owned by TinyTunes yet; FFmpeg fallback required".into())
    })();
    let d = match decoded {
        Ok(d) => d,
        Err(e) => {
            let reason = e.strip_prefix("FALLBACK: ").unwrap_or(&e);
            let unknowns = discard_unknowns_json("ffmpeg", "null", Some(reason));
            println!("{{\"engine\":\"rust\",\"decoder\":\"ffmpeg\",\"fallback_reason\":\"{}\",\"discard_unknowns\":{}}}",
                reason.replace('\\', "\\\\").replace('"', "\\\""),
                unknowns);
            std::process::exit(3);
        }
    };
    // Channel conversion matching Python _convert_channels.
    let mut chan = d.channels.clone();
    if chan.len() != target {
        if target == 1 {
            let n = chan[0].len();
            if chan.len() == 2 {
                let k = 1.0 / 2.0f64.sqrt();
                chan = vec![(0..n).map(|i| k * (chan[0][i] + chan[1][i])).collect()];
            } else {
                let k = 1.0 / chan.len() as f64;
                chan = vec![(0..n).map(|i| k * chan.iter().map(|c| c[i]).sum::<f64>()).collect()];
            }
        } else if target == 2 {
            if chan.len() == 1 {
                let k = 1.0 / 2.0f64.sqrt();
                let c: Vec<f64> = chan[0].iter().map(|v| v * k).collect();
                chan = vec![c.clone(), c];
            } else { chan.truncate(2); }
        } else {
            chan.truncate(target);
            while chan.len() < target { chan.push(vec![0.0; chan[0].len()]); }
        }
    }
    let resampled: Vec<Vec<f64>> = chan.iter()
        .map(|c| resample(c, d.sample_rate, rate)).collect();
    let n = resampled.iter().map(|c| c.len()).min().unwrap_or(0);
    let mut out = Vec::with_capacity(n * target * 4);
    for i in 0..n { for c in &resampled { out.extend_from_slice(&(c[i] as f32).to_le_bytes()); } }
    write_or_refuse(&args[3], &out);
    let unknowns = discard_unknowns_json(d.decoder, &d.discards_json, None);
    println!("{{\"engine\":\"rust\",\"decoder\":\"{}\",\"sample_rate\":{},\"channels\":{},\"frames\":{},\"discards\":{},\"report\":{},\"discard_unknowns\":{}}}",
        d.decoder, rate, target, n, d.discards_json, d.report_json, unknowns);
    true
}


/// Step 6 modes: naming|fingerprint <mono44.f32>;
/// stereo <stereo44.f32>; confidence <result.json>;
/// eye <result.json> <prefix>; npc <info.ttp|json> <prefix>;
/// listening <input> <output.wav|mp3> [volume].
fn step6_mode(args: &[String]) -> bool {
    use tinytunes_core::step6::*;
    let mode = match args.get(1).map(|s| s.as_str()) {
        Some(m @ ("naming" | "stereo" | "fingerprint" | "confidence"
                  | "eye" | "npc" | "listening" | "ml-export" | "evidence")) => m,
        _ => return false,
    };
    let fail = |e: String| -> ! {
        refuse(&e, "ValueError", args.get(2).map(|s| s.as_str()))
    };
    match mode {
        "naming" | "fingerprint" | "evidence" => {
            let samples = read_f32(&args[2]);
            let j = if mode == "naming" { naming_json(&samples) }
                    else if mode == "evidence" { evidence_json(&samples) }
                    else { fingerprint_json(&samples) };
            println!("{}", j.to_string_compact());
        }
        "stereo" => {
            let inter = read_f32(&args[2]);
            let left: Vec<f64> = inter.iter().step_by(2).copied().collect();
            let right: Vec<f64> = inter.iter().skip(1).step_by(2).copied().collect();
            let n = left.len().min(right.len());
            println!("{}", stereo_json(&left[..n], &right[..n]).to_string_compact());
        }
        "confidence" => {
            let text = std::fs::read_to_string(&args[2])
                .unwrap_or_else(|e| fail(e.to_string()));
            let result = parse_json(&text).unwrap_or_else(|e| fail(e));
            match confidence_json(&result) {
                Ok(j) => println!("{}", j.to_string_compact()),
                Err(e) => fail(e),
            }
        }
        "eye" => {
            let text = std::fs::read_to_string(&args[2])
                .unwrap_or_else(|e| fail(e.to_string()));
            let result = parse_json(&text).unwrap_or_else(|e| fail(e));
            let html = render_eye_html(&result).unwrap_or_else(|e| fail(e));
            let path = format!("{}-eye.html", args[3]);
            write_or_refuse(&path, html.as_bytes());
            println!("{{\"engine\":\"rust\",\"method\":{},\"eye_html\":{},\"file_bytes\":{}}}",
                json_quote("owner-eye ministry: visual page of the information TinyTunes provides (picture, arc, naming timeline, confidence)"),
                json_quote(&path), html.len());
        }
        "npc" => {
            let info = &args[2];
            let prefix = &args[3];
            if let Err(e) = npc_refuse_audio(info) { fail(e); }
            if !std::path::Path::new(info).is_file() {
                fail(format!("Information file does not exist: {}", info));
            }
            let out_wav = format!("{}-npc-rebuilt.wav", prefix);
            let lower = info.to_lowercase();
            let detail = if lower.ends_with(".ttp") {
                use tinytunes_core::step4::*;
                let bytes = read_bytes(info);
                let data = load_partials(&bytes).unwrap_or_else(|e| fail(e));
                let (out_l, out_r) = decode_partials(&data);
                let mut interleaved = Vec::with_capacity(data.n * 2);
                for i in 0..data.n { interleaved.push(out_l[i]); interleaved.push(out_r[i]); }
                write_float_wav(&out_wav, &interleaved, 44100, 2);
                parse_json("{\"information_used\":[\"saved partials + residual band levels (.ttp)\"],\"information_missing\":[\"exact original phase beyond stored partials\",\"anything TinyTunes did not measure or store\"],\"decoder\":\"decoded from saved partials data (.ttp) only; residual regenerated from stored band levels\"}").unwrap()
            } else if lower.ends_with(".json") {
                let text = std::fs::read_to_string(info)
                    .unwrap_or_else(|e| fail(e.to_string()));
                npc_rebuild_json(&text, &out_wav).unwrap_or_else(|e| fail(e))
            } else {
                fail("NPC accepts only TinyTunes information: .ttp or .json".into());
            };
            let abs_info = std::fs::canonicalize(info)
                .map(|p| p.to_string_lossy().to_string())
                .unwrap_or_else(|_| info.clone());
            let report = npc_proof_report(&abs_info, prefix, detail);
            write_or_refuse(&format!("{}-npc-proof.json", prefix),
                report.to_string_compact().as_bytes());
            let info_name = std::path::Path::new(info).file_name()
                .map(|n| n.to_string_lossy().to_string()).unwrap_or_else(|| info.clone());
            let wav_name = std::path::Path::new(&out_wav).file_name()
                .map(|n| n.to_string_lossy().to_string()).unwrap_or_else(|| out_wav.clone());
            write_or_refuse(&format!("{}-npc-proof.md", prefix),
                npc_proof_markdown(&info_name, &wav_name, &report).as_bytes());
            println!("{}", report.to_string_compact());
        }
        "ml-export" => {
            // ml-export <stereo44.f32> <analysis.json> <prefix>
            let inter = read_f32(&args[2]);
            let left: Vec<f64> = inter.iter().step_by(2).copied().collect();
            let right: Vec<f64> = inter.iter().skip(1).step_by(2).copied().collect();
            let n = left.len().min(right.len());
            let text = std::fs::read_to_string(&args[3])
                .unwrap_or_else(|e| fail(e.to_string()));
            let analysis = parse_json(&text).unwrap_or_else(|e| fail(e));
            let (bytes, size, frames) = tinytunes_core::ml::ml_export(&analysis, &left[..n], &right[..n]);
            let path = format!("{}-ml.ttml", args[4]);
            write_or_refuse(&path, &bytes);
            println!("{{\"engine\":\"rust\",\"ml_file\":{},\"file_bytes\":{},\"kb_per_sec\":{},\"construction_frames\":{}}}",
                json_quote(&path), size,
                tinytunes_core::round_dp(size as f64 / (n as f64 / 44100.0) / 1000.0, 1), frames);
        }
        "listening" => {
            let input = &args[2];
            let output = &args[3];
            let volume: f64 = args.get(4).and_then(|v| v.parse().ok())
                .unwrap_or(VOLUME_DEFAULT);
            if !output.to_lowercase().ends_with(".wav") {
                // Bound: MP3 render stays FFmpeg-named, never guessed.
                println!("{{\"engine\":\"rust\",\"decoder\":\"ffmpeg\",\"fallback_reason\":{},\"filters\":[{}]}}",
                    json_quote("listening render to MP3 needs FFmpeg; render to .wav from owned WAV/FLAC/MP3/AAC works without FFmpeg"),
                    listening_filters(volume).iter()
                        .map(|f| json_quote(f)).collect::<Vec<_>>().join(","));
                std::process::exit(3);
            }
            use tinytunes_core::dec_wav_flac::*;
            let bytes = std::fs::read(input)
                .unwrap_or_else(|e| fail(e.to_string()));
            let decoded: Result<Decoded, String> = (|| {
                if let Some(d) = decode_wav_flac(&bytes)? { return Ok(d); }
                if tinytunes_core::dec_mp3::is_owned_mp3(&bytes) {
                    let d = tinytunes_core::dec_mp3::decode_mp3(&bytes)?;
                    return Ok(Decoded { channels: d.channels, sample_rate: d.sample_rate,
                        decoder: "tinytunes-mp3", discards_json: d.discards_json,
                        report_json: d.report_json });
                }
                if tinytunes_core::dec_aac::is_mp4(&bytes) {
                    let d = tinytunes_core::dec_aac::decode_mp4_aac(&bytes)?;
                    return Ok(Decoded { channels: d.channels, sample_rate: d.sample_rate,
                        decoder: "tinytunes-aac", discards_json: d.discards_json,
                        report_json: d.report_json });
                }
                Err("owned render needs a WAV, FLAC, owned MP3 or owned MP4/AAC input; other formats use the FFmpeg render".into())
            })();
            let d = decoded.unwrap_or_else(|e| fail(e));
            let chan: Vec<Vec<f64>> = d.channels.iter()
                .map(|c| resample(c, d.sample_rate, 44100)).collect();
            let out_chan = apply_listening_limiter(&chan, volume);
            let n = out_chan.iter().map(|c| c.len()).min().unwrap_or(0);
            let mut interleaved = Vec::with_capacity(n * out_chan.len());
            for i in 0..n { for c in &out_chan { interleaved.push(c[i]); } }
            tinytunes_core::step4::write_float_wav(
                output, &interleaved, 44100, out_chan.len() as u16);
            println!("{{\"engine\":\"rust\",\"method\":{},\"listening_wav\":{},\"volume\":{},\"decoder\":{}}}",
                json_quote("clean listening render (owned decoder): resample 44100, volume 101% default, limiter 0.95; no EQ, no bass boost, no hiss clean, no lowpass"),
                json_quote(output), py_num(volume), json_quote(d.decoder));
        }
        _ => unreachable!(),
    }
    true
}

/// Connections mode: connections <mono16.f32> [all|formant,...]
/// [stereo44.f32]. Prints the tinytunes.connections/v1 object only,
/// same as Python ministries.connections.build_connections for the
/// same mono samples and picture rows computed in Rust. Fields
/// default to "all"; absent stereo is mono (all UNKNOWN, reason
/// "mono"). A lone .f32 second argument is read as the stereo file.
fn connections_mode(args: &[String]) -> bool {
    if args.get(1).map(|s| s.as_str()) != Some("connections") { return false; }
    use tinytunes_core::connections::*;
    let (fields, stereo_path) = match (args.get(3), args.get(4)) {
        (Some(f), s) if f.to_lowercase().ends_with(".f32") => ("all", Some(f).or(s)),
        (Some(f), s) => (f.as_str(), s),
        (None, _) => ("all", None),
    };
    if let Err(e) = parse_connections(fields) {
        refuse(&e, "ValueError", Some(&args[2]));
    }
    let samples = read_f32(&args[2]);
    let rows = picture_rows(&samples);
    let stereo_owned: Option<(Vec<f64>, Vec<f64>)> = stereo_path.map(|path| {
        let inter = read_f32(path);
        let left: Vec<f64> = inter.iter().step_by(2).copied().collect();
        let right: Vec<f64> = inter.iter().skip(1).step_by(2).copied().collect();
        let n = left.len().min(right.len());
        (left[..n].to_vec(), right[..n].to_vec())
    });
    let stereo_ref = stereo_owned.as_ref().map(|(l, r)| (l.as_slice(), r.as_slice()));
    match build_connections(&samples, &rows, fields, stereo_ref, None) {
        Ok(obj) => println!("{}", obj.to_string_compact()),
        Err(e) => refuse(&e, "ValueError", Some(&args[2])),
    }
    true
}

fn main() {
    // B3 safety net: any residual panic (index/expect in a
    // library path) becomes the same structured refusal,
    // with the panic message suppressed from stderr.
    std::panic::set_hook(Box::new(|_| {}));
    let result = std::panic::catch_unwind(real_main);
    if let Err(payload) = result {
        let msg = payload.downcast_ref::<&str>().map(|s| s.to_string())
            .or_else(|| payload.downcast_ref::<String>().cloned())
            .unwrap_or_else(|| "internal error".into());
        let args: Vec<String> = std::env::args().collect();
        refuse(&msg, "Panic", args.get(1).map(|s| s.as_str()));
    }
}

fn real_main() {
    let args: Vec<String> = std::env::args().collect();
    // Missing-argument refusal per mode (was index panic).
    let required = match args.get(1).map(|s| s.as_str()) {
        Some("split" | "lattice" | "partials" | "ttp-encode"
             | "ttp-decode" | "decode" | "eye" | "npc"
             | "listening") => 4,
        Some("ml-export") => 5,
        Some("naming" | "stereo" | "fingerprint" | "evidence"
             | "confidence" | "connections") => 3,
        Some("bundle") => 4,
        Some("frame-trial") => 3,
        Some("bundle-batch") => 3,
        _ => 0,
    };
    if args.len() < required {
        refuse(&format!("mode {} needs {} arguments, got {}",
                        args[1], required - 1, args.len() - 1),
               "UsageError", None);
    }
    if args.get(1).map(|s| s.as_str()) == Some("bundle") {
        match tinytunes_core::bundle::run_bundle(&args[2], &args[3]) {
            Ok(summary) => println!("{}", summary),
            Err(e) => {
                if let Some(reason) = e.strip_prefix("FALLBACK: ") {
                    println!("{{\"engine\":\"rust-bundle\",\"decoder\":\"ffmpeg\",\"fallback_reason\":{}}}",
                        tinytunes_core::step6::json_quote(reason));
                    std::process::exit(3);
                }
                refuse(&e, "ValueError", Some(&args[2]));
            }
        }
        return;
    }
    if args.get(1).map(|s| s.as_str()) == Some("bundle-batch") {
        if let Err(e) = tinytunes_core::bundle::run_bundle_batch(&args[2]) {
            refuse(&e, "ValueError", Some(&args[2]));
        }
        return;
    }
    if args.get(1).map(|s| s.as_str()) == Some("frame-trial") {
        match tinytunes_core::bundle::frame_trial(&args[2]) {
            Ok(out) => println!("{}", out),
            Err(e) => refuse(&e, "ValueError", Some(&args[2])),
        }
        return;
    }
    if connections_mode(&args) {
        return;
    }
    if step6_mode(&args) {
        return;
    }
    if decode_mode(&args) {
        return;
    }
    if step4_mode(&args) {
        return;
    }
    let mut bytes: Vec<u8> = Vec::new();
    if args.len() > 1 && args[1] != "-" {
        bytes = read_bytes(&args[1]);
    } else if let Err(e) = std::io::stdin().read_to_end(&mut bytes) {
        refuse(&format!("cannot read stdin: {}", e), "IoError", None);
    }
    let mut samples: Vec<f64> = bytes
        .chunks_exact(4)
        .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]) as f64)
        .collect();
    sanitize(&mut samples);
    // Python decoded_seconds counts every decoded sample, including a
    // short tail that is not a window; tempo windows use it.
    let duration = samples.len() as f64 / SAMPLE_RATE as f64;
    let window = (SAMPLE_RATE as f64 * WINDOW_SECONDS) as usize;
    let freqs = picture_frequencies();
    let coeffs = picture_coefficients(&freqs);
    let pk_coeffs = peakiness_coefficients(&freqs);
    let mut filters = BandFilters::new();
    let mut framer = MelodyFramer::new();
    let mut sub_energies: Vec<[f64; 8]> = Vec::new();
    let mut starts: Vec<f64> = Vec::new();
    let mut start_sec = 0.0f64;
    let mut windows_json: Vec<String> = Vec::new();
    let mut frames: Vec<Frame> = Vec::new();
    let mut energies: Vec<f64> = Vec::new();
    let mut picture_rows: Vec<Vec<f64>> = Vec::new();
    let mut peakiness_rows: Vec<Vec<f64>> = Vec::new();
    let mut peak_position_rows: Vec<Vec<f64>> = Vec::new();
    let mut durations: Vec<f64> = Vec::new();
    // G4 seam tail: every non-empty tail chunk is the final
    // partial window (was dropped under half a window while
    // duration kept it), so timeline/sections end at duration.
    for chunk in samples.chunks(window) {
        let (bands, sum_sq, sub_rms) = filters.process_window(chunk);
        let row = picture_row(chunk, &coeffs);
        let (pk_row, pos_row) = peakiness_and_position_row(chunk, &pk_coeffs);
        peakiness_rows.push(pk_row);
        peak_position_rows.push(pos_row);
        picture_rows.push(row.clone());
        framer.push_window(chunk);
        sub_energies.push(sub_rms);
        durations.push(chunk.len() as f64 / SAMPLE_RATE as f64);
        // audio_perception.py rounds frame start_sec to 3 decimals and
        // the onset detector consumes those rounded starts.
        starts.push((start_sec * 1000.0).round_ties_even() / 1000.0);
        start_sec += chunk.len() as f64 / SAMPLE_RATE as f64;
        let rms_db = if sum_sq > 0.0 {
            20.0 * (sum_sq / chunk.len() as f64).sqrt().log10()
        } else {
            -140.0
        };
        energies.push(rms_db);
        frames.push(Frame {
            start_sec: starts[starts.len() - 1],
            end_sec: round_dp(start_sec, 3),
            rms_db: round_dp(rms_db, 2),
            bands,
            onset: false,
        });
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
    let (pitch_hz, source, contested) = framer.finish();
    let (primary_beats, _) = detect_onsets_gap(
        &sub_energies, &starts, ONSET_MIN_GAP_SEC, Some(&durations));
    let (fast_beats, _) = detect_onsets_gap(
        &sub_energies, &starts, ONSET_FAST_MIN_GAP_SEC, Some(&durations));
    let (ultra_beats, _) = detect_onsets_gap(
        &sub_energies, &starts, ONSET_ULTRA_MIN_GAP_SEC, Some(&durations));
    // G1: reported beats are the grid the tempo came from.
    let (selected, tempo_bpm, tempo_window) = select_beats(
        &primary_beats, duration, Some(&fast_beats), Some(&ultra_beats));
    let beats: Vec<f64> = selected.to_vec();
    for beat in &beats {
        let index = (*beat / WINDOW_SECONDS) as usize;
        if index < frames.len() {
            frames[index].onset = true;
        }
    }
    let spans = build_sections(&energies);
    let sections: Vec<(f64, f64, &'static str)> = spans
        .iter()
        .map(|&(a, b, label)| (frames[a].start_sec, frames[b - 1].end_sec, label))
        .collect();
    let arc = build_arc_beats(&frames, &spans, Some(&beats));
    let (harmonic_fractions, overall_harmonic) = separation(&picture_rows);
    let timbre_result = timbre(&picture_rows, &freqs);
    let flat_pk: Vec<f64> = peakiness_rows.iter().flatten().cloned().collect();
    let pk_median = if flat_pk.is_empty() {
        None
    } else {
        let mut sorted = flat_pk.clone();
        sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
        let n = sorted.len();
        Some(round_dp(
            if n % 2 == 1 { sorted[n / 2] } else { (sorted[n / 2 - 1] + sorted[n / 2]) / 2.0 },
            2,
        ))
    };
    let (check_passed, checks) =
        self_check(&frames, duration, &beats, &sections, &arc, &freqs, &picture_rows);
    let tempo_window_rounded = tempo_window.map(|(a, b)| (round_dp(a, 2), round_dp(b, 2)));
    let (unknowns, unknowns_timeline) = build_unknowns(
        &frames, duration, &beats, tempo_bpm, tempo_window_rounded,
        &sections, &freqs, &picture_rows,
    );
    let dyn_range = dynamic_range_db(&energies);
    let opt = |v: Option<f64>| v.map(|x| format!("{}", x)).unwrap_or_else(|| "null".into());
    let opt_list = |vs: &[Option<f64>]| {
        vs.iter().map(|v| opt(*v)).collect::<Vec<_>>().join(",")
    };
    let esc = |t: &str| t.replace('\\', "\\\\").replace('"', "\\\"");
    let texture_json = format!(
        "{{\"separation\":{{\"window_sec\":{},\"harmonic_fraction\":[{}],\"overall_harmonic_fraction\":{}}},\"timbre\":{{\"window_sec\":{},\"centroid_hz\":[{}],\"flatness\":[{}],\"rolloff_hz\":[{}],\"median_centroid_hz\":{},\"median_flatness\":{},\"median_rolloff_hz\":{}}}}}",
        WINDOW_SECONDS,
        harmonic_fractions.iter().map(|f| format!("{}", round_dp(*f, 3))).collect::<Vec<_>>().join(","),
        opt(overall_harmonic.map(|v| round_dp(v, 3))),
        WINDOW_SECONDS,
        opt_list(&timbre_result.centroid_hz),
        opt_list(&timbre_result.flatness),
        opt_list(&timbre_result.rolloff_hz),
        opt(timbre_result.median_centroid_hz),
        opt(timbre_result.median_flatness),
        opt(timbre_result.median_rolloff_hz),
    );
    let rows_json = |rows: &[Vec<f64>]| {
        rows.iter()
            .map(|r| format!("[{}]", r.iter().map(|v| format!("{}", v)).collect::<Vec<_>>().join(",")))
            .collect::<Vec<_>>().join(",")
    };
    let peakiness_json = format!(
        "{{\"window_sec\":{},\"windows\":[{}],\"peak_position_windows\":[{}],\"median\":{}}}",
        WINDOW_SECONDS,
        rows_json(&peakiness_rows),
        rows_json(&peak_position_rows),
        opt(pk_median),
    );
    let sections_json = sections.iter()
        .map(|(a, b, label)| format!(
            "{{\"start_sec\":{},\"end_sec\":{},\"label\":\"{}\",\"section_basis\":\"loudness\",\"naming_story\":[],\"story\":\"{} loudness section; naming not run; musical structure UNKNOWN\"}}", a, b, label, label))
        .collect::<Vec<_>>().join(",");
    let arc_json = arc.iter().map(|p| format!(
        "{{\"index\":{},\"start_sec\":{},\"end_sec\":{},\"duration_sec\":{},\"label\":\"{}\",\"mean_rms_db\":{},\"peak_rms_db\":{},\"bands\":{{\"bass\":{},\"mid\":{},\"treble\":{}}},\"onset_count\":{},\"onsets_per_minute\":{},\"change_db\":{},\"bass_change\":{}}}",
        p.index, p.start_sec, p.end_sec, p.duration_sec, p.label,
        p.mean_rms_db, p.peak_rms_db, p.bands.bass, p.bands.mid, p.bands.treble,
        p.onset_count, p.onsets_per_minute, opt(p.change_db), opt(p.bass_change),
    )).collect::<Vec<_>>().join(",");
    let checks_json = checks.iter().map(|c| format!(
        "{{\"name\":\"{}\",\"passed\":{},\"detail\":\"{}\"}}",
        c.name, c.passed, esc(&c.detail),
    )).collect::<Vec<_>>().join(",");
    let unknowns_json = unknowns.iter().map(|u| format!(
        "{{\"topic\":\"{}\",\"what\":\"{}\",\"evidence\":\"{}\"}}",
        u.topic, esc(&u.what), esc(&u.evidence),
    )).collect::<Vec<_>>().join(",");
    let unknowns_timeline_json = unknowns_timeline.iter().map(|(start, kinds)| format!(
        "{{\"start_sec\":{},\"unknowns\":[{}]}}",
        start,
        kinds.iter().map(|k| format!("\"{}\"", k)).collect::<Vec<_>>().join(","),
    )).collect::<Vec<_>>().join(",");
    let structure_json = format!(
        "{{\"sections\":[{}],\"arc\":[{}],\"dynamic_range_db\":{},\"self_check\":{{\"passed\":{},\"checks\":[{}]}},\"unknowns\":[{}],\"unknowns_timeline\":[{}]}}",
        sections_json, arc_json, dyn_range, check_passed, checks_json,
        unknowns_json, unknowns_timeline_json,
    );
    let tempo_json = match tempo_bpm {
        Some(t) => t.to_string(),
        None => "null".to_string(),
    };
    let tempo_window_json = match tempo_window {
        Some((a, b)) => format!("[{:.2},{:.2}]", a, b),
        None => "null".to_string(),
    };
    // B6 median over voiced frames only, null when none.
    let mut voiced: Vec<f64> = pitch_hz.iter().flatten().copied().collect();
    voiced.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let median_pitch = if voiced.is_empty() { None } else {
        let n = voiced.len();
        Some(round_dp(if n % 2 == 1 { voiced[n / 2] }
                      else { (voiced[n / 2 - 1] + voiced[n / 2]) / 2.0 }, 2))
    };
    println!(
        "{{\"schema_version\":\"{}\",\"sample_rate\":{},\"window_seconds\":{},\"engine\":\"rust\",\"duration_sec\":{},\"too_short\":{},\"frequencies_hz\":[{}],\"windows\":[{}],\"melody\":{{\"frame_sec\":{},\"pitch_hz\":[{}],\"median_pitch_hz\":{},\"voiced_frames\":{},\"pitch_null_frames\":{},\"source\":[{}],\"contested\":[{}]}},\"rhythm\":{{\"beats_sec\":[{}],\"tempo_bpm\":{},\"tempo_window\":{}}},\"texture\":{},\"peakiness\":{},\"structure\":{}}}",
        SCHEMA_VERSION,
        SAMPLE_RATE,
        WINDOW_SECONDS,
        round_dp(duration, 3),
        duration < WINDOW_SECONDS / 2.0,
        freqs.iter().map(|v| format!("{:.4}", v)).collect::<Vec<_>>().join(","),
        windows_json.join(","),
        MELODY_FRAME_SEC,
        pitch_hz.iter().map(|v| match v {
            Some(p) => format!("{:.2}", round_dp(*p, 2)),
            None => "null".to_string(),
        }).collect::<Vec<_>>().join(","),
        opt(median_pitch),
        voiced.len(),
        pitch_hz.len() - voiced.len(),
        source.iter().map(|s| format!("\"{}\"", s)).collect::<Vec<_>>().join(","),
        contested.iter().map(|c| c.to_string()).collect::<Vec<_>>().join(","),
        beats.iter().map(|v| format!("{:.3}", v)).collect::<Vec<_>>().join(","),
        tempo_json,
        tempo_window_json,
        texture_json,
        peakiness_json,
        structure_json
    );
}
