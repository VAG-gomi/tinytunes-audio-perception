//! MP4 demux + AAC-LC decoder: std-only Rust port of
//! `ministries/mp4.py`, `ministries/aac.py`,
//! `ministries/aac_tables.py`, and the AAC REPORT/discards
//! contract in `ministries/decoder.py` (`aac_discards`,
//! `aac_probe_report`).
//!
//! Owned: ISO-BMFF box parsing, the mp4a audio track, sample
//! tables (stsz/stz2, stco/co64, stsc, stts), edit-list
//! initial offset, raw AAC access units; AAC Low Complexity,
//! mono/stereo, SCE/CPE/LFE elements, ics_info (long/start/
//! short/stop window sequences, sine and KBD windows),
//! section/scalefactor/spectral Huffman data (standard
//! ISO/IEC 14496-3 codebooks), pulse data, TNS, PNS, M/S and
//! intensity stereo, IMDCT via FFT, overlap-add. AAC is
//! lossy: samples are reconstructed.
//!
//! Honest bounds (error string starts with `FALLBACK:`,
//! reason named exactly as in Python, never guessed):
//! fragmented MP4 (moof), non-mp4a audio codecs, encrypted
//! tracks, mp4a without AudioSpecificConfig, SBR/PS
//! (HE-AAC), non-LC object types (Main/SSR/LTP/ER/LD/ELD…),
//! 960-sample frames, depends-on-core-coder, extension flag,
//! PCE channel config, >2 channels, explicit sample rate,
//! missing sample tables, AAC prediction/LTP data, gain
//! control, coupling channel elements, program config
//! elements, SBR/PS extension payloads in fill elements.
//! Corrupt streams return a plain (non-`FALLBACK:`) error
//! carrying the Python `Mp4Error`/`AacError` message.

use std::collections::HashMap;
use std::sync::OnceLock;

/// Decoded MP4/AAC audio at native rate/channels, with the
/// Python discards list and probe report as JSON strings.
pub struct AacDecoded {
    /// Per-channel samples (edit-list priming trimmed).
    pub channels: Vec<Vec<f64>>,
    pub sample_rate: u32,
    /// JSON array: `decoder.aac_discards(info, stats)`.
    pub discards_json: String,
    /// JSON object: `decoder.aac_probe_report(info, stats)`.
    pub report_json: String,
}

/// True when `scan_mp4` finds an MP4 (ftyp/moov) carrying a
/// sound track — including variants that then fall back
/// honestly in [`decode_mp4_aac`].
pub fn is_mp4(bytes: &[u8]) -> bool {
    scan_mp4(bytes).is_some()
}

fn fallback_err(reason: &str) -> String {
    format!("FALLBACK: {reason}")
}

// ------------------------------------------------------------- MP4 demux

const SAMPLE_RATES: [u32; 13] = [
    96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000,
    11025, 8000, 7350,
];

fn object_type_name(object_type: u32) -> String {
    let name = match object_type {
        1 => "AAC Main",
        2 => "AAC LC",
        3 => "AAC SSR",
        4 => "AAC LTP",
        5 => "SBR (HE-AAC)",
        6 => "AAC Scalable",
        17 => "ER AAC LC",
        19 => "ER AAC LTP",
        20 => "ER AAC Scalable",
        21 => "ER AAC TwinVQ",
        22 => "ER BSAC",
        23 => "ER AAC LD",
        29 => "PS (HE-AAC v2)",
        39 => "ER AAC ELD",
        _ => return format!("AAC object type {object_type}"),
    };
    name.to_string()
}

#[derive(Default)]
struct Mp4Info {
    sample_rate: u32,
    channels: u32,
    object_type: u32,
    sampling_index: u32,
    channel_config: u32,
    frames: usize,
    sample_sizes: Vec<u64>,
    sample_offsets: Vec<u64>,
    duration_sec: f64,
    bitrate_bps: Option<u64>,
    max_bitrate_bps: Option<u64>,
    edit_offset_samples: i64,
    fallback_reason: Option<String>,
    sbr_present: bool,
    ps_present: bool,
    frame_length_flag: u32,
    depends_on_core_coder: u32,
    extension_flag: u32,
}

impl Mp4Info {
    fn format_name(&self) -> String {
        let name = object_type_name(self.object_type)
            .to_lowercase()
            .replace(' ', "-")
            .replace('(', "")
            .replace(')', "");
        format!("mp4-{name}")
    }
    fn samples_per_frame(&self) -> u64 {
        if self.frame_length_flag != 0 {
            960
        } else {
            1024
        }
    }
}

/// Yield (type, body_start, body_end) for boxes in range,
/// exactly as Python `_boxes` (size 1 = 64-bit size,
/// size 0 = to end of range, stop on a malformed header).
fn boxes(bytes: &[u8], start: usize, end: usize) -> Vec<([u8; 4], usize, usize)> {
    let mut out = Vec::new();
    let mut pos = start;
    while pos + 8 <= end {
        if pos + 8 > bytes.len() {
            break;
        }
        let mut size = u32be(bytes, pos).unwrap_or(0) as u64;
        let typ = [
            bytes[pos + 4],
            bytes[pos + 5],
            bytes[pos + 6],
            bytes[pos + 7],
        ];
        let mut header = 8u64;
        if size == 1 {
            if pos + 16 > bytes.len() {
                break;
            }
            size = u64be(bytes, pos + 8).unwrap_or(0);
            header = 16;
        } else if size == 0 {
            size = (end - pos) as u64;
        }
        if size < header || pos as u64 + size > end as u64 + 8 {
            break;
        }
        out.push((typ, pos + header as usize, pos + size as usize));
        pos += size as usize;
    }
    out
}

fn slice_clamped(bytes: &[u8], start: usize, end: usize) -> &[u8] {
    if start >= bytes.len() || end <= start {
        return &[];
    }
    &bytes[start..end.min(bytes.len())]
}

fn u16be(d: &[u8], o: usize) -> Option<u16> {
    Some(u16::from_be_bytes([*d.get(o)?, *d.get(o + 1)?]))
}
fn u32be(d: &[u8], o: usize) -> Option<u32> {
    Some(u32::from_be_bytes([
        *d.get(o)?,
        *d.get(o + 1)?,
        *d.get(o + 2)?,
        *d.get(o + 3)?,
    ]))
}
fn u64be(d: &[u8], o: usize) -> Option<u64> {
    let mut b = [0u8; 8];
    b.copy_from_slice(d.get(o..o + 8)?);
    Some(u64::from_be_bytes(b))
}
fn i32be(d: &[u8], o: usize) -> Option<i32> {
    u32be(d, o).map(|v| v as i32)
}
fn i64be(d: &[u8], o: usize) -> Option<i64> {
    u64be(d, o).map(|v| v as i64)
}

#[derive(Default)]
struct Esds {
    max_bitrate: u32,
    avg_bitrate: u32,
    asc: Vec<u8>,
}

/// Walk MPEG-4 descriptors in esds; return decoder config.
fn parse_esds(data: &[u8]) -> Esds {
    let mut out = Esds::default();
    // version/flags 4 bytes, then descriptors: tag, length (7-bit varint)
    let mut stack: Vec<(usize, usize)> = vec![(4, data.len())];
    while let Some((mut i, limit)) = stack.pop() {
        while i + 2 <= limit {
            if i >= data.len() {
                break;
            }
            let tag = data[i];
            i += 1;
            let mut length = 0usize;
            for _ in 0..4 {
                if i >= limit || i >= data.len() {
                    break;
                }
                let b = data[i];
                i += 1;
                length = (length << 7) | (b & 0x7F) as usize;
                if b & 0x80 == 0 {
                    break;
                }
            }
            let body_end = limit.min(i + length);
            match tag {
                0x03 => {
                    // ES_Descriptor
                    let mut j = i + 3; // ES_ID(2) + flags(1)
                    let flags = if i + 2 < body_end {
                        data.get(i + 2).copied().unwrap_or(0)
                    } else {
                        0
                    };
                    if flags & 0x80 != 0 {
                        j += 2;
                    }
                    if flags & 0x40 != 0 {
                        j += 1 + if j < body_end {
                            data.get(j).copied().unwrap_or(0) as usize
                        } else {
                            0
                        };
                    }
                    if flags & 0x20 != 0 {
                        j += 2;
                    }
                    stack.push((j, body_end));
                }
                0x04 => {
                    // DecoderConfigDescriptor
                    if i + 13 <= body_end {
                        out.max_bitrate = u32be(data, i + 5).unwrap_or(0);
                        out.avg_bitrate = u32be(data, i + 9).unwrap_or(0);
                        stack.push((i + 13, body_end));
                    }
                }
                0x05 => {
                    // DecoderSpecificInfo = ASC
                    out.asc = slice_clamped(data, i, body_end).to_vec();
                }
                _ => {}
            }
            i = body_end;
        }
    }
    out
}

#[derive(Default)]
struct Asc {
    object_type: u32,
    core_object_type: Option<u32>,
    sampling_index: u32,
    sample_rate: u32,
    channel_config: u32,
    sbr_present: bool,
    ps_present: bool,
    frame_length_flag: u32,
    depends_on_core_coder: u32,
    extension_flag: u32,
}

/// AudioSpecificConfig bit parsing (incl. SBR/PS extension).
fn parse_asc(asc: &[u8]) -> Result<Asc, String> {
    if asc.len() < 2 {
        return Err("AudioSpecificConfig too short".to_string());
    }
    let mut pos = 0usize;
    let total = asc.len() * 8;
    let get = |n: usize, pos: &mut usize| -> Result<u32, String> {
        if *pos + n > total {
            return Err("AudioSpecificConfig too short".to_string());
        }
        let mut v = 0u32;
        for _ in 0..n {
            let bit = (asc[*pos >> 3] >> (7 - (*pos & 7))) & 1;
            v = (v << 1) | bit as u32;
            *pos += 1;
        }
        Ok(v)
    };
    let mut out = Asc::default();
    let mut object_type = get(5, &mut pos)?;
    if object_type == 31 {
        object_type = 32 + get(6, &mut pos)?;
    }
    out.object_type = object_type;
    let sampling_index = get(4, &mut pos)?;
    if sampling_index == 0xF {
        out.sample_rate = get(24, &mut pos)?;
        out.sampling_index = 0xF;
    } else {
        out.sampling_index = sampling_index;
        out.sample_rate = SAMPLE_RATES
            .get(sampling_index as usize)
            .copied()
            .unwrap_or(0);
    }
    out.channel_config = get(4, &mut pos)?;
    if object_type == 5 || object_type == 29 {
        out.sbr_present = true;
        out.ps_present = object_type == 29;
        let ext_index = get(4, &mut pos)?;
        if ext_index == 0xF {
            get(24, &mut pos)?;
        }
        object_type = get(5, &mut pos)?;
        if object_type == 31 {
            object_type = 32 + get(6, &mut pos)?;
        }
        out.core_object_type = Some(object_type);
    }
    // GASpecificConfig for AAC object types
    if matches!(object_type, 1 | 2 | 3 | 4 | 6 | 7 | 17 | 19 | 20 | 21 | 22 | 23) {
        out.frame_length_flag = get(1, &mut pos)?;
        out.depends_on_core_coder = get(1, &mut pos)?;
        if out.depends_on_core_coder != 0 {
            get(14, &mut pos)?;
        }
        out.extension_flag = get(1, &mut pos)?;
    }
    Ok(out)
}

#[derive(Default)]
struct Track {
    edit_offset: i64,
    timescale: Option<u64>,
    md_duration: u64,
    handler: Option<[u8; 4]>,
    codec: Option<[u8; 4]>,
    channels_entry: u32,
    rate_entry: u32,
    esds: Option<Esds>,
    encrypted: bool,
    sizes: Option<Vec<u64>>,
    chunk_offsets: Option<Vec<u64>>,
    stsc: Option<Vec<(u64, u64, u64)>>,
    stts_duration: u64,
}

/// Parse one trak; return it if it is a sound track.
fn track_audio(bytes: &[u8], start: usize, end: usize) -> Option<Track> {
    let mut track = Track::default();
    for (typ, bs, be) in boxes(bytes, start, end) {
        if &typ == b"edts" {
            for (t2, s2, e2) in boxes(bytes, bs, be) {
                if &t2 == b"elst" {
                    let data = slice_clamped(bytes, s2, e2);
                    if data.len() >= 8 {
                        let version = data[0];
                        let count = u32be(data, 4).unwrap_or(0);
                        if count != 0
                            && data.len() >= if version != 0 { 20 } else { 16 }
                        {
                            let media_time = if version != 0 {
                                i64be(data, 16)
                            } else {
                                i32be(data, 12).map(|v| v as i64)
                            };
                            if let Some(mt) = media_time {
                                if mt > 0 {
                                    track.edit_offset = mt;
                                }
                            }
                        }
                    }
                }
            }
        } else if &typ == b"mdia" {
            for (t2, s2, e2) in boxes(bytes, bs, be) {
                if &t2 == b"mdhd" {
                    let data = slice_clamped(bytes, s2, e2);
                    if data.len() >= 24 {
                        let version = data[0];
                        if version != 0 {
                            if let (Some(ts), Some(dur)) =
                                (u32be(data, 20), u64be(data, 24))
                            {
                                track.timescale = Some(ts as u64);
                                track.md_duration = dur;
                            }
                        } else if let (Some(ts), Some(dur)) =
                            (u32be(data, 12), u32be(data, 16))
                        {
                            track.timescale = Some(ts as u64);
                            track.md_duration = dur as u64;
                        }
                    }
                } else if &t2 == b"hdlr" {
                    let data = slice_clamped(bytes, s2, e2);
                    if data.len() >= 12 {
                        track.handler =
                            Some([data[8], data[9], data[10], data[11]]);
                    }
                } else if &t2 == b"minf" {
                    parse_minf(bytes, s2, e2, &mut track);
                }
            }
        }
    }
    if track.handler.as_ref() != Some(b"soun") {
        return None;
    }
    Some(track)
}

fn parse_minf(bytes: &[u8], start: usize, end: usize, track: &mut Track) {
    for (typ, bs, be) in boxes(bytes, start, end) {
        if &typ != b"stbl" {
            continue;
        }
        for (t2, s2, e2) in boxes(bytes, bs, be) {
            let data = slice_clamped(bytes, s2, e2);
            if &t2 == b"stsd" {
                parse_stsd(data, track);
            } else if &t2 == b"stsz" && data.len() >= 12 {
                let sample_size = u32be(data, 4).unwrap_or(0) as u64;
                let count = u32be(data, 8).unwrap_or(0) as usize;
                if sample_size != 0 {
                    // Corrupt-count guard (Python would try to
                    // allocate the list too): ~51 h of AAC frames.
                    track.sizes = Some(vec![sample_size; count.min(8_000_000)]);
                } else {
                    let avail = (data.len() - 12) / 4;
                    let n = count.min(avail);
                    track.sizes = Some(
                        (0..n)
                            .map(|i| u32be(data, 12 + 4 * i).unwrap_or(0) as u64)
                            .collect(),
                    );
                }
            } else if &t2 == b"stz2" && data.len() >= 12 {
                let field_size = data[7];
                let count = u32be(data, 8).unwrap_or(0) as usize;
                let mut sizes = Vec::new();
                if field_size == 4 {
                    for i in 0..count {
                        match data.get(12 + i / 2) {
                            Some(byte) => sizes.push(if i % 2 == 0 {
                                (byte >> 4) as u64
                            } else {
                                (byte & 0xF) as u64
                            }),
                            None => break,
                        }
                    }
                } else if field_size == 8 {
                    sizes = data[12..data.len().min(12 + count)]
                        .iter()
                        .map(|b| *b as u64)
                        .collect();
                } else if field_size == 16 {
                    let avail = (data.len() - 12) / 2;
                    sizes = (0..count.min(avail))
                        .map(|i| u16be(data, 12 + 2 * i).unwrap_or(0) as u64)
                        .collect();
                }
                track.sizes = Some(sizes);
            } else if (&t2 == b"stco" || &t2 == b"co64") && data.len() >= 8 {
                let count = u32be(data, 4).unwrap_or(0) as usize;
                if &t2 == b"stco" {
                    let avail = (data.len() - 8) / 4;
                    track.chunk_offsets = Some(
                        (0..count.min(avail))
                            .map(|i| u32be(data, 8 + 4 * i).unwrap_or(0) as u64)
                            .collect(),
                    );
                } else {
                    let avail = (data.len() - 8) / 8;
                    track.chunk_offsets = Some(
                        (0..count.min(avail))
                            .map(|i| u64be(data, 8 + 8 * i).unwrap_or(0))
                            .collect(),
                    );
                }
            } else if &t2 == b"stsc" && data.len() >= 8 {
                let count = u32be(data, 4).unwrap_or(0) as usize;
                let avail = (data.len() - 8) / 12;
                track.stsc = Some(
                    (0..count.min(avail))
                        .map(|i| {
                            (
                                u32be(data, 8 + 12 * i).unwrap_or(0) as u64,
                                u32be(data, 12 + 12 * i).unwrap_or(0) as u64,
                                u32be(data, 16 + 12 * i).unwrap_or(0) as u64,
                            )
                        })
                        .collect(),
                );
            } else if &t2 == b"stts" && data.len() >= 8 {
                let count = u32be(data, 4).unwrap_or(0) as usize;
                let avail = (data.len() - 8) / 8;
                let mut total = 0u64;
                for i in 0..count.min(avail) {
                    let n = u32be(data, 8 + 8 * i).unwrap_or(0) as u64;
                    let delta = u32be(data, 12 + 8 * i).unwrap_or(0) as u64;
                    total = total.saturating_add(n.saturating_mul(delta));
                }
                track.stts_duration = total;
            }
        }
    }
}

fn parse_stsd(data: &[u8], track: &mut Track) {
    if data.len() < 16 {
        return;
    }
    let count = u32be(data, 4).unwrap_or(0);
    let mut pos = 8usize;
    for _ in 0..count {
        if pos + 8 > data.len() {
            return;
        }
        let size = u32be(data, pos).unwrap_or(0) as usize;
        let typ = [data[pos + 4], data[pos + 5], data[pos + 6], data[pos + 7]];
        let body = slice_clamped(data, pos + 8, pos.saturating_add(size));
        track.codec = Some(typ);
        if &typ == b"mp4a" && body.len() >= 28 {
            let version = u16be(body, 8).unwrap_or(0);
            track.channels_entry = u16be(body, 16).unwrap_or(0) as u32;
            // sample_size_entry at body[18:20] is not used further.
            track.rate_entry = u32be(body, 24).unwrap_or(0) >> 16;
            let mut child_start = 28usize;
            if version == 1 && body.len() >= 44 {
                child_start = 44;
            } else if version == 2 && body.len() >= 64 {
                child_start = 64;
            }
            // child boxes inside sample entry
            let mut cpos = child_start;
            while cpos + 8 <= body.len() {
                let csize = u32be(body, cpos).unwrap_or(0) as usize;
                if csize < 8 {
                    break;
                }
                let ctyp = [
                    body[cpos + 4],
                    body[cpos + 5],
                    body[cpos + 6],
                    body[cpos + 7],
                ];
                let cbody = slice_clamped(body, cpos + 8, cpos.saturating_add(csize));
                if &ctyp == b"esds" {
                    track.esds = Some(parse_esds(cbody));
                } else if &ctyp == b"sinf" || &ctyp == b"enca" {
                    track.encrypted = true;
                }
                // "chan" is recorded by Python but never used.
                cpos += csize;
            }
        } else if &typ == b"enca" {
            track.encrypted = true;
        }
        pos += if size >= 8 { size } else { data.len() };
    }
}

fn sample_offsets(track: &Track) -> Result<Vec<u64>, String> {
    let sizes = track.sizes.as_deref().unwrap_or(&[]);
    let chunks = track.chunk_offsets.as_deref().unwrap_or(&[]);
    let stsc = track.stsc.as_deref().unwrap_or(&[]);
    if sizes.is_empty() || chunks.is_empty() || stsc.is_empty() {
        return Err("MP4 audio track missing sample tables".to_string());
    }
    // samples per chunk from stsc runs
    let mut per_chunk = Vec::with_capacity(chunks.len());
    for ci in 0..chunks.len() {
        let mut spc = stsc[0].1;
        for (first, n, _desc) in stsc {
            if ci as u64 + 1 >= *first {
                spc = *n;
            }
        }
        per_chunk.push(spc);
    }
    let mut offsets = Vec::new();
    let mut idx = 0usize;
    for (ci, chunk_off) in chunks.iter().enumerate() {
        let mut off = *chunk_off;
        for _ in 0..per_chunk[ci] {
            if idx >= sizes.len() {
                break;
            }
            offsets.push(off);
            off += sizes[idx];
            idx += 1;
        }
    }
    if offsets.len() != sizes.len() {
        // Some muxers: last chunk may hold remainder; trust sizes.
        if offsets.len() < sizes.len() {
            return Err(format!(
                "sample table mismatch: {} offsets for {} samples",
                offsets.len(),
                sizes.len()
            ));
        }
        offsets.truncate(sizes.len());
    }
    Ok(offsets)
}

fn latin1(bytes: &[u8; 4]) -> String {
    bytes.iter().map(|b| *b as char).collect()
}

/// PROBE: info if this is an MP4 with a sound track, else
/// None. `fallback_reason` set for variants not owned.
fn scan_mp4(bytes: &[u8]) -> Option<Mp4Info> {
    let top = boxes(bytes, 0, bytes.len());
    let has = |name: &[u8; 4]| top.iter().any(|(t, _, _)| t == name);
    if !has(b"ftyp") && !has(b"moov") {
        return None;
    }
    if !has(b"moov") {
        return None;
    }
    let fragmented = has(b"moof");
    let mut audio: Option<Track> = None;
    for (typ, bs, be) in &top {
        if typ != b"moov" {
            continue;
        }
        for (t2, s2, e2) in boxes(bytes, *bs, *be) {
            if &t2 == b"trak" {
                if let Some(track) = track_audio(bytes, s2, e2) {
                    if audio.is_none() {
                        audio = Some(track);
                    }
                }
            }
        }
    }
    let audio = audio?;
    let codec = audio.codec;
    let (asc, avg_bitrate, max_bitrate) = match &audio.esds {
        Some(esds) => (esds.asc.clone(), esds.avg_bitrate, esds.max_bitrate),
        None => (Vec::new(), 0, 0),
    };
    let mut info = Mp4Info {
        sample_rate: audio.rate_entry,
        channels: audio.channels_entry,
        frames: audio.sizes.as_ref().map_or(0, |s| s.len()),
        edit_offset_samples: audio.edit_offset,
        bitrate_bps: if avg_bitrate != 0 {
            Some(avg_bitrate as u64)
        } else {
            None
        },
        max_bitrate_bps: if max_bitrate != 0 {
            Some(max_bitrate as u64)
        } else {
            None
        },
        ..Default::default()
    };
    if fragmented {
        info.fallback_reason =
            Some("fragmented MP4 (moof) is not owned yet".to_string());
        return Some(info);
    }
    if codec.as_ref() != Some(b"mp4a") {
        let codec_repr = match &codec {
            Some(c) => format!("'{}'", latin1(c)),
            None => "None".to_string(),
        };
        info.fallback_reason = Some(format!(
            "MP4 audio codec {codec_repr} is not owned yet (mp4a/AAC only)"
        ));
        return Some(info);
    }
    if audio.encrypted {
        info.fallback_reason =
            Some("encrypted MP4 audio track is not owned".to_string());
        return Some(info);
    }
    if asc.is_empty() {
        info.fallback_reason = Some(
            "mp4a track without AudioSpecificConfig (esds) is not owned yet"
                .to_string(),
        );
        return Some(info);
    }
    let cfg = match parse_asc(&asc) {
        Ok(cfg) => cfg,
        Err(exc) => {
            info.fallback_reason = Some(exc);
            return Some(info);
        }
    };
    info.object_type = cfg.core_object_type.unwrap_or(cfg.object_type);
    info.sampling_index = cfg.sampling_index;
    info.channel_config = cfg.channel_config;
    if cfg.sample_rate != 0 {
        info.sample_rate = cfg.sample_rate;
    }
    info.sbr_present = cfg.sbr_present;
    info.ps_present = cfg.ps_present;
    info.frame_length_flag = cfg.frame_length_flag;
    info.depends_on_core_coder = cfg.depends_on_core_coder;
    info.extension_flag = cfg.extension_flag;
    if info.channel_config != 0 {
        info.channels = if info.channel_config == 7 {
            8
        } else {
            info.channel_config
        };
    }
    let offsets = match sample_offsets(&audio) {
        Ok(offsets) => offsets,
        Err(exc) => {
            info.fallback_reason = Some(exc);
            return Some(info);
        }
    };
    info.sample_sizes = audio.sizes.clone().unwrap_or_default();
    info.sample_offsets = offsets;
    info.frames = info.sample_sizes.len();
    let timescale = audio
        .timescale
        .filter(|t| *t != 0)
        .unwrap_or(info.sample_rate as u64);
    let dur_units = if audio.stts_duration != 0 {
        audio.stts_duration
    } else {
        audio.md_duration
    };
    if timescale != 0 {
        info.duration_sec = dur_units as f64 / timescale as f64;
    }
    if info.duration_sec == 0.0 && info.sample_rate != 0 {
        info.duration_sec = info.frames as f64 * info.samples_per_frame() as f64
            / info.sample_rate as f64;
    }
    if info.bitrate_bps.is_none() && info.duration_sec != 0.0 {
        info.bitrate_bps = Some(
            (info.sample_sizes.iter().sum::<u64>() as f64 * 8.0
                / info.duration_sec) as u64,
        );
    }
    // Honesty bounds for the AAC step.
    if info.sbr_present || info.ps_present {
        info.fallback_reason = Some(
            "HE-AAC (SBR/PS) is not owned yet; AAC-LC core alone would \
             misreport the hearing"
                .to_string(),
        );
    } else if info.object_type != 2 {
        info.fallback_reason = Some(format!(
            "{} is not owned yet (AAC LC only)",
            object_type_name(info.object_type)
        ));
    } else if info.frame_length_flag != 0 {
        info.fallback_reason =
            Some("960-sample AAC frame length is not owned yet".to_string());
    } else if info.depends_on_core_coder != 0 {
        info.fallback_reason =
            Some("AAC depends-on-core-coder is not owned yet".to_string());
    } else if info.extension_flag != 0 {
        info.fallback_reason =
            Some("AAC extension flag (ER tools) is not owned yet".to_string());
    } else if info.channel_config == 0 {
        info.fallback_reason = Some(
            "AAC channel configuration in PCE is not owned yet".to_string(),
        );
    } else if info.channels > 2 {
        info.fallback_reason = Some(format!(
            "AAC {}-channel layout is not owned yet (mono/stereo only)",
            info.channels
        ));
    } else if info.sampling_index as usize >= SAMPLE_RATES.len() {
        info.fallback_reason =
            Some("explicit AAC sample rate is not owned yet".to_string());
    }
    Some(info)
}

// ------------------------------------------------------------- AAC tables

// Scalefactor band offsets (ISO/IEC 14496-3 Tables
// 4.129-4.147), by sampling-frequency index.
const SWB_LONG: &[&[u16]] = &[
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 156, 172, 188, 212, 240, 276, 320, 384, 448, 512, 576, 640, 704, 768, 832, 896, 960, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 156, 172, 188, 212, 240, 276, 320, 384, 448, 512, 576, 640, 704, 768, 832, 896, 960, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 64, 72, 80, 88, 100, 112, 124, 140, 156, 172, 192, 216, 240, 268, 304, 344, 384, 424, 464, 504, 544, 584, 624, 664, 704, 744, 784, 824, 864, 904, 944, 984, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 160, 176, 196, 216, 240, 264, 292, 320, 352, 384, 416, 448, 480, 512, 544, 576, 608, 640, 672, 704, 736, 768, 800, 832, 864, 896, 928, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 160, 176, 196, 216, 240, 264, 292, 320, 352, 384, 416, 448, 480, 512, 544, 576, 608, 640, 672, 704, 736, 768, 800, 832, 864, 896, 928, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 160, 176, 196, 216, 240, 264, 292, 320, 352, 384, 416, 448, 480, 512, 544, 576, 608, 640, 672, 704, 736, 768, 800, 832, 864, 896, 928, 960, 992, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 52, 60, 68, 76, 84, 92, 100, 108, 116, 124, 136, 148, 160, 172, 188, 204, 220, 240, 260, 284, 308, 336, 364, 396, 432, 468, 508, 552, 600, 652, 704, 768, 832, 896, 960, 1024],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 52, 60, 68, 76, 84, 92, 100, 108, 116, 124, 136, 148, 160, 172, 188, 204, 220, 240, 260, 284, 308, 336, 364, 396, 432, 468, 508, 552, 600, 652, 704, 768, 832, 896, 960, 1024],
    &[0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 100, 112, 124, 136, 148, 160, 172, 184, 196, 212, 228, 244, 260, 280, 300, 320, 344, 368, 396, 424, 456, 492, 532, 572, 616, 664, 716, 772, 832, 896, 960, 1024],
    &[0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 100, 112, 124, 136, 148, 160, 172, 184, 196, 212, 228, 244, 260, 280, 300, 320, 344, 368, 396, 424, 456, 492, 532, 572, 616, 664, 716, 772, 832, 896, 960, 1024],
    &[0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 100, 112, 124, 136, 148, 160, 172, 184, 196, 212, 228, 244, 260, 280, 300, 320, 344, 368, 396, 424, 456, 492, 532, 572, 616, 664, 716, 772, 832, 896, 960, 1024],
    &[0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144, 156, 172, 188, 204, 220, 236, 252, 268, 288, 308, 328, 348, 372, 396, 420, 448, 476, 508, 544, 580, 620, 664, 712, 764, 820, 880, 944, 1024],
    &[0, 12, 24, 36, 48, 60, 72, 84, 96, 108, 120, 132, 144, 156, 172, 188, 204, 220, 236, 252, 268, 288, 308, 328, 348, 372, 396, 420, 448, 476, 508, 544, 580, 620, 664, 712, 764, 820, 880, 944, 1024],
];
const SWB_SHORT: &[&[u16]] = &[
    &[0, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 92, 128],
    &[0, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 92, 128],
    &[0, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 92, 128],
    &[0, 4, 8, 12, 16, 20, 28, 36, 44, 56, 68, 80, 96, 112, 128],
    &[0, 4, 8, 12, 16, 20, 28, 36, 44, 56, 68, 80, 96, 112, 128],
    &[0, 4, 8, 12, 16, 20, 28, 36, 44, 56, 68, 80, 96, 112, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 36, 44, 52, 64, 76, 92, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 36, 44, 52, 64, 76, 92, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 60, 72, 88, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 60, 72, 88, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 60, 72, 88, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 36, 44, 52, 60, 72, 88, 108, 128],
    &[0, 4, 8, 12, 16, 20, 24, 28, 36, 44, 52, 60, 72, 88, 108, 128],
];
const TNS_MAX_BANDS_LONG: [usize; 13] =
    [31, 31, 34, 40, 42, 51, 46, 46, 42, 42, 42, 39, 39];
const TNS_MAX_BANDS_SHORT: [usize; 13] =
    [9, 9, 10, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14];

fn pow43(q: i32) -> f64 {
    // Python POW43 table: i ** (4.0 / 3.0) for i in range(8192).
    (q.unsigned_abs() as f64).powf(4.0 / 3.0)
}
fn gain(sf: i32) -> f64 {
    // Python GAINS table: 2.0 ** ((sf - 100) / 4.0).
    2.0f64.powf((sf - 100) as f64 / 4.0)
}

// AAC Huffman codebooks: standard ISO/IEC 14496-3 tables,
// (code, bits, index) triples sorted by index, transcribed
// from ministries/aac_tables.py.
const BOOK1: &[(u32, u8, u16)] = &[(2040,11,0), (497,9,1), (2045,11,2), (1013,10,3), (104,7,4), (1008,10,5), (2039,11,6), (492,9,7), (2037,11,8), (1009,10,9), (114,7,10), (1012,10,11), (116,7,12), (17,5,13), (118,7,14), (491,9,15), (108,7,16), (1014,10,17), (2044,11,18), (481,9,19), (2033,11,20), (496,9,21), (97,7,22), (502,9,23), (2034,11,24), (490,9,25), (2043,11,26), (498,9,27), (105,7,28), (493,9,29), (119,7,30), (23,5,31), (111,7,32), (486,9,33), (100,7,34), (485,9,35), (103,7,36), (21,5,37), (98,7,38), (18,5,39), (0,1,40), (20,5,41), (101,7,42), (22,5,43), (109,7,44), (489,9,45), (99,7,46), (484,9,47), (107,7,48), (19,5,49), (113,7,50), (483,9,51), (112,7,52), (499,9,53), (2046,11,54), (487,9,55), (2035,11,56), (495,9,57), (96,7,58), (494,9,59), (2032,11,60), (482,9,61), (2042,11,62), (1011,10,63), (106,7,64), (488,9,65), (117,7,66), (16,5,67), (115,7,68), (500,9,69), (110,7,70), (1015,10,71), (2038,11,72), (480,9,73), (2041,11,74), (1010,10,75), (102,7,76), (501,9,77), (2047,11,78), (503,9,79), (2036,11,80)];
const BOOK2: &[(u32, u8, u16)] = &[(499,9,0), (111,7,1), (509,9,2), (235,8,3), (35,6,4), (234,8,5), (503,9,6), (232,8,7), (506,9,8), (242,8,9), (45,6,10), (112,7,11), (32,6,12), (6,5,13), (43,6,14), (110,7,15), (40,6,16), (233,8,17), (505,9,18), (102,7,19), (248,8,20), (231,8,21), (27,6,22), (241,8,23), (500,9,24), (107,7,25), (501,9,26), (236,8,27), (42,6,28), (108,7,29), (44,6,30), (10,5,31), (39,6,32), (103,7,33), (26,6,34), (245,8,35), (36,6,36), (8,5,37), (31,6,38), (9,5,39), (0,3,40), (7,5,41), (29,6,42), (11,5,43), (48,6,44), (239,8,45), (28,6,46), (100,7,47), (30,6,48), (12,5,49), (41,6,50), (243,8,51), (47,6,52), (240,8,53), (508,9,54), (113,7,55), (498,9,56), (244,8,57), (33,6,58), (230,8,59), (247,8,60), (104,7,61), (504,9,62), (238,8,63), (34,6,64), (101,7,65), (49,6,66), (2,4,67), (38,6,68), (237,8,69), (37,6,70), (106,7,71), (507,9,72), (114,7,73), (510,9,74), (105,7,75), (46,6,76), (246,8,77), (511,9,78), (109,7,79), (502,9,80)];
const BOOK3: &[(u32, u8, u16)] = &[(0,1,0), (9,4,1), (239,8,2), (11,4,3), (25,5,4), (240,8,5), (491,9,6), (486,9,7), (1010,10,8), (10,4,9), (53,6,10), (495,9,11), (52,6,12), (55,6,13), (489,9,14), (493,9,15), (487,9,16), (1011,10,17), (494,9,18), (1005,10,19), (8186,13,20), (492,9,21), (498,9,22), (2041,11,23), (2040,11,24), (1016,10,25), (4088,12,26), (8,4,27), (56,6,28), (1014,10,29), (54,6,30), (117,7,31), (1009,10,32), (1003,10,33), (1004,10,34), (4084,12,35), (24,5,36), (118,7,37), (2036,11,38), (57,6,39), (116,7,40), (1007,10,41), (499,9,42), (500,9,43), (2038,11,44), (488,9,45), (1002,10,46), (8188,13,47), (242,8,48), (497,9,49), (4091,12,50), (1013,10,51), (2035,11,52), (4092,12,53), (238,8,54), (1015,10,55), (32766,15,56), (496,9,57), (2037,11,58), (32765,15,59), (8187,13,60), (16378,14,61), (65535,16,62), (241,8,63), (1008,10,64), (16380,14,65), (490,9,66), (1006,10,67), (16379,14,68), (4086,12,69), (4090,12,70), (32764,15,71), (2034,11,72), (4085,12,73), (65534,16,74), (1012,10,75), (2039,11,76), (32763,15,77), (4087,12,78), (4089,12,79), (32762,15,80)];
const BOOK4: &[(u32, u8, u16)] = &[(7,4,0), (22,5,1), (246,8,2), (24,5,3), (8,4,4), (239,8,5), (495,9,6), (243,8,7), (2040,11,8), (25,5,9), (23,5,10), (237,8,11), (21,5,12), (1,4,13), (226,8,14), (240,8,15), (112,7,16), (1008,10,17), (494,9,18), (241,8,19), (2042,11,20), (238,8,21), (228,8,22), (1010,10,23), (2038,11,24), (1007,10,25), (2045,11,26), (5,4,27), (20,5,28), (242,8,29), (9,4,30), (4,4,31), (229,8,32), (244,8,33), (232,8,34), (1012,10,35), (6,4,36), (2,4,37), (231,8,38), (3,4,39), (0,4,40), (107,7,41), (227,8,42), (105,7,43), (499,9,44), (235,8,45), (230,8,46), (1014,10,47), (110,7,48), (106,7,49), (500,9,50), (1004,10,51), (496,9,52), (1017,10,53), (245,8,54), (236,8,55), (2043,11,56), (234,8,57), (111,7,58), (1015,10,59), (2041,11,60), (1011,10,61), (4095,12,62), (233,8,63), (109,7,64), (1016,10,65), (108,7,66), (104,7,67), (501,9,68), (1006,10,69), (498,9,70), (2036,11,71), (2039,11,72), (1009,10,73), (4094,12,74), (1005,10,75), (497,9,76), (2037,11,77), (2046,11,78), (1013,10,79), (2044,11,80)];
const BOOK5: &[(u32, u8, u16)] = &[(8191,13,0), (4087,12,1), (2036,11,2), (2024,11,3), (1009,10,4), (2030,11,5), (2041,11,6), (4088,12,7), (8189,13,8), (4093,12,9), (2033,11,10), (1000,10,11), (488,9,12), (240,8,13), (492,9,14), (1006,10,15), (2034,11,16), (4090,12,17), (4084,12,18), (1007,10,19), (498,9,20), (232,8,21), (112,7,22), (236,8,23), (496,9,24), (1002,10,25), (2035,11,26), (2027,11,27), (491,9,28), (234,8,29), (26,5,30), (8,4,31), (25,5,32), (238,8,33), (495,9,34), (2029,11,35), (1008,10,36), (242,8,37), (115,7,38), (11,4,39), (0,1,40), (10,4,41), (113,7,42), (243,8,43), (2025,11,44), (2031,11,45), (494,9,46), (239,8,47), (24,5,48), (9,4,49), (27,5,50), (235,8,51), (489,9,52), (2028,11,53), (2038,11,54), (1003,10,55), (499,9,56), (237,8,57), (114,7,58), (233,8,59), (497,9,60), (1005,10,61), (2039,11,62), (4086,12,63), (2032,11,64), (1001,10,65), (493,9,66), (241,8,67), (490,9,68), (1004,10,69), (2040,11,70), (4089,12,71), (8188,13,72), (4092,12,73), (4085,12,74), (2026,11,75), (1011,10,76), (1010,10,77), (2037,11,78), (4091,12,79), (8190,13,80)];
const BOOK6: &[(u32, u8, u16)] = &[(2046,11,0), (1021,10,1), (497,9,2), (491,9,3), (500,9,4), (490,9,5), (496,9,6), (1020,10,7), (2045,11,8), (1014,10,9), (485,9,10), (234,8,11), (108,7,12), (113,7,13), (104,7,14), (240,8,15), (486,9,16), (1015,10,17), (499,9,18), (239,8,19), (50,6,20), (39,6,21), (40,6,22), (38,6,23), (49,6,24), (235,8,25), (503,9,26), (488,9,27), (111,7,28), (46,6,29), (8,4,30), (4,4,31), (6,4,32), (41,6,33), (107,7,34), (494,9,35), (495,9,36), (114,7,37), (45,6,38), (2,4,39), (0,4,40), (3,4,41), (47,6,42), (115,7,43), (506,9,44), (487,9,45), (110,7,46), (43,6,47), (7,4,48), (1,4,49), (5,4,50), (44,6,51), (109,7,52), (492,9,53), (505,9,54), (238,8,55), (48,6,56), (36,6,57), (42,6,58), (37,6,59), (51,6,60), (236,8,61), (498,9,62), (1016,10,63), (484,9,64), (237,8,65), (106,7,66), (112,7,67), (105,7,68), (116,7,69), (241,8,70), (1018,10,71), (2047,11,72), (1017,10,73), (502,9,74), (493,9,75), (504,9,76), (489,9,77), (501,9,78), (1019,10,79), (2044,11,80)];
const BOOK7: &[(u32, u8, u16)] = &[(0,1,0), (5,3,1), (55,6,2), (116,7,3), (242,8,4), (491,9,5), (1005,10,6), (2039,11,7), (4,3,8), (12,4,9), (53,6,10), (113,7,11), (236,8,12), (238,8,13), (494,9,14), (501,9,15), (54,6,16), (52,6,17), (114,7,18), (234,8,19), (241,8,20), (489,9,21), (499,9,22), (1013,10,23), (115,7,24), (112,7,25), (235,8,26), (240,8,27), (497,9,28), (496,9,29), (1004,10,30), (1018,10,31), (243,8,32), (237,8,33), (488,9,34), (495,9,35), (1007,10,36), (1009,10,37), (1017,10,38), (2043,11,39), (493,9,40), (239,8,41), (490,9,42), (498,9,43), (1011,10,44), (1016,10,45), (2041,11,46), (2044,11,47), (1006,10,48), (492,9,49), (500,9,50), (1012,10,51), (1015,10,52), (2040,11,53), (4093,12,54), (4094,12,55), (2038,11,56), (1008,10,57), (1010,10,58), (1014,10,59), (2042,11,60), (2045,11,61), (4092,12,62), (4095,12,63)];
const BOOK8: &[(u32, u8, u16)] = &[(14,5,0), (5,4,1), (16,5,2), (48,6,3), (111,7,4), (241,8,5), (506,9,6), (1022,10,7), (3,4,8), (0,3,9), (4,4,10), (18,5,11), (44,6,12), (106,7,13), (117,7,14), (248,8,15), (15,5,16), (2,4,17), (6,4,18), (20,5,19), (46,6,20), (105,7,21), (114,7,22), (245,8,23), (47,6,24), (17,5,25), (19,5,26), (42,6,27), (50,6,28), (108,7,29), (236,8,30), (250,8,31), (113,7,32), (43,6,33), (45,6,34), (49,6,35), (109,7,36), (112,7,37), (242,8,38), (505,9,39), (239,8,40), (104,7,41), (51,6,42), (107,7,43), (110,7,44), (238,8,45), (249,8,46), (1020,10,47), (504,9,48), (116,7,49), (115,7,50), (237,8,51), (240,8,52), (246,8,53), (502,9,54), (509,9,55), (1021,10,56), (243,8,57), (244,8,58), (247,8,59), (503,9,60), (507,9,61), (508,9,62), (1023,10,63)];
const BOOK9: &[(u32, u8, u16)] = &[(0,1,0), (5,3,1), (55,6,2), (231,8,3), (478,9,4), (974,10,5), (985,10,6), (1992,11,7), (1997,11,8), (4040,12,9), (4061,12,10), (8164,13,11), (8172,13,12), (4,3,13), (12,4,14), (53,6,15), (114,7,16), (234,8,17), (237,8,18), (482,9,19), (977,10,20), (979,10,21), (992,10,22), (2008,11,23), (4047,12,24), (4053,12,25), (54,6,26), (52,6,27), (113,7,28), (232,8,29), (236,8,30), (481,9,31), (975,10,32), (989,10,33), (987,10,34), (2000,11,35), (4039,12,36), (4052,12,37), (4068,12,38), (230,8,39), (112,7,40), (233,8,41), (477,9,42), (483,9,43), (978,10,44), (988,10,45), (1996,11,46), (1994,11,47), (2014,11,48), (4056,12,49), (4074,12,50), (8155,13,51), (479,9,52), (235,8,53), (476,9,54), (486,9,55), (981,10,56), (990,10,57), (1995,11,58), (2013,11,59), (2012,11,60), (4045,12,61), (4066,12,62), (4071,12,63), (8161,13,64), (976,10,65), (480,9,66), (484,9,67), (982,10,68), (1989,11,69), (2001,11,70), (2011,11,71), (4050,12,72), (2016,11,73), (4057,12,74), (4075,12,75), (8163,13,76), (8169,13,77), (1988,11,78), (485,9,79), (983,10,80), (1990,11,81), (1999,11,82), (2010,11,83), (4043,12,84), (4058,12,85), (4067,12,86), (4073,12,87), (8166,13,88), (8179,13,89), (8183,13,90), (2003,11,91), (984,10,92), (993,10,93), (2004,11,94), (2009,11,95), (4051,12,96), (4062,12,97), (8157,13,98), (8153,13,99), (8162,13,100), (8170,13,101), (8177,13,102), (8182,13,103), (2002,11,104), (980,10,105), (986,10,106), (1991,11,107), (2007,11,108), (2018,11,109), (4046,12,110), (4059,12,111), (8152,13,112), (8174,13,113), (16368,14,114), (8180,13,115), (16370,14,116), (2017,11,117), (991,10,118), (1993,11,119), (2006,11,120), (4042,12,121), (4048,12,122), (4069,12,123), (4070,12,124), (8171,13,125), (8175,13,126), (16371,14,127), (16372,14,128), (16373,14,129), (4064,12,130), (1998,11,131), (2005,11,132), (4038,12,133), (4049,12,134), (4065,12,135), (8160,13,136), (8168,13,137), (8176,13,138), (16369,14,139), (16376,14,140), (16374,14,141), (32764,15,142), (4072,12,143), (2015,11,144), (4041,12,145), (4055,12,146), (4060,12,147), (8156,13,148), (8159,13,149), (8173,13,150), (8181,13,151), (16377,14,152), (16379,14,153), (32765,15,154), (32766,15,155), (8167,13,156), (4044,12,157), (4054,12,158), (4063,12,159), (8158,13,160), (8154,13,161), (8165,13,162), (8178,13,163), (16378,14,164), (16375,14,165), (16380,14,166), (16381,14,167), (32767,15,168)];
const BOOK10: &[(u32, u8, u16)] = &[(34,6,0), (8,5,1), (29,6,2), (38,6,3), (95,7,4), (211,8,5), (463,9,6), (976,10,7), (983,10,8), (1005,10,9), (2032,11,10), (2038,11,11), (4093,12,12), (7,5,13), (0,4,14), (1,4,15), (9,5,16), (32,6,17), (84,7,18), (96,7,19), (213,8,20), (220,8,21), (468,9,22), (973,10,23), (990,10,24), (2023,11,25), (28,6,26), (2,4,27), (6,5,28), (12,5,29), (30,6,30), (40,6,31), (91,7,32), (205,8,33), (217,8,34), (462,9,35), (476,9,36), (985,10,37), (1009,10,38), (37,6,39), (11,5,40), (10,5,41), (13,5,42), (36,6,43), (87,7,44), (97,7,45), (204,8,46), (221,8,47), (460,9,48), (478,9,49), (979,10,50), (999,10,51), (93,7,52), (33,6,53), (31,6,54), (35,6,55), (39,6,56), (89,7,57), (100,7,58), (216,8,59), (223,8,60), (466,9,61), (482,9,62), (989,10,63), (1006,10,64), (209,8,65), (85,7,66), (41,6,67), (86,7,68), (88,7,69), (98,7,70), (206,8,71), (224,8,72), (226,8,73), (474,9,74), (980,10,75), (995,10,76), (2027,11,77), (457,9,78), (94,7,79), (90,7,80), (92,7,81), (99,7,82), (202,8,83), (218,8,84), (455,9,85), (458,9,86), (480,9,87), (987,10,88), (1000,10,89), (2028,11,90), (483,9,91), (210,8,92), (203,8,93), (208,8,94), (215,8,95), (219,8,96), (454,9,97), (469,9,98), (472,9,99), (970,10,100), (986,10,101), (2026,11,102), (2033,11,103), (481,9,104), (212,8,105), (207,8,106), (214,8,107), (222,8,108), (225,8,109), (464,9,110), (470,9,111), (977,10,112), (981,10,113), (1010,10,114), (2030,11,115), (2043,11,116), (1001,10,117), (461,9,118), (456,9,119), (459,9,120), (465,9,121), (471,9,122), (479,9,123), (975,10,124), (992,10,125), (1007,10,126), (2022,11,127), (2040,11,128), (4090,12,129), (1003,10,130), (477,9,131), (467,9,132), (473,9,133), (475,9,134), (978,10,135), (972,10,136), (988,10,137), (1002,10,138), (2029,11,139), (2035,11,140), (2041,11,141), (4089,12,142), (2034,11,143), (974,10,144), (484,9,145), (971,10,146), (984,10,147), (982,10,148), (994,10,149), (997,10,150), (2024,11,151), (2036,11,152), (2037,11,153), (2039,11,154), (4091,12,155), (2042,11,156), (1004,10,157), (991,10,158), (993,10,159), (996,10,160), (998,10,161), (1008,10,162), (2025,11,163), (2031,11,164), (4088,12,165), (4094,12,166), (4092,12,167), (4095,12,168)];
const BOOK11: &[(u32, u8, u16)] = &[(0,4,0), (6,5,1), (25,6,2), (61,7,3), (156,8,4), (198,8,5), (423,9,6), (912,10,7), (962,10,8), (991,10,9), (2022,11,10), (2035,11,11), (4091,12,12), (2028,11,13), (4090,12,14), (4094,12,15), (910,10,16), (5,5,17), (1,4,18), (8,5,19), (20,6,20), (55,7,21), (66,7,22), (146,8,23), (175,8,24), (401,9,25), (421,9,26), (437,9,27), (926,10,28), (960,10,29), (930,10,30), (973,10,31), (2006,11,32), (174,8,33), (23,6,34), (7,5,35), (9,5,36), (24,6,37), (57,7,38), (64,7,39), (142,8,40), (163,8,41), (184,8,42), (409,9,43), (428,9,44), (449,9,45), (945,10,46), (918,10,47), (958,10,48), (970,10,49), (157,8,50), (60,7,51), (21,6,52), (22,6,53), (26,6,54), (59,7,55), (68,7,56), (145,8,57), (165,8,58), (190,8,59), (406,9,60), (430,9,61), (441,9,62), (929,10,63), (913,10,64), (933,10,65), (981,10,66), (148,8,67), (154,8,68), (54,7,69), (56,7,70), (58,7,71), (65,7,72), (140,8,73), (155,8,74), (176,8,75), (195,8,76), (414,9,77), (427,9,78), (444,9,79), (927,10,80), (911,10,81), (937,10,82), (975,10,83), (147,8,84), (191,8,85), (62,7,86), (63,7,87), (67,7,88), (69,7,89), (158,8,90), (167,8,91), (185,8,92), (404,9,93), (418,9,94), (442,9,95), (451,9,96), (934,10,97), (935,10,98), (955,10,99), (980,10,100), (159,8,101), (416,9,102), (143,8,103), (141,8,104), (144,8,105), (152,8,106), (166,8,107), (182,8,108), (196,8,109), (415,9,110), (431,9,111), (447,9,112), (921,10,113), (959,10,114), (948,10,115), (969,10,116), (999,10,117), (168,8,118), (438,9,119), (171,8,120), (164,8,121), (170,8,122), (178,8,123), (194,8,124), (197,8,125), (408,9,126), (420,9,127), (440,9,128), (908,10,129), (932,10,130), (964,10,131), (966,10,132), (989,10,133), (1000,10,134), (173,8,135), (943,10,136), (402,9,137), (189,8,138), (188,8,139), (398,9,140), (407,9,141), (410,9,142), (419,9,143), (433,9,144), (909,10,145), (920,10,146), (951,10,147), (979,10,148), (977,10,149), (987,10,150), (2013,11,151), (180,8,152), (990,10,153), (425,9,154), (411,9,155), (412,9,156), (417,9,157), (426,9,158), (429,9,159), (435,9,160), (907,10,161), (946,10,162), (952,10,163), (974,10,164), (993,10,165), (992,10,166), (2002,11,167), (2021,11,168), (183,8,169), (2019,11,170), (443,9,171), (424,9,172), (422,9,173), (432,9,174), (434,9,175), (439,9,176), (923,10,177), (922,10,178), (954,10,179), (949,10,180), (982,10,181), (2007,11,182), (996,10,183), (2008,11,184), (2026,11,185), (186,8,186), (2024,11,187), (928,10,188), (445,9,189), (436,9,190), (906,10,191), (452,9,192), (914,10,193), (938,10,194), (944,10,195), (956,10,196), (983,10,197), (2004,11,198), (2012,11,199), (2011,11,200), (2005,11,201), (2032,11,202), (193,8,203), (2043,11,204), (968,10,205), (931,10,206), (917,10,207), (925,10,208), (940,10,209), (942,10,210), (965,10,211), (984,10,212), (994,10,213), (998,10,214), (2020,11,215), (2023,11,216), (2016,11,217), (2025,11,218), (2039,11,219), (400,9,220), (2034,11,221), (915,10,222), (446,9,223), (448,9,224), (916,10,225), (919,10,226), (941,10,227), (963,10,228), (961,10,229), (978,10,230), (2010,11,231), (2009,11,232), (2015,11,233), (2027,11,234), (2036,11,235), (2042,11,236), (405,9,237), (2040,11,238), (957,10,239), (924,10,240), (939,10,241), (936,10,242), (947,10,243), (953,10,244), (976,10,245), (995,10,246), (997,10,247), (2018,11,248), (2014,11,249), (2029,11,250), (2033,11,251), (2041,11,252), (2044,11,253), (403,9,254), (4093,12,255), (988,10,256), (950,10,257), (967,10,258), (972,10,259), (971,10,260), (985,10,261), (986,10,262), (2003,11,263), (2017,11,264), (2030,11,265), (2031,11,266), (2037,11,267), (2038,11,268), (4092,12,269), (4095,12,270), (413,9,271), (450,9,272), (181,8,273), (161,8,274), (150,8,275), (151,8,276), (149,8,277), (153,8,278), (160,8,279), (162,8,280), (172,8,281), (169,8,282), (177,8,283), (179,8,284), (187,8,285), (192,8,286), (399,9,287), (4,5,288)];
const BOOKSF: &[(u32, u8, u16)] = &[(262120,18,0), (262118,18,1), (262119,18,2), (262117,18,3), (524277,19,4), (524273,19,5), (524269,19,6), (524278,19,7), (524270,19,8), (524271,19,9), (524272,19,10), (524284,19,11), (524285,19,12), (524287,19,13), (524286,19,14), (524279,19,15), (524280,19,16), (524283,19,17), (524281,19,18), (262116,18,19), (524282,19,20), (262115,18,21), (131055,17,22), (131056,17,23), (65525,16,24), (131054,17,25), (65522,16,26), (65523,16,27), (65524,16,28), (65521,16,29), (32758,15,30), (32759,15,31), (16377,14,32), (16373,14,33), (16375,14,34), (16371,14,35), (16374,14,36), (16370,14,37), (8183,13,38), (8181,13,39), (4089,12,40), (4087,12,41), (4086,12,42), (2041,11,43), (4084,12,44), (2040,11,45), (1017,10,46), (1015,10,47), (1013,10,48), (504,9,49), (503,9,50), (250,8,51), (248,8,52), (246,8,53), (121,7,54), (58,6,55), (56,6,56), (26,5,57), (11,4,58), (4,3,59), (0,1,60), (10,4,61), (12,4,62), (27,5,63), (57,6,64), (59,6,65), (120,7,66), (122,7,67), (247,8,68), (249,8,69), (502,9,70), (505,9,71), (1012,10,72), (1014,10,73), (1016,10,74), (2037,11,75), (2036,11,76), (2038,11,77), (2039,11,78), (4085,12,79), (4088,12,80), (8180,13,81), (8182,13,82), (8184,13,83), (16376,14,84), (16372,14,85), (65520,16,86), (32756,15,87), (65526,16,88), (32757,15,89), (262114,18,90), (524249,19,91), (524250,19,92), (524251,19,93), (524252,19,94), (524253,19,95), (524254,19,96), (524248,19,97), (524242,19,98), (524243,19,99), (524244,19,100), (524245,19,101), (524246,19,102), (524274,19,103), (524255,19,104), (524263,19,105), (524264,19,106), (524265,19,107), (524266,19,108), (524267,19,109), (524262,19,110), (524256,19,111), (524257,19,112), (524258,19,113), (524259,19,114), (524260,19,115), (524261,19,116), (524247,19,117), (524268,19,118), (524276,19,119), (524275,19,120)];
const BOOKS: [&[(u32, u8, u16)]; 11] = [BOOK1, BOOK2, BOOK3, BOOK4, BOOK5, BOOK6, BOOK7, BOOK8, BOOK9, BOOK10, BOOK11];

struct Huff {
    table: HashMap<(u8, u32), u16>,
    max_bits: u8,
}

fn huff_table(book: &[(u32, u8, u16)]) -> Huff {
    let mut table = HashMap::with_capacity(book.len());
    let mut max_bits = 0u8;
    for (code, bits, index) in book {
        table.insert((*bits, *code), *index);
        max_bits = max_bits.max(*bits);
    }
    Huff { table, max_bits }
}

fn huff_books() -> &'static Vec<Huff> {
    static HUFF: OnceLock<Vec<Huff>> = OnceLock::new();
    HUFF.get_or_init(|| BOOKS.iter().map(|b| huff_table(b)).collect())
}

fn huff_sf() -> &'static Huff {
    static HUFF_SF: OnceLock<Huff> = OnceLock::new();
    HUFF_SF.get_or_init(|| huff_table(BOOKSF))
}

struct BitReader<'a> {
    data: &'a [u8],
    pos: usize,
    limit: usize,
}

impl<'a> BitReader<'a> {
    fn new(data: &'a [u8]) -> Self {
        BitReader {
            data,
            pos: 0,
            limit: data.len() * 8,
        }
    }
    fn get(&mut self, n: usize) -> Result<u32, String> {
        if n == 0 {
            return Ok(0);
        }
        if self.pos + n > self.limit {
            self.pos += n;
            return Err("AAC frame overruns its access unit".to_string());
        }
        let mut v = 0u32;
        for _ in 0..n {
            let bit = (self.data[self.pos >> 3] >> (7 - (self.pos & 7))) & 1;
            v = (v << 1) | bit as u32;
            self.pos += 1;
        }
        Ok(v)
    }
    fn align(&mut self) {
        self.pos = (self.pos + 7) & !7;
    }
}

fn decode_huff(br: &mut BitReader, huff: &Huff) -> Result<u16, String> {
    let mut code = 0u32;
    for bits in 1..=huff.max_bits {
        code = (code << 1) | br.get(1)?;
        if let Some(index) = huff.table.get(&(bits, code)) {
            return Ok(*index);
        }
    }
    Err("invalid AAC Huffman codeword".to_string())
}

// ---------------------------------------------------------------- windows

fn sine_window(n: usize) -> Vec<f64> {
    // AAC sine window over the full 2N frame: rises then falls.
    (0..n)
        .map(|i| (std::f64::consts::PI / n as f64 * (i as f64 + 0.5)).sin())
        .collect()
}

fn kbd_window(n: usize, alpha: f64) -> Vec<f64> {
    // Kaiser-Bessel derived window (AAC alpha 4 long, 6 short).
    fn i0(x: f64) -> f64 {
        // Bessel I0 series.
        let mut total = 1.0;
        let mut term = 1.0;
        let y = x * x / 4.0;
        for k in 1..40 {
            term *= y / (k * k) as f64;
            total += term;
            if term < 1e-16 * total {
                break;
            }
        }
        total
    }
    let half = n / 2;
    let denom = i0(std::f64::consts::PI * alpha);
    let mut coeffs = Vec::with_capacity(half);
    for i in 0..half {
        let x = 2.0 * i as f64 / half as f64 - 1.0;
        coeffs.push(
            i0(std::f64::consts::PI * alpha * (1.0 - x * x).max(0.0).sqrt())
                / denom,
        );
    }
    let total: f64 = coeffs.iter().sum();
    let mut window = Vec::with_capacity(n);
    let mut running = 0.0;
    for c in &coeffs {
        running += c;
        window.push((running / total).sqrt());
    }
    for i in 0..half {
        let v = window[half - 1 - i];
        window.push(v);
    }
    window
}

struct Windows {
    // [shape][n]: shape 0 sine, 1 KBD; n 2048 long, 256 short.
    long: [Vec<f64>; 2],
    short: [Vec<f64>; 2],
}

impl Windows {
    fn new() -> Self {
        Windows {
            long: [sine_window(2048), kbd_window(2048, 4.0)],
            short: [sine_window(256), kbd_window(256, 6.0)],
        }
    }
    fn get(&self, shape: u32, n: usize) -> &[f64] {
        if n == 2048 {
            &self.long[shape as usize]
        } else {
            &self.short[shape as usize]
        }
    }
}

/// Radix-2 FFT, same twiddle convention as Python `_fft`.
fn fft(a: &mut [(f64, f64)], invert: bool) {
    let n = a.len();
    let bits = (usize::BITS - n.leading_zeros() - 1) as usize;
    for i in 0..n {
        let mut r = 0usize;
        let mut v = i;
        for _ in 0..bits {
            r = (r << 1) | (v & 1);
            v >>= 1;
        }
        if r > i {
            a.swap(i, r);
        }
    }
    let sign = if invert { 1.0 } else { -1.0 };
    let mut length = 2usize;
    while length <= n {
        let half = length / 2;
        let twiddles: Vec<(f64, f64)> = (0..half)
            .map(|k| {
                let ang = sign * std::f64::consts::PI * k as f64 / half as f64;
                (ang.cos(), ang.sin())
            })
            .collect();
        for i in (0..n).step_by(length) {
            for k in 0..half {
                let u = a[i + k];
                let (wr, wi) = twiddles[k];
                let (xr, xi) = a[i + k + half];
                let v = (xr * wr - xi * wi, xr * wi + xi * wr);
                a[i + k] = (u.0 + v.0, u.1 + v.1);
                a[i + k + half] = (u.0 - v.0, u.1 - v.1);
            }
        }
        length *= 2;
    }
    if invert {
        let inv_n = 1.0 / n as f64;
        for v in a.iter_mut() {
            v.0 *= inv_n;
            v.1 *= inv_n;
        }
    }
}

/// IMDCT: N coeffs -> 2N samples, via one inverse FFT.
/// Same formula and 2^-16 AAC normalisation as Python.
fn imdct(coeffs: &[f64]) -> Vec<f64> {
    let n = coeffs.len();
    let mut a = vec![(0.0f64, 0.0f64); 2 * n];
    for (k, x) in coeffs.iter().enumerate() {
        if *x != 0.0 {
            let ang =
                std::f64::consts::PI * k as f64 * (0.5 + 1.0 / (2 * n) as f64);
            a[k] = (x * ang.cos(), x * ang.sin());
        }
    }
    fft(&mut a, true);
    let mut out = vec![0.0f64; 2 * n];
    let scale = (2.0 / n as f64) * 2.0f64.powi(-16);
    for i in 0..2 * n {
        let ang = std::f64::consts::PI
            * (i as f64 / (2 * n) as f64 + 0.25 + 1.0 / (4 * n) as f64);
        let v = (a[i].0 * (2 * n) as f64, a[i].1 * (2 * n) as f64);
        out[i] = (v.0 * ang.cos() - v.1 * ang.sin()) * scale;
    }
    out
}

#[derive(Default)]
struct AacStats {
    frames_decoded: u64,
    // Insertion-ordered, like the Python dict.
    window_sequences: Vec<(String, u64)>,
    ms_bands: u64,
    intensity_bands: u64,
    noise_bands: u64,
    pulse_frames: u64,
    tns_frames: u64,
    max_sfb_max: usize,
    bandwidth_hz_max: f64,
}

#[derive(Clone)]
struct Ics {
    window_sequence: u32,
    window_shape: u32,
    max_sfb: usize,
    num_windows: usize,
    num_groups: usize,
    group_len: Vec<usize>,
    swb: &'static [u16],
    num_swb: usize,
}

impl Ics {
    fn new(
        seq: u32,
        shape: u32,
        max_sfb: usize,
        grouping: u32,
        sampling_index: usize,
    ) -> Result<Ics, String> {
        let (num_windows, swb, group_len) = if seq == 2 {
            // EIGHT_SHORT
            let mut group_len = Vec::new();
            let mut length = 1usize;
            for i in 0..7 {
                if grouping & (1 << (6 - i)) != 0 {
                    length += 1;
                } else {
                    group_len.push(length);
                    length = 1;
                }
            }
            group_len.push(length);
            (8, SWB_SHORT[sampling_index], group_len)
        } else {
            (1, SWB_LONG[sampling_index], vec![1])
        };
        let num_groups = group_len.len();
        let num_swb = swb.len() - 1;
        if max_sfb > num_swb {
            return Err("max_sfb beyond scalefactor bands".to_string());
        }
        Ok(Ics {
            window_sequence: seq,
            window_shape: shape,
            max_sfb,
            num_windows,
            num_groups,
            group_len,
            swb,
            num_swb,
        })
    }
}

struct TnsFilter {
    length: usize,
    order: usize,
    direction: u32,
    coef_res: u32,
    coefs: Vec<i32>,
}

struct Channel {
    overlap: Vec<f64>,
    prev_shape: u32,
    spec: Vec<f64>,
    ics: Option<Ics>,
    sect_cb: Vec<Vec<u8>>,
    // Per group/band (kind, value): kind 0 none, 1 sf,
    // 13 noise, 14/15 intensity.
    scalefactors: Vec<Vec<(u8, i32)>>,
    tns: Option<Vec<Vec<TnsFilter>>>,
    pulse: Option<Vec<(usize, i32)>>,
}

impl Channel {
    fn new() -> Self {
        Channel {
            overlap: vec![0.0; 1024],
            prev_shape: 0,
            spec: vec![0.0; 1024],
            ics: None,
            sect_cb: Vec::new(),
            scalefactors: Vec::new(),
            tns: None,
            pulse: None,
        }
    }
}

fn read_ics(br: &mut BitReader, sampling_index: usize) -> Result<Ics, String> {
    br.get(1)?; // ics_reserved_bit
    let seq = br.get(2)?;
    let shape = br.get(1)?;
    let (max_sfb, grouping) = if seq == 2 {
        (br.get(4)? as usize, br.get(7)?)
    } else {
        let max_sfb = br.get(6)? as usize;
        if br.get(1)? != 0 {
            // predictor_data_present: Main/LTP only
            return Err(fallback_err(
                "AAC prediction/LTP data is not owned yet (AAC LC only)",
            ));
        }
        (max_sfb, 0)
    };
    Ics::new(seq, shape, max_sfb, grouping, sampling_index)
}

fn read_section_data(
    br: &mut BitReader,
    ics: &Ics,
) -> Result<Vec<Vec<u8>>, String> {
    let mut sect = Vec::new();
    for _g in 0..ics.num_groups {
        let mut row = Vec::new();
        let mut k = 0usize;
        while k < ics.max_sfb {
            let cb = br.get(4)? as u8;
            if cb == 12 {
                return Err("reserved AAC codebook 12".to_string());
            }
            let incr_bits = if ics.window_sequence == 2 { 3 } else { 5 };
            let mut length = 0usize;
            loop {
                let incr = br.get(incr_bits)? as usize;
                length += incr;
                if incr != (1usize << incr_bits) - 1 {
                    break;
                }
            }
            if k + length > ics.max_sfb {
                return Err("AAC section overruns max_sfb".to_string());
            }
            row.extend(std::iter::repeat_n(cb, length));
            k += length;
        }
        sect.push(row);
    }
    Ok(sect)
}

/// Per-group list of (kind, value): kind sf/noise/intensity.
fn read_scalefactors(
    br: &mut BitReader,
    ics: &Ics,
    sect: &[Vec<u8>],
    global_gain: i32,
    stats: &mut AacStats,
) -> Result<Vec<Vec<(u8, i32)>>, String> {
    let mut sf = global_gain;
    let mut noise_energy = global_gain - 90;
    let mut intensity_pos = 0i32;
    let mut first_noise = true;
    let mut out = Vec::new();
    for g in 0..ics.num_groups {
        let mut row = Vec::new();
        for sfb in 0..ics.max_sfb {
            let cb = sect[g][sfb];
            if cb == 0 {
                row.push((0, 0));
            } else if cb == 13 {
                if first_noise {
                    noise_energy += br.get(9)? as i32 - 256;
                    first_noise = false;
                } else {
                    noise_energy += decode_huff(br, huff_sf())? as i32 - 60;
                }
                row.push((13, noise_energy));
                stats.noise_bands += 1;
            } else if cb == 14 || cb == 15 {
                intensity_pos += decode_huff(br, huff_sf())? as i32 - 60;
                row.push((cb, intensity_pos));
                stats.intensity_bands += 1;
            } else {
                sf += decode_huff(br, huff_sf())? as i32 - 60;
                if !(0..=255).contains(&sf) {
                    return Err("AAC scalefactor out of range".to_string());
                }
                row.push((1, sf));
            }
        }
        out.push(row);
    }
    Ok(out)
}

fn read_pulse(
    br: &mut BitReader,
    ics: &Ics,
) -> Result<Vec<(usize, i32)>, String> {
    let number_pulse = br.get(2)? + 1;
    let pulse_start_sfb = br.get(6)? as usize;
    if pulse_start_sfb >= ics.num_swb {
        return Err("pulse_start_sfb out of range".to_string());
    }
    let mut offset = ics.swb[pulse_start_sfb] as usize;
    let mut pulses = Vec::new();
    for _ in 0..number_pulse {
        offset += br.get(5)? as usize;
        let amp = br.get(4)? as i32;
        if offset >= 1024 {
            return Err("pulse offset out of range".to_string());
        }
        pulses.push((offset, amp));
    }
    Ok(pulses)
}

fn read_tns(
    br: &mut BitReader,
    ics: &Ics,
) -> Result<Vec<Vec<TnsFilter>>, String> {
    let short = ics.window_sequence == 2;
    let mut windows = Vec::new();
    for _w in 0..ics.num_windows {
        let n_filt = br.get(if short { 1 } else { 2 })?;
        let mut filters = Vec::new();
        if n_filt != 0 {
            let coef_res = br.get(1)?;
            for _f in 0..n_filt {
                let length = br.get(if short { 4 } else { 6 })? as usize;
                let order = br.get(if short { 3 } else { 5 })? as usize;
                if order != 0 {
                    let direction = br.get(1)?;
                    let coef_compress = br.get(1)?;
                    let bits = (coef_res + 3 - coef_compress) as usize;
                    let mut coefs = Vec::new();
                    for _c in 0..order {
                        let mut v = br.get(bits)? as i32;
                        if v >= 1 << (bits - 1) {
                            v -= 1 << bits;
                        }
                        coefs.push(v);
                    }
                    filters.push(TnsFilter {
                        length,
                        order,
                        direction,
                        coef_res,
                        coefs,
                    });
                } else {
                    filters.push(TnsFilter {
                        length,
                        order: 0,
                        direction: 0,
                        coef_res,
                        coefs: Vec::new(),
                    });
                }
            }
        }
        windows.push(filters);
    }
    Ok(windows)
}

fn apply_tns(
    spec: &mut [f64],
    ics: &Ics,
    tns: Option<&Vec<Vec<TnsFilter>>>,
    sampling_index: usize,
) {
    let tns = match tns {
        Some(t) => t,
        None => return,
    };
    let short = ics.window_sequence == 2;
    let max_bands = if short {
        TNS_MAX_BANDS_SHORT[sampling_index]
    } else {
        TNS_MAX_BANDS_LONG[sampling_index]
    };
    let max_sfb = ics.max_sfb.min(max_bands);
    let win_len = if short { 128 } else { 1024 };
    for w in 0..ics.num_windows {
        let filters = &tns[w];
        if filters.is_empty() {
            continue;
        }
        let base = w * win_len;
        // Filter regions stack downwards from the top of the
        // scalefactor-band table (num_swb), then clip to
        // min(max_sfb, tns_max_bands).
        let mut bottom = ics.num_swb;
        for filter in filters {
            let top = bottom;
            bottom = top.saturating_sub(filter.length);
            if filter.order == 0 {
                continue;
            }
            let start = ics.swb[bottom.min(max_sfb)] as usize;
            let end = ics.swb[top.min(max_sfb)] as usize;
            // Reflection coefficients -> LPC coefficients.
            let r = filter.coef_res + 3; // 3 or 4 resolution bits base
            let refl: Vec<f64> = filter
                .coefs
                .iter()
                .map(|c| {
                    let f = if *c >= 0 {
                        ((1 << (r - 1)) as f64 - 0.5) / (std::f64::consts::PI / 2.0)
                    } else {
                        ((1 << (r - 1)) as f64 + 0.5) / (std::f64::consts::PI / 2.0)
                    };
                    (*c as f64 / f).sin()
                })
                .collect();
            // Levinson step-up, standard form:
            let order = filter.order;
            let mut a = vec![0.0f64; order];
            for i in 0..order {
                a[i] = refl[i];
                let prev: Vec<f64> = a[..i].to_vec();
                for j in 0..i {
                    a[j] = prev[j] + refl[i] * prev[i - 1 - j];
                }
            }
            let mut history = vec![0.0f64; order];
            let step = |spec: &mut [f64], idx: usize, history: &mut Vec<f64>| {
                let pos = base + idx;
                let mut acc = spec[pos];
                for j in 0..order {
                    acc -= a[j] * history[j];
                }
                spec[pos] = acc;
                history.rotate_right(1);
                history[0] = acc;
            };
            if filter.direction == 0 {
                // upward: low to high
                for idx in start..end {
                    step(spec, idx, &mut history);
                }
            } else {
                for idx in (start..end).rev() {
                    step(spec, idx, &mut history);
                }
            }
        }
    }
}

// PNS noise generator: ISO reference LCG (also FFmpeg's).
struct Noise {
    state: u32,
}

impl Noise {
    fn new() -> Self {
        Noise { state: 0x12345678 }
    }
    fn next(&mut self) -> f64 {
        self.state = self.state.wrapping_mul(69069).wrapping_add(1);
        ((self.state >> 16) & 0xFFFF) as f64 / 32768.0 - 1.0
    }
}

/// Dequantised spectrum in grouped layout (1024 coeffs).
fn read_spectral(
    br: &mut BitReader,
    ics: &Ics,
    sect: &[Vec<u8>],
    scalefactors: &[Vec<(u8, i32)>],
    noise: &mut Noise,
) -> Result<Vec<f64>, String> {
    let mut spec = vec![0.0f64; 1024];
    let short = ics.window_sequence == 2;
    let win_len = if short { 128 } else { 1024 };
    // Grouped layout: group g windows are contiguous blocks;
    // within group, band-major: for each band, each window's
    // coefficients. Spectral data order follows the same.
    let mut group_base = 0usize;
    for g in 0..ics.num_groups {
        let glen = ics.group_len[g];
        for sfb in 0..ics.max_sfb {
            let cb = sect[g][sfb];
            let (_kind, value) = scalefactors[g][sfb];
            let band_start = ics.swb[sfb] as usize;
            let band_end = ics.swb[sfb + 1] as usize;
            let band_width = band_end - band_start;
            if cb == 0 {
                continue;
            }
            if cb == 13 {
                let energy = 2.0f64.powf(value as f64 / 2.0);
                // Fill each window in group with scaled noise.
                for w in 0..glen {
                    let vals: Vec<f64> =
                        (0..band_width).map(|_| noise.next()).collect();
                    let norm = vals
                        .iter()
                        .map(|v| v * v)
                        .sum::<f64>()
                        .sqrt();
                    let norm = if norm == 0.0 { 1.0 } else { norm };
                    let scale = energy.sqrt() / norm;
                    let base = (group_base + w) * win_len + band_start;
                    for (i, v) in vals.iter().enumerate() {
                        spec[base + i] = v * scale;
                    }
                }
                continue;
            }
            if cb == 14 || cb == 15 {
                continue; // filled from other channel later
            }
            let gain = gain(value);
            let total = band_width * glen;
            // Huffman decode in grouped order, then scatter.
            let huff = &huff_books()[(cb - 1) as usize];
            let mut coeffs: Vec<i32> = Vec::with_capacity(total + 4);
            if cb <= 4 {
                while coeffs.len() < total {
                    let index = decode_huff(br, huff)? as i32;
                    if cb <= 2 {
                        coeffs.push(index / 27 - 1);
                        coeffs.push((index / 9) % 3 - 1);
                        coeffs.push((index / 3) % 3 - 1);
                        coeffs.push(index % 3 - 1);
                    } else {
                        for v in [
                            index / 27,
                            (index / 9) % 3,
                            (index / 3) % 3,
                            index % 3,
                        ] {
                            let mut v = v;
                            if v != 0 && br.get(1)? != 0 {
                                v = -v;
                            }
                            coeffs.push(v);
                        }
                    }
                }
            } else {
                while coeffs.len() < total {
                    let index = decode_huff(br, huff)? as i32;
                    if cb <= 6 {
                        coeffs.push(index / 9 - 4);
                        coeffs.push(index % 9 - 4);
                    } else if cb <= 8 {
                        for v in [index / 8, index % 8] {
                            let mut v = v;
                            if v != 0 && br.get(1)? != 0 {
                                v = -v;
                            }
                            coeffs.push(v);
                        }
                    } else if cb <= 10 {
                        for v in [index / 13, index % 13] {
                            let mut v = v;
                            if v != 0 && br.get(1)? != 0 {
                                v = -v;
                            }
                            coeffs.push(v);
                        }
                    } else {
                        // escape book 11
                        let pair = [index / 17, index % 17];
                        let mut signs = [0u32; 2];
                        for (i, v) in pair.iter().enumerate() {
                            signs[i] = if *v != 0 { br.get(1)? } else { 0 };
                        }
                        for (v, sign) in pair.iter().zip(signs.iter()) {
                            let mut v = *v;
                            if v == 16 {
                                let mut n = 0usize;
                                while br.get(1)? != 0 {
                                    n += 1;
                                    if n > 8 {
                                        return Err(
                                            "AAC escape too long".to_string()
                                        );
                                    }
                                }
                                v = (1 << (n + 4)) + br.get(n + 4)? as i32;
                            }
                            coeffs.push(if *sign != 0 { -v } else { v });
                        }
                    }
                }
            }
            coeffs.truncate(total);
            // Scatter grouped order into window layout.
            let mut pos = 0usize;
            for w in 0..glen {
                let base = (group_base + w) * win_len + band_start;
                for i in 0..band_width {
                    let q = coeffs[pos];
                    pos += 1;
                    if q != 0 {
                        spec[base + i] =
                            pow43(q).copysign(q as f64) * gain;
                    }
                }
            }
        }
        group_base += glen;
    }
    Ok(spec)
}

/// Windowed IMDCT + overlap-add -> 1024 samples.
fn filterbank(chan: &mut Channel, ics: &Ics, windows: &Windows) -> Vec<f64> {
    let seq = ics.window_sequence;
    let shape = ics.window_shape;
    let prev_shape = chan.prev_shape;
    let out;
    if seq == 2 {
        let win = windows.get(shape, 256);
        // positions: short windows start at 448 + 128*w in the
        // 2048 frame; output is first 1024 after overlap-add.
        let mut frame = vec![0.0f64; 2048];
        frame[..1024].copy_from_slice(&chan.overlap);
        for w in 0..8 {
            let samples = imdct(&chan.spec[w * 128..(w + 1) * 128]);
            let start = 448 + w * 128;
            for i in 0..256 {
                frame[start + i] += samples[i] * win[i];
            }
        }
        out = frame[..1024].to_vec();
        chan.overlap = frame[1024..].to_vec();
    } else {
        let samples = imdct(&chan.spec);
        let long_win = windows.get(shape, 2048);
        let prev_long = windows.get(prev_shape, 2048);
        let short_win = windows.get(shape, 256);
        let prev_short = windows.get(prev_shape, 256);
        let mut windowed = vec![0.0f64; 2048];
        if seq == 0 {
            // ONLY_LONG
            for i in 0..2048 {
                let w = if i < 1024 { prev_long[i] } else { long_win[i] };
                windowed[i] = samples[i] * w;
            }
        } else if seq == 1 {
            // LONG_START
            for i in 0..1024 {
                windowed[i] = samples[i] * prev_long[i];
            }
            for i in 1024..1472 {
                windowed[i] = samples[i]; // flat transition region
            }
            for i in 1472..1600 {
                windowed[i] = samples[i] * short_win[i - 1472 + 128];
            }
            // 1600..2048 zero
        } else if seq == 3 {
            // LONG_STOP
            // 0..448 zero
            for i in 448..576 {
                windowed[i] = samples[i] * prev_short[i - 448];
            }
            for i in 576..1024 {
                windowed[i] = samples[i]; // flat transition region
            }
            for i in 1024..2048 {
                windowed[i] = samples[i] * long_win[i];
            }
        }
        out = (0..1024).map(|i| chan.overlap[i] + windowed[i]).collect();
        chan.overlap = windowed[1024..].to_vec();
    }
    chan.prev_shape = shape;
    out
}

/// Stateful AAC-LC decoder for one stream (mono/stereo).
struct AacDecoder {
    n_channels: usize,
    sampling_index: usize,
    sample_rate: u32,
    channels: Vec<Channel>,
    noise: Noise,
    stats: AacStats,
    windows: Windows,
}

#[allow(clippy::too_many_arguments)]
fn read_ics_stream(
    br: &mut BitReader,
    chan: &mut Channel,
    common_ics: Option<&Ics>,
    sampling_index: usize,
    sample_rate: u32,
    noise: &mut Noise,
    stats: &mut AacStats,
) -> Result<Ics, String> {
    let global_gain = br.get(8)? as i32;
    let ics = match common_ics {
        Some(ics) => ics.clone(),
        None => read_ics(br, sampling_index)?,
    };
    chan.ics = Some(ics.clone());
    let sect = read_section_data(br, &ics)?;
    let scalefactors =
        read_scalefactors(br, &ics, &sect, global_gain, stats)?;
    chan.sect_cb = sect;
    chan.scalefactors = scalefactors;
    chan.pulse = None;
    if br.get(1)? != 0 {
        // pulse_data_present
        if ics.window_sequence == 2 {
            return Err("pulse data with short windows".to_string());
        }
        chan.pulse = Some(read_pulse(br, &ics)?);
        stats.pulse_frames += 1;
    }
    chan.tns = None;
    if br.get(1)? != 0 {
        // tns_data_present
        chan.tns = Some(read_tns(br, &ics)?);
        stats.tns_frames += 1;
    }
    if br.get(1)? != 0 {
        // gain_control_data_present (SSR)
        return Err(fallback_err(
            "AAC gain control (SSR) is not owned yet",
        ));
    }
    chan.spec = read_spectral(
        br,
        &ics,
        &chan.sect_cb,
        &chan.scalefactors,
        noise,
    )?;
    if let Some(pulses) = &chan.pulse {
        // Pulse adds to quantised magnitude; applied here on
        // dequantised values exactly as in Python (sign-aware
        // addition scaled by the band gain of that position).
        for (offset, amp) in pulses {
            let mut sfb = 0usize;
            while sfb + 1 < ics.swb.len()
                && ics.swb[sfb + 1] as usize <= *offset
            {
                sfb += 1;
            }
            if sfb < ics.max_sfb {
                let (kind, value) = chan.scalefactors[0][sfb];
                if kind == 1 {
                    let gain = gain(value);
                    let cur = chan.spec[*offset];
                    if cur == 0.0 {
                        chan.spec[*offset] = -pow43(*amp) * gain;
                    } else {
                        let q =
                            ((cur.abs() / gain).powf(0.75)).round_ties_even()
                                as i32;
                        chan.spec[*offset] =
                            pow43(q + amp).copysign(cur) * gain;
                    }
                }
            }
        }
    }
    stats.max_sfb_max = stats.max_sfb_max.max(ics.max_sfb);
    if ics.max_sfb != 0 {
        let bw = if ics.window_sequence != 2 {
            ics.swb[ics.max_sfb] as f64 / 1024.0 * sample_rate as f64 / 2.0
        } else {
            ics.swb[ics.max_sfb] as f64 / 128.0 * sample_rate as f64 / 2.0
        };
        stats.bandwidth_hz_max = stats.bandwidth_hz_max.max(bw);
    }
    Ok(ics)
}

fn apply_ms_intensity(
    left: &mut Channel,
    right: &mut Channel,
    ics: &Ics,
    ms_mask: u32,
    ms_used: &[Vec<u32>],
    stats: &mut AacStats,
) {
    let short = ics.window_sequence == 2;
    let win_len = if short { 128 } else { 1024 };
    let mut group_base = 0usize;
    for g in 0..ics.num_groups {
        let glen = ics.group_len[g];
        for sfb in 0..ics.max_sfb {
            let cb_r = right.sect_cb[g][sfb];
            let (_kind_r, value_r) = right.scalefactors[g][sfb];
            let ms = ms_mask == 2 || (ms_mask == 1 && ms_used[g][sfb] != 0);
            let band_start = ics.swb[sfb] as usize;
            let band_end = ics.swb[sfb + 1] as usize;
            if cb_r == 14 || cb_r == 15 {
                let mut scale = 0.5f64.powf(value_r as f64 / 4.0);
                if cb_r == 14 {
                    scale = -scale;
                }
                if ms {
                    scale = -scale;
                }
                for w in 0..glen {
                    let base = (group_base + w) * win_len;
                    for i in band_start..band_end {
                        right.spec[base + i] = left.spec[base + i] * scale;
                    }
                }
            } else if ms && cb_r != 13 && left.sect_cb[g][sfb] != 13 {
                stats.ms_bands += 1;
                for w in 0..glen {
                    let base = (group_base + w) * win_len;
                    for i in band_start..band_end {
                        let m = left.spec[base + i];
                        let s = right.spec[base + i];
                        left.spec[base + i] = m + s;
                        right.spec[base + i] = m - s;
                    }
                }
            }
        }
        group_base += glen;
    }
}

impl AacDecoder {
    fn new(info: &Mp4Info) -> Self {
        AacDecoder {
            n_channels: info.channels as usize,
            sampling_index: info.sampling_index as usize,
            sample_rate: info.sample_rate,
            channels: (0..info.channels).map(|_| Channel::new()).collect(),
            noise: Noise::new(),
            stats: AacStats::default(),
            windows: Windows::new(),
        }
    }

    /// One access unit -> per-channel 1024 samples.
    fn decode_frame(&mut self, data: &[u8]) -> Result<Vec<Vec<f64>>, String> {
        let mut br = BitReader::new(data);
        let n_channels = self.n_channels;
        let sampling_index = self.sampling_index;
        let sample_rate = self.sample_rate;
        let channels = &mut self.channels;
        let noise = &mut self.noise;
        let stats = &mut self.stats;
        let windows = &self.windows;
        let mut outputs: Vec<Option<Vec<f64>>> =
            (0..n_channels).map(|_| None).collect();
        let mut chan_index = 0usize;
        loop {
            if br.pos + 3 > br.limit {
                break;
            }
            let element = br.get(3)?;
            if element == 7 {
                // ID_END
                break;
            }
            if element == 0 || element == 3 {
                // SCE / LFE
                br.get(4)?;
                if chan_index >= n_channels {
                    return Err("more AAC channels than config".to_string());
                }
                let chan = &mut channels[chan_index];
                let ics = read_ics_stream(
                    &mut br,
                    chan,
                    None,
                    sampling_index,
                    sample_rate,
                    noise,
                    stats,
                )?;
                apply_tns(&mut chan.spec, &ics, chan.tns.as_ref(), sampling_index);
                outputs[chan_index] = Some(filterbank(chan, &ics, windows));
                chan_index += 1;
            } else if element == 1 {
                // CPE
                br.get(4)?;
                if chan_index + 1 >= n_channels + 1 {
                    return Err("CPE beyond channel config".to_string());
                }
                let common_window = br.get(1)?;
                let mut common_ics: Option<Ics> = None;
                let mut ms_mask = 0u32;
                let mut ms_used: Vec<Vec<u32>> = Vec::new();
                if common_window != 0 {
                    let ics = read_ics(&mut br, sampling_index)?;
                    ms_mask = br.get(2)?;
                    if ms_mask == 1 {
                        for _g in 0..ics.num_groups {
                            let mut row = Vec::new();
                            for _ in 0..ics.max_sfb {
                                row.push(br.get(1)?);
                            }
                            ms_used.push(row);
                        }
                    } else if ms_mask == 3 {
                        return Err("reserved ms_mask_present".to_string());
                    }
                    common_ics = Some(ics);
                }
                let (left_part, right_part) =
                    channels.split_at_mut(chan_index + 1);
                let left = &mut left_part[chan_index];
                let right = &mut right_part[0];
                let ics_l = read_ics_stream(
                    &mut br,
                    left,
                    common_ics.as_ref(),
                    sampling_index,
                    sample_rate,
                    noise,
                    stats,
                )?;
                let ics_r = read_ics_stream(
                    &mut br,
                    right,
                    common_ics.as_ref(),
                    sampling_index,
                    sample_rate,
                    noise,
                    stats,
                )?;
                // Intensity + M/S, per group/band, before TNS.
                if common_window != 0 {
                    if let Some(ics) = &common_ics {
                        apply_ms_intensity(
                            left, right, ics, ms_mask, &ms_used, stats,
                        );
                    }
                }
                apply_tns(&mut left.spec, &ics_l, left.tns.as_ref(), sampling_index);
                apply_tns(&mut right.spec, &ics_r, right.tns.as_ref(), sampling_index);
                outputs[chan_index] = Some(filterbank(left, &ics_l, windows));
                outputs[chan_index + 1] =
                    Some(filterbank(right, &ics_r, windows));
                chan_index += 2;
            } else if element == 2 {
                // CCE
                return Err(fallback_err(
                    "AAC coupling channel element is not owned yet",
                ));
            } else if element == 4 {
                // DSE
                br.get(4)?;
                let align = br.get(1)?;
                let mut count = br.get(8)?;
                if count == 255 {
                    count += br.get(8)?;
                }
                if align != 0 {
                    br.align();
                }
                for _ in 0..count {
                    br.get(8)?;
                }
            } else if element == 5 {
                // PCE
                return Err(fallback_err(
                    "AAC program config element is not owned yet",
                ));
            } else if element == 6 {
                // FIL
                let mut count = br.get(4)? as i32;
                if count == 15 {
                    count += br.get(8)? as i32 - 1;
                }
                if count > 0 {
                    let ext_type = br.get(4)?;
                    if ext_type == 13 || ext_type == 14 {
                        // SBR / SBR+CRC
                        return Err(fallback_err(
                            "HE-AAC SBR extension payload is not owned yet",
                        ));
                    }
                    // Skip remaining fill bits.
                    let mut remaining = count * 8 - 4;
                    while remaining > 0 {
                        let take = remaining.min(16) as usize;
                        br.get(take)?;
                        remaining -= take as i32;
                    }
                }
            } else {
                return Err(format!("unknown AAC element {element}"));
            }
        }
        if chan_index != n_channels {
            return Err(format!(
                "AAC frame carried {chan_index} channels, config says {n_channels}"
            ));
        }
        stats.frames_decoded += 1;
        let seq = channels[0]
            .ics
            .as_ref()
            .map(|ics| ics.window_sequence)
            .unwrap_or(0);
        let name = ["only_long", "long_start", "eight_short", "long_stop"]
            [seq as usize];
        match stats
            .window_sequences
            .iter_mut()
            .find(|(k, _)| k == name)
        {
            Some(entry) => entry.1 += 1,
            None => stats.window_sequences.push((name.to_string(), 1)),
        }
        Ok(outputs
            .into_iter()
            .map(|o| o.unwrap_or_else(|| vec![0.0; 1024]))
            .collect())
    }
}

// ------------------------------------------------- decode + REPORT (JSON)

/// Decode MP4/AAC-LC at native rate/channels, per channel.
/// Edit-list offset trimmed at start (gapless priming), as
/// in Python `iter_aac_native`. Honest-fallback variants
/// return an error starting with `FALLBACK:`; corrupt or
/// non-MP4 input returns the plain Python error message.
pub fn decode_mp4_aac(bytes: &[u8]) -> Result<AacDecoded, String> {
    let info = match scan_mp4(bytes) {
        Some(info) => info,
        None => return Err("not an MP4/AAC file".to_string()),
    };
    if let Some(reason) = &info.fallback_reason {
        return Err(fallback_err(reason));
    }
    let mut decoder = AacDecoder::new(&info);
    let n_channels = info.channels as usize;
    let mut channels: Vec<Vec<f64>> = vec![Vec::new(); n_channels];
    let mut skip = info.edit_offset_samples.max(0) as usize;
    for (off, size) in info.sample_offsets.iter().zip(info.sample_sizes.iter()) {
        let (off, size) = (*off as usize, *size as usize);
        if off.checked_add(size).map_or(true, |end| end > bytes.len()) {
            return Err("truncated AAC sample in MP4".to_string());
        }
        let frame = decoder.decode_frame(&bytes[off..off + size])?;
        let mut start = 0usize;
        if skip != 0 {
            let take = skip.min(frame[0].len());
            start = take;
            skip -= take;
            if frame[0].len() - take == 0 {
                continue;
            }
        }
        for c in 0..n_channels {
            channels[c].extend_from_slice(&frame[c][start..]);
        }
    }
    let discards_json = discards_json(&info, &decoder.stats);
    let report_json = report_json(&info, &decoder.stats, &discards_json);
    Ok(AacDecoded {
        channels,
        sample_rate: info.sample_rate,
        discards_json,
        report_json,
    })
}

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32))
            }
            c => out.push(c),
        }
    }
    out
}

fn json_str(s: &str) -> String {
    format!("\"{}\"", json_escape(s))
}

/// Python `round(x, 1)` rendered as `json.dumps`/`str` do:
/// one decimal digit, ties to even (Rust float formatting
/// matches Python here).
fn fmt_round1(x: f64) -> String {
    format!("{x:.1}")
}

/// Python `round(x, 6)` rendered as `json.dumps` does for
/// ordinary durations: trailing zeros trimmed, `.0` kept.
fn fmt_round6(x: f64) -> String {
    let s = format!("{x:.6}");
    let s = s.trim_end_matches('0');
    if s.ends_with('.') {
        format!("{s}0")
    } else {
        s.to_string()
    }
}

/// `AacStats.report(info)` as a JSON object string.
fn stats_json(stats: &AacStats) -> String {
    let window_sequences = stats
        .window_sequences
        .iter()
        .map(|(k, v)| format!("{}:{}", json_str(k), v))
        .collect::<Vec<_>>()
        .join(",");
    format!(
        "{{\"frames_decoded\":{},\"window_sequences\":{{{}}},\"ms_bands\":{},\
         \"intensity_bands\":{},\"noise_bands_pns\":{},\"pulse_frames\":{},\
         \"tns_frames\":{},\"max_sfb_max\":{},\"bandwidth_hz_max\":{}}}",
        stats.frames_decoded,
        window_sequences,
        stats.ms_bands,
        stats.intensity_bands,
        stats.noise_bands,
        stats.pulse_frames,
        stats.tns_frames,
        stats.max_sfb_max,
        fmt_round1(stats.bandwidth_hz_max),
    )
}

/// `decoder.aac_discards(info, stats)` as a JSON array string.
fn discards_json(info: &Mp4Info, stats: &AacStats) -> String {
    let mut discards: Vec<String> = Vec::new();
    if let Some(bitrate) = info.bitrate_bps {
        if bitrate != 0 {
            let detail = format!(
                "AAC-LC {:.0} kbps {}ch {} Hz in MP4 container (owned demux)",
                bitrate as f64 / 1000.0,
                info.channels,
                info.sample_rate
            );
            let max_bitrate = match info.max_bitrate_bps {
                Some(v) => v.to_string(),
                None => "null".to_string(),
            };
            discards.push(format!(
                "{{\"kind\":\"bitrate\",\"detail\":{},\"bitrate_bps\":{},\
                 \"max_bitrate_bps\":{}}}",
                json_str(&detail),
                bitrate,
                max_bitrate
            ));
        }
    }
    let bandwidth = fmt_round1(stats.bandwidth_hz_max);
    let detail = format!(
        "highest scalefactor band used reaches {} Hz of {} Hz Nyquist; \
         content above the encoder lowpass was discarded",
        bandwidth,
        info.sample_rate / 2
    );
    discards.push(format!(
        "{{\"kind\":\"encoder-bandwidth\",\"detail\":{},\
         \"bandwidth_hz_max\":{},\"nyquist_hz\":{}}}",
        json_str(&detail),
        bandwidth,
        info.sample_rate / 2
    ));
    let sequences = stats
        .window_sequences
        .iter()
        .map(|(k, v)| format!("{k} {v}"))
        .collect::<Vec<_>>()
        .join(", ");
    let detail = format!(
        "window sequences {}; M/S bands {}, intensity bands {}, \
         PNS noise bands {}, TNS frames {}, pulse frames {}",
        sequences,
        stats.ms_bands,
        stats.intensity_bands,
        stats.noise_bands,
        stats.tns_frames,
        stats.pulse_frames
    );
    // aac-tools entry: kind/detail plus the stats report fields.
    let rep = stats_json(stats);
    discards.push(format!(
        "{{\"kind\":\"aac-tools\",\"detail\":{},{}",
        json_str(&detail),
        &rep[1..]
    ));
    if info.edit_offset_samples != 0 {
        let detail = format!(
            "MP4 edit list priming offset {} samples/channel trimmed at start",
            info.edit_offset_samples
        );
        discards.push(format!(
            "{{\"kind\":\"encoder-delay\",\"detail\":{},\
             \"trimmed_start_samples\":{}}}",
            json_str(&detail),
            info.edit_offset_samples
        ));
    }
    format!("[{}]", discards.join(","))
}

/// `decoder.aac_probe_report(info, stats)` as a JSON object.
fn report_json(info: &Mp4Info, stats: &AacStats, discards: &str) -> String {
    format!(
        "{{\"decoder\":\"tinytunes-aac\",\"format\":{},\"sample_rate_hz\":{},\
         \"channels\":{},\"bits_per_sample\":null,\"duration_sec\":{},\
         \"frames\":{},\"discards\":{},\"exactness\":{},\"aac\":{}}}",
        json_str(&info.format_name()),
        info.sample_rate,
        info.channels,
        fmt_round6(info.duration_sec),
        info.frames,
        discards,
        json_str(
            "lossy: samples reconstructed from AAC-LC frames in an owned \
             MP4 demux, not the stored original"
        ),
        stats_json(stats),
    )
}
