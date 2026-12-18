//! Step 5 piece: owned WAV + FLAC decode, resample, discards.
//! Port of ministries/decoder.py (WAV / RESAMPLE / REPORT parts),
//! ministries/flac.py, ministries/discards.py. Std only, no crates.
//! Python remains reference oracle.
//!
//! Honest bounds preserved exactly as Python:
//! - WAV owned: PCM 8/16/24/32-bit, float32/64 (incl. RF64/ds64 and
//!   WAVE_FORMAT_EXTENSIBLE subformat). Any other WAV codec/bits, or
//!   missing fmt/data, is NOT owned -> Ok(None), the caller falls
//!   back (FFmpeg) and names it; never guessed.
//! - FLAC owned: native FLAC only (no Ogg-FLAC), STREAMINFO +
//!   metadata skipping, constant/verbatim/fixed/LPC subframes, Rice
//!   residual incl. escape partitions, left/side, right/side,
//!   mid/side decorrelation, wasted bits, 4-32 bps, 1-8 channels.
//!   CRC-8 (frame header) and CRC-16 (whole frame) verified;
//!   corruption is Err, never silently wrong samples and never a
//!   silent fallback: a file with fLaC magic but a broken stream
//!   raises, exactly as flac.py is_owned_flac does.
//! - WAV/FLAC format discards are honestly empty ([]): lossless,
//!   nothing discarded by the format. Two measured bounds are
//!   still named in discards when they fire (B2/B8/G8 parity):
//!   sample-sanitisation (float NaN/Inf/extreme) and
//!   stereo-cancellation (antiphase channels). Fallback
//!   discards are unknown (null) or carry the named
//!   owned-decoder-fallback reason.
//! - Resample: Blackman windowed-sinc, cutoff 0.92*min(in,out)/2,
//!   kernel half-width 32 zero crossings, 1024 phase-quantised
//!   coefficient table, per-phase normalisation (decoder.py).
//! - Channels are returned native (deinterleaved, unconverted) at
//!   native rate; channel conversion / resampling to a target is
//!   the caller's step, as in decoder.py decode_audio.

pub const DECODER_WAV: &str = "tinytunes-wav";
pub const DECODER_FLAC: &str = "tinytunes-flac";
pub const DECODER_FFMPEG: &str = "ffmpeg";

/// Native-rate, native-channel decoded audio plus REPORT records.
/// `discards_json` is a JSON array (owned/lossless: "[]"), or
/// "null" when discards are unknown (FFmpeg fallback, unreported).
/// `report_json` is the decoder REPORT object as JSON text.
#[derive(Debug, Clone)]
pub struct Decoded {
    pub channels: Vec<Vec<f64>>,
    pub sample_rate: u32,
    pub decoder: &'static str,
    pub discards_json: String,
    pub report_json: String,
}

// ------------------------------------------------------------ JSON utils

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{08}' => out.push_str("\\b"),
            '\u{0c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out
}

fn json_str(s: &str) -> String {
    format!("\"{}\"", json_escape(s))
}

/// Python round(x, dp): half-to-even (mirrors lib.rs round_dp).
fn round_dp(v: f64, dp: i32) -> f64 {
    let m = 10f64.powi(dp);
    (v * m).round_ties_even() / m
}

/// Python json.dumps of a float already rounded to 6 dp
/// (duration_sec): integral values keep ".0"; tiny non-zero
/// values use exponent form like Python repr (5e-05).
fn py_json_float6(v: f64) -> String {
    let v = round_dp(v, 6);
    if v == 0.0 {
        return "0.0".to_string();
    }
    if v.abs() < 0.0001 {
        // Python: repr(5e-05) == '5e-05', repr(1.5e-05) == '1.5e-05'.
        let s = format!("{:e}", v); // Rust: 5e-5
        if let Some((mant, exp)) = s.split_once('e') {
            let exp: i32 = exp.parse().unwrap_or(0);
            return format!("{}e{}{:02}", mant, if exp < 0 { "-" } else { "+" }, exp.abs());
        }
        return s;
    }
    let s = format!("{:.6}", v);
    let s = s.trim_end_matches('0');
    if s.ends_with('.') {
        format!("{}0", s)
    } else {
        s.to_string()
    }
}

/// Python str() of a JSON number parsed as f64: ints stay ints.
fn py_num(v: f64) -> String {
    if v == v.trunc() && v.abs() < 1e16 {
        format!("{}", v as i64)
    } else {
        format!("{}", v)
    }
}

// ------------------------------------------------------------ WAV

struct WavInfo {
    format_tag: u16, // 1 = PCM integer, 3 = IEEE float
    channels: u16,
    sample_rate: u32,
    bits_per_sample: u16,
    data_offset: usize,
    frames: usize,
}

impl WavInfo {
    fn format_name(&self) -> String {
        let kind = if self.format_tag == 3 { "float" } else { "pcm" };
        format!("wav-{}{}", kind, self.bits_per_sample)
    }
    fn duration_sec(&self) -> f64 {
        if self.sample_rate > 0 {
            self.frames as f64 / self.sample_rate as f64
        } else {
            0.0
        }
    }
}

fn le_u16(b: &[u8], at: usize) -> u16 {
    u16::from_le_bytes([b[at], b[at + 1]])
}
fn le_u32(b: &[u8], at: usize) -> u32 {
    u32::from_le_bytes([b[at], b[at + 1], b[at + 2], b[at + 3]])
}
fn le_u64(b: &[u8], at: usize) -> u64 {
    let mut a = [0u8; 8];
    a.copy_from_slice(&b[at..at + 8]);
    u64::from_le_bytes(a)
}

/// decoder.py _parse_wav_header + is_owned_wav: UnsupportedWavError
/// (not WAV / missing fmt-data / unowned codec or bits / no
/// channels-rate) maps to None = not owned, caller falls back.
fn parse_wav_header(bytes: &[u8]) -> Option<WavInfo> {
    if bytes.len() < 12
        || !(&bytes[0..4] == b"RIFF" || &bytes[0..4] == b"RF64")
        || &bytes[8..12] != b"WAVE"
    {
        return None;
    }
    let mut fmt: Option<(u16, u16, u32, u16)> = None;
    let mut data: Option<(usize, u64)> = None;
    let mut ds64_data_bytes: Option<u64> = None;
    let mut pos = 12usize;
    while pos + 8 <= bytes.len() {
        let chunk_id = &bytes[pos..pos + 4];
        let chunk_size = le_u32(bytes, pos + 4) as u64;
        let body_start = pos + 8;
        let avail = bytes.len().saturating_sub(body_start) as u64;
        if chunk_id == b"ds64" && chunk_size >= 28 {
            // Python reads min(chunk_size, 28); data size at body[8:16].
            if avail >= 16 {
                ds64_data_bytes = Some(le_u64(bytes, body_start + 8));
            }
        } else if chunk_id == b"fmt " && chunk_size >= 16 {
            let take = chunk_size.min(40).min(avail) as usize;
            if take < 16 {
                return None; // truncated fmt: not owned, never guessed
            }
            let body = &bytes[body_start..body_start + take];
            let mut tag = le_u16(body, 0);
            let channels = le_u16(body, 2);
            let rate = le_u32(body, 4);
            let bits = le_u16(body, 14);
            if tag == 0xFFFE && take >= 40 {
                // WAVE_FORMAT_EXTENSIBLE: subformat GUID first word.
                tag = le_u16(body, 24);
            }
            fmt = Some((tag, channels, rate, bits));
        } else if chunk_id == b"data" {
            let mut data_bytes = chunk_size;
            if data_bytes == 0xFFFF_FFFF {
                if let Some(ds64) = ds64_data_bytes {
                    data_bytes = ds64;
                }
            }
            data = Some((body_start, data_bytes));
            break;
        }
        // seek body_start + chunk_size + (chunk_size & 1)
        let next = body_start as u64 + chunk_size + (chunk_size & 1);
        if next > bytes.len() as u64 {
            break;
        }
        pos = next as usize;
    }
    let (tag, channels, rate, bits) = fmt?;
    let (data_offset, mut data_bytes) = data?;
    if tag != 1 && tag != 3 {
        return None; // WAV codec tag not owned yet (PCM/float only)
    }
    if tag == 1 && !matches!(bits, 8 | 16 | 24 | 32) {
        return None;
    }
    if tag == 3 && !matches!(bits, 32 | 64) {
        return None;
    }
    if channels < 1 || rate < 1 {
        return None;
    }
    let frame_bytes = channels as u64 * (bits as u64 / 8);
    // Clamp to what the file actually holds (truncated data chunk).
    let available = bytes.len().saturating_sub(data_offset) as u64;
    data_bytes = data_bytes.min(available);
    let frames = (data_bytes / frame_bytes) as usize;
    Some(WavInfo {
        format_tag: tag,
        channels,
        sample_rate: rate,
        bits_per_sample: bits,
        data_offset,
        frames,
    })
}

/// decoder.py _decode_block scaling, deinterleaved per channel.
/// Scaled exactly as FFmpeg scales integer PCM to float.
fn decode_wav_channels(bytes: &[u8], info: &WavInfo) -> Vec<Vec<f64>> {
    let nch = info.channels as usize;
    let bytes_per = (info.bits_per_sample / 8) as usize;
    let mut chan: Vec<Vec<f64>> = (0..nch).map(|_| Vec::with_capacity(info.frames)).collect();
    for f in 0..info.frames {
        for (c, out) in chan.iter_mut().enumerate() {
            let at = info.data_offset + (f * nch + c) * bytes_per;
            let v = match (info.format_tag, info.bits_per_sample) {
                (3, 32) => f32::from_le_bytes([
                    bytes[at],
                    bytes[at + 1],
                    bytes[at + 2],
                    bytes[at + 3],
                ]) as f64,
                (3, _) => f64::from_le_bytes([
                    bytes[at],
                    bytes[at + 1],
                    bytes[at + 2],
                    bytes[at + 3],
                    bytes[at + 4],
                    bytes[at + 5],
                    bytes[at + 6],
                    bytes[at + 7],
                ]),
                (1, 8) => (bytes[at] as f64 - 128.0) / 128.0, // unsigned
                (1, 16) => le_u16(bytes, at) as i16 as f64 / 32768.0,
                (1, 32) => le_u32(bytes, at) as i32 as f64 / 2147483648.0,
                _ => {
                    // 24-bit signed little-endian
                    let mut v = bytes[at] as i32
                        | (bytes[at + 1] as i32) << 8
                        | (bytes[at + 2] as i32) << 16;
                    if v & 0x800000 != 0 {
                        v -= 0x1000000;
                    }
                    v as f64 / 8388608.0
                }
            };
            out.push(v);
        }
    }
    chan
}

fn decode_wav(bytes: &[u8]) -> Option<Decoded> {
    let info = parse_wav_header(bytes)?;
    let channels = decode_wav_channels(bytes, &info);
    // decoder.py probe_report (WAV): discards honestly empty.
    let report_json = format!(
        "{{\"decoder\":{},\"format\":{},\"sample_rate_hz\":{},\"channels\":{},\
         \"bits_per_sample\":{},\"duration_sec\":{},\"discards\":[],\
         \"exactness\":{}}}",
        json_str(DECODER_WAV),
        json_str(&info.format_name()),
        info.sample_rate,
        info.channels,
        info.bits_per_sample,
        py_json_float6(info.duration_sec()),
        json_str(
            "exact: WAV stores the samples themselves; \
             nothing was discarded by the format"
        ),
    );
    Some(Decoded {
        channels,
        sample_rate: info.sample_rate,
        decoder: DECODER_WAV,
        discards_json: "[]".to_string(),
        report_json,
    })
}

// ------------------------------------------------------------ FLAC

struct FlacInfo {
    sample_rate: u32,
    channels: usize,
    bits_per_sample: u32,
    total_samples: u64, // 0 = unknown in STREAMINFO
    #[allow(dead_code)]
    min_blocksize: u16,
    #[allow(dead_code)]
    max_blocksize: u16,
    frames_offset: usize,
}

impl FlacInfo {
    fn format_name(&self) -> String {
        format!("flac-{}bit", self.bits_per_sample)
    }
    fn duration_sec(&self) -> f64 {
        if self.sample_rate > 0 && self.total_samples > 0 {
            self.total_samples as f64 / self.sample_rate as f64
        } else {
            0.0
        }
    }
}

#[derive(Default)]
struct FlacStats {
    frames: u64,
    max_lpc_order: u32,
    decorrelation_modes: Vec<&'static str>,
    subframe_kinds: Vec<String>,
    escape_partitions: u64,
}

impl FlacStats {
    fn note_mode(&mut self, mode: &'static str) {
        if !self.decorrelation_modes.contains(&mode) {
            self.decorrelation_modes.push(mode);
        }
    }
    fn note_kind(&mut self, kind: String) {
        if !self.subframe_kinds.contains(&kind) {
            self.subframe_kinds.push(kind);
        }
    }
    /// flac.py FlacStats.report (sorted sets).
    fn report_json(&self) -> String {
        let mut modes = self.decorrelation_modes.clone();
        modes.sort();
        let mut kinds = self.subframe_kinds.clone();
        kinds.sort();
        let join = |items: &[String]| {
            items.iter().map(|s| json_str(s)).collect::<Vec<_>>().join(",")
        };
        format!(
            "{{\"frames_decoded\":{},\"max_lpc_order\":{},\
             \"decorrelation_modes\":[{}],\"subframe_kinds\":[{}],\
             \"escape_partitions\":{}}}",
            self.frames,
            self.max_lpc_order,
            join(&modes.iter().map(|s| s.to_string()).collect::<Vec<_>>()),
            join(&kinds),
            self.escape_partitions,
        )
    }
}

const fn crc_table(poly: u32, width: u32) -> [u32; 256] {
    let mut table = [0u32; 256];
    let top = 1u32 << (width - 1);
    let mask = (1u32 << width) - 1;
    let mut byte = 0usize;
    while byte < 256 {
        let mut crc = (byte as u32) << (width - 8);
        let mut i = 0;
        while i < 8 {
            crc = if crc & top != 0 {
                ((crc << 1) ^ poly) & mask
            } else {
                (crc << 1) & mask
            };
            i += 1;
        }
        table[byte] = crc;
        byte += 1;
    }
    table
}

static CRC8: [u32; 256] = crc_table(0x07, 8); // x^8+x^2+x+1
static CRC16: [u32; 256] = crc_table(0x8005, 16); // x^16+x^15+x^2+1

fn crc8(data: &[u8]) -> u32 {
    let mut crc = 0u32;
    for &b in data {
        crc = CRC8[(crc ^ b as u32) as usize];
    }
    crc
}

fn crc16(data: &[u8]) -> u32 {
    let mut crc = 0u32;
    for &b in data {
        crc = ((crc << 8) & 0xFFFF) ^ CRC16[(((crc >> 8) ^ b as u32) & 0xFF) as usize];
    }
    crc
}

/// MSB-first bit reader with exact byte-position tracking for CRC.
struct BitReader<'a> {
    data: &'a [u8],
    pos: usize, // next byte to load
    acc: u64,
    acc_bits: u32,
}

impl<'a> BitReader<'a> {
    fn new(data: &'a [u8], pos: usize) -> Self {
        BitReader { data, pos, acc: 0, acc_bits: 0 }
    }

    fn read(&mut self, bits: u32) -> Result<u64, String> {
        while self.acc_bits < bits {
            if self.pos >= self.data.len() {
                return Err("unexpected end of FLAC stream".to_string());
            }
            self.acc = (self.acc << 8) | self.data[self.pos] as u64;
            self.pos += 1;
            self.acc_bits += 8;
        }
        self.acc_bits -= bits;
        let value = if bits == 0 { 0 } else { self.acc >> self.acc_bits };
        self.acc = if self.acc_bits > 0 {
            self.acc & ((1u64 << self.acc_bits) - 1)
        } else {
            0
        };
        Ok(value)
    }

    fn read_signed(&mut self, bits: u32) -> Result<i64, String> {
        let value = self.read(bits)? as i64;
        if value >= (1i64 << (bits - 1)) {
            Ok(value - (1i64 << bits))
        } else {
            Ok(value)
        }
    }

    /// Count zero bits before a one bit (Rice quotient / wasted bits).
    fn read_unary(&mut self) -> Result<u64, String> {
        let mut count: u64 = 0;
        loop {
            if self.acc_bits == 0 {
                if self.pos >= self.data.len() {
                    return Err("unexpected end of FLAC stream".to_string());
                }
                self.acc = self.data[self.pos] as u64;
                self.pos += 1;
                self.acc_bits = 8;
            }
            if self.acc != 0 {
                let zeros = self.acc_bits - (64 - self.acc.leading_zeros());
                count += zeros as u64;
                let used = zeros + 1;
                self.acc_bits -= used;
                self.acc = if self.acc_bits > 0 {
                    self.acc & ((1u64 << self.acc_bits) - 1)
                } else {
                    0
                };
                return Ok(count);
            }
            count += self.acc_bits as u64;
            self.acc_bits = 0;
            if count > 1_000_000 {
                return Err("unary code unreasonably long (corrupt?)".to_string());
            }
        }
    }

    fn align_byte(&mut self) -> Result<(), String> {
        let drop = self.acc_bits % 8;
        if drop > 0 {
            self.read(drop)?;
        }
        Ok(())
    }

    /// Absolute position; requires byte alignment.
    fn byte_pos(&self) -> usize {
        self.pos - (self.acc_bits / 8) as usize
    }
}

fn parse_flac_header(data: &[u8]) -> Result<FlacInfo, String> {
    if data.len() < 8 || &data[0..4] != b"fLaC" {
        return Err("not a native FLAC stream".to_string());
    }
    let mut pos = 4usize;
    let mut info: Option<FlacInfo> = None;
    loop {
        if pos + 4 > data.len() {
            return Err("truncated FLAC metadata".to_string());
        }
        let last = data[pos] & 0x80 != 0;
        let block_type = data[pos] & 0x7F;
        let length =
            ((data[pos + 1] as usize) << 16) | ((data[pos + 2] as usize) << 8) | data[pos + 3] as usize;
        if pos + 4 + length > data.len() {
            return Err("truncated FLAC metadata block".to_string());
        }
        let body = &data[pos + 4..pos + 4 + length];
        if block_type == 0 {
            // STREAMINFO, must be first, 34 bytes
            if length != 34 {
                return Err("STREAMINFO block is not 34 bytes".to_string());
            }
            let min_bs = u16::from_be_bytes([body[0], body[1]]);
            let max_bs = u16::from_be_bytes([body[2], body[3]]);
            let mut packed_bytes = [0u8; 8];
            packed_bytes.copy_from_slice(&body[10..18]);
            let packed = u64::from_be_bytes(packed_bytes);
            let rate = (packed >> 44) as u32;
            let channels = (((packed >> 41) & 0x7) + 1) as usize;
            let bps = (((packed >> 36) & 0x1F) + 1) as u32;
            let total = packed & ((1u64 << 36) - 1);
            if rate == 0 {
                return Err("STREAMINFO sample rate is zero".to_string());
            }
            info = Some(FlacInfo {
                sample_rate: rate,
                channels,
                bits_per_sample: bps,
                total_samples: total,
                min_blocksize: min_bs,
                max_blocksize: max_bs,
                frames_offset: 0,
            });
        } else if block_type == 127 {
            return Err("invalid FLAC metadata block type 127".to_string());
        }
        pos += 4 + length;
        if last {
            break;
        }
    }
    let mut info = info.ok_or_else(|| "FLAC stream has no STREAMINFO".to_string())?;
    info.frames_offset = pos;
    Ok(info)
}

fn blocksize_of(code: u64) -> Option<usize> {
    Some(match code {
        1 => 192,
        2 => 576,
        3 => 1152,
        4 => 2304,
        5 => 4608,
        8 => 256,
        9 => 512,
        10 => 1024,
        11 => 2048,
        12 => 4096,
        13 => 8192,
        14 => 16384,
        15 => 32768,
        _ => return None,
    })
}

fn rate_of(code: u64) -> Option<u32> {
    Some(match code {
        1 => 88200,
        2 => 176400,
        3 => 192000,
        4 => 8000,
        5 => 16000,
        6 => 22050,
        7 => 24000,
        8 => 32000,
        9 => 44100,
        10 => 48000,
        11 => 96000,
        _ => return None,
    })
}

fn bps_of(code: u64) -> Option<u32> {
    Some(match code {
        1 => 8,
        2 => 12,
        4 => 16,
        5 => 20,
        6 => 24,
        _ => return None,
    })
}

fn read_utf8_number(reader: &mut BitReader) -> Result<u64, String> {
    let first = reader.read(8)?;
    if first < 0x80 {
        return Ok(first);
    }
    // Count leading one bits = total byte count (FLAC variant).
    let mut extra = 0u32;
    let mut mask = 0x80u64;
    while first & mask != 0 {
        extra += 1;
        mask >>= 1;
    }
    if !(2..=7).contains(&extra) {
        return Err("invalid UTF-8 coded frame number".to_string());
    }
    let mut value = if extra < 7 { first & (0xFF >> (extra + 1)) } else { 0 };
    for _ in 0..extra - 1 {
        let cont = reader.read(8)?;
        if cont & 0xC0 != 0x80 {
            return Err("invalid UTF-8 coded frame number".to_string());
        }
        value = (value << 6) | (cont & 0x3F);
    }
    Ok(value)
}

struct FrameHeader {
    blocksize: usize,
    sample_rate: u32,
    channels: usize,
    decorrelation: Option<&'static str>,
    bits_per_sample: u32,
    #[allow(dead_code)]
    number: u64,
    #[allow(dead_code)]
    variable_blocksize: bool,
}

fn read_frame_header(
    reader: &mut BitReader,
    data: &[u8],
    frame_start: usize,
    info: &FlacInfo,
) -> Result<FrameHeader, String> {
    let sync = reader.read(14)?;
    if sync != 0b11111111111110 {
        return Err(format!("FLAC frame sync not found at byte {}", frame_start));
    }
    reader.read(1)?; // reserved
    let variable = reader.read(1)? == 1;
    let bs_code = reader.read(4)?;
    let rate_code = reader.read(4)?;
    let chan_code = reader.read(4)?;
    let bps_code = reader.read(3)?;
    reader.read(1)?; // reserved
    let number = read_utf8_number(reader)?;
    if bs_code == 0 {
        return Err("reserved FLAC blocksize code 0".to_string());
    }
    let blocksize = if bs_code == 6 {
        reader.read(8)? as usize + 1
    } else if bs_code == 7 {
        reader.read(16)? as usize + 1
    } else {
        blocksize_of(bs_code).expect("bs_code 1-15 handled")
    };
    let rate = match rate_code {
        0 => info.sample_rate,
        12 => reader.read(8)? as u32 * 1000,
        13 => reader.read(16)? as u32,
        14 => reader.read(16)? as u32 * 10,
        15 => return Err("invalid FLAC sample-rate code 15".to_string()),
        _ => rate_of(rate_code).expect("rate_code 1-11 handled"),
    };
    let (channels, decorrelation) = if chan_code < 8 {
        (chan_code as usize + 1, None)
    } else {
        match chan_code {
            8 => (2, Some("left/side")),
            9 => (2, Some("right/side")),
            10 => (2, Some("mid/side")),
            _ => {
                return Err(format!(
                    "reserved FLAC channel assignment {}",
                    chan_code
                ))
            }
        }
    };
    let bps = if bps_code == 0 {
        info.bits_per_sample
    } else if let Some(b) = bps_of(bps_code) {
        b
    } else {
        return Err(format!("reserved FLAC sample-size code {}", bps_code));
    };
    let header_end = reader.byte_pos();
    let stored_crc8 = reader.read(8)? as u32;
    if crc8(&data[frame_start..header_end]) != stored_crc8 {
        return Err(format!(
            "FLAC frame header CRC-8 mismatch at byte {}",
            frame_start
        ));
    }
    Ok(FrameHeader {
        blocksize,
        sample_rate: rate,
        channels,
        decorrelation,
        bits_per_sample: bps,
        number,
        variable_blocksize: variable,
    })
}

fn read_residual(
    reader: &mut BitReader,
    blocksize: usize,
    order: usize,
    stats: &mut FlacStats,
) -> Result<Vec<i64>, String> {
    let method = reader.read(2)?;
    let (param_bits, escape) = match method {
        0 => (4u32, 0xFu64),
        1 => (5u32, 0x1Fu64),
        _ => {
            return Err(format!(
                "reserved FLAC residual coding method {}",
                method
            ))
        }
    };
    let partition_order = reader.read(4)? as u32;
    let partitions = 1usize << partition_order;
    if blocksize % partitions != 0 {
        return Err("FLAC blocksize not divisible by partitions".to_string());
    }
    let per_partition = blocksize / partitions;
    let mut residual: Vec<i64> = Vec::with_capacity(blocksize - order.min(blocksize));
    for part in 0..partitions {
        if per_partition < if part == 0 { order } else { 0 } {
            return Err("FLAC residual partition underflow".to_string());
        }
        let count = per_partition - if part == 0 { order } else { 0 };
        let param = reader.read(param_bits)?;
        if param == escape {
            stats.escape_partitions += 1;
            let raw_bits = reader.read(5)? as u32;
            if raw_bits == 0 {
                residual.extend(std::iter::repeat(0).take(count));
            } else {
                for _ in 0..count {
                    residual.push(reader.read_signed(raw_bits)?);
                }
            }
        } else {
            for _ in 0..count {
                let quotient = reader.read_unary()?;
                let value = (quotient << param)
                    | if param > 0 { reader.read(param as u32)? } else { 0 };
                // zigzag: even -> value/2, odd -> -(value+1)/2
                residual.push(if value % 2 == 0 {
                    (value / 2) as i64
                } else {
                    -(((value + 1) / 2) as i64)
                });
            }
        }
    }
    Ok(residual)
}

fn read_subframe(
    reader: &mut BitReader,
    blocksize: usize,
    bps: u32,
    stats: &mut FlacStats,
) -> Result<Vec<i64>, String> {
    if reader.read(1)? != 0 {
        return Err("FLAC subframe padding bit is not zero".to_string());
    }
    let sub_type = reader.read(6)?;
    let mut wasted = 0u32;
    if reader.read(1)? != 0 {
        wasted = reader.read_unary()? as u32 + 1;
    }
    if wasted >= bps {
        return Err("FLAC wasted bits exceed sample size".to_string());
    }
    let eff_bps = bps - wasted;

    if sub_type == 0 {
        // constant
        stats.note_kind("constant".to_string());
        let sample = reader.read_signed(eff_bps)? << wasted;
        return Ok(vec![sample; blocksize]);
    }
    if sub_type == 1 {
        // verbatim
        stats.note_kind("verbatim".to_string());
        let mut out = Vec::with_capacity(blocksize);
        for _ in 0..blocksize {
            out.push(reader.read_signed(eff_bps)? << wasted);
        }
        return Ok(out);
    }
    let mut samples: Vec<i64>;
    if (0b001000..=0b001111).contains(&sub_type) {
        // fixed predictor
        let order = (sub_type & 0x7) as usize;
        if order > 4 {
            return Err(format!(
                "reserved FLAC fixed predictor order {}",
                order
            ));
        }
        stats.note_kind(format!("fixed{}", order));
        samples = Vec::with_capacity(blocksize);
        for _ in 0..order {
            samples.push(reader.read_signed(eff_bps)?);
        }
        samples.extend(read_residual(reader, blocksize, order, stats)?);
        for i in order..blocksize {
            let pred: i128 = match order {
                0 => 0,
                1 => samples[i - 1] as i128,
                2 => 2 * samples[i - 1] as i128 - samples[i - 2] as i128,
                3 => {
                    3 * samples[i - 1] as i128 - 3 * samples[i - 2] as i128
                        + samples[i - 3] as i128
                }
                _ => {
                    4 * samples[i - 1] as i128 - 6 * samples[i - 2] as i128
                        + 4 * samples[i - 3] as i128 - samples[i - 4] as i128
                }
            };
            samples[i] = (samples[i] as i128 + pred) as i64;
        }
    } else if sub_type & 0b100000 != 0 {
        // LPC
        let order = ((sub_type & 0x1F) + 1) as usize;
        stats.note_kind("lpc".to_string());
        stats.max_lpc_order = stats.max_lpc_order.max(order as u32);
        samples = Vec::with_capacity(blocksize);
        for _ in 0..order {
            samples.push(reader.read_signed(eff_bps)?);
        }
        let precision = reader.read(4)? as u32 + 1;
        if precision == 16 {
            return Err("invalid FLAC LPC coefficient precision".to_string());
        }
        let shift = reader.read_signed(5)?;
        let mut coeffs = Vec::with_capacity(order);
        for _ in 0..order {
            coeffs.push(reader.read_signed(precision)?);
        }
        samples.extend(read_residual(reader, blocksize, order, stats)?);
        for i in order..blocksize {
            let mut acc: i128 = 0;
            // coeffs[0] multiplies the most recent sample.
            for (j, &coeff) in coeffs.iter().enumerate() {
                acc += coeff as i128 * samples[i - 1 - j] as i128;
            }
            // Python: samples[i] += acc >> shift (arithmetic).
            // Negative shift is not produced by conforming encoders;
            // treat as left shift rather than guessing samples.
            let pred = if shift >= 0 { acc >> shift } else { acc << (-shift) };
            samples[i] = (samples[i] as i128 + pred) as i64;
        }
    } else {
        return Err(format!("reserved FLAC subframe type {:06b}", sub_type));
    }
    if wasted > 0 {
        for s in samples.iter_mut() {
            *s <<= wasted;
        }
    }
    Ok(samples)
}

fn decorrelate(chan: Vec<Vec<i64>>, mode: Option<&str>) -> Vec<Vec<i64>> {
    match mode {
        None => chan,
        Some("left/side") => {
            let (a, b) = (&chan[0], &chan[1]);
            vec![
                a.clone(),
                a.iter().zip(b.iter()).map(|(l, s)| l - s).collect(),
            ]
        }
        Some("right/side") => {
            let (a, b) = (&chan[0], &chan[1]);
            vec![
                a.iter().zip(b.iter()).map(|(s, r)| s + r).collect(),
                b.clone(),
            ]
        }
        _ => {
            // mid/side
            let (a, b) = (&chan[0], &chan[1]);
            let mut left = Vec::with_capacity(a.len());
            let mut right = Vec::with_capacity(a.len());
            for (mid, side) in a.iter().zip(b.iter()) {
                let m = (mid << 1) | (side & 1);
                left.push((m + side) / 2);
                right.push((m - side) / 2);
            }
            vec![left, right]
        }
    }
}

fn decode_flac(data: &[u8]) -> Result<Decoded, String> {
    let info = parse_flac_header(data)?;
    let mut stats = FlacStats::default();
    let mut chan: Vec<Vec<i64>> = vec![Vec::new(); info.channels];
    let mut reader = BitReader::new(data, info.frames_offset);
    // flac.py iter_flac_frames: stops cleanly at end of stream;
    // corruption raises.
    while reader.pos < data.len() {
        let frame_start = reader.byte_pos();
        if data[frame_start] == 0 {
            // Zero bytes at EOF are padding some encoders append.
            // Only tolerate all-zero.
            if data[frame_start..].iter().all(|&b| b == 0) {
                break;
            }
            return Err(format!(
                "FLAC frame sync not found at byte {}",
                frame_start
            ));
        }
        let header = read_frame_header(&mut reader, data, frame_start, &info)?;
        if header.sample_rate != info.sample_rate {
            return Err("FLAC frame sample rate differs from STREAMINFO".to_string());
        }
        if header.channels != info.channels {
            return Err(
                "FLAC frame channel count differs from STREAMINFO".to_string()
            );
        }
        let mut frame_chan: Vec<Vec<i64>> = Vec::with_capacity(header.channels);
        for c in 0..header.channels {
            let mut bps = header.bits_per_sample;
            // Side channel carries one extra bit.
            let side = match header.decorrelation {
                Some("left/side") => c == 1,
                Some("right/side") => c == 0,
                Some("mid/side") => c == 1,
                _ => false,
            };
            if side {
                bps += 1;
            }
            frame_chan.push(read_subframe(
                &mut reader,
                header.blocksize,
                bps,
                &mut stats,
            )?);
        }
        if let Some(mode) = header.decorrelation {
            stats.note_mode(mode);
        }
        reader.align_byte()?;
        let crc_pos = reader.byte_pos();
        let stored_crc16 = reader.read(16)? as u32;
        if crc16(&data[frame_start..crc_pos]) != stored_crc16 {
            return Err(format!(
                "FLAC frame CRC-16 mismatch at byte {}: \
                 file is corrupt; refusing to emit wrong samples",
                frame_start
            ));
        }
        stats.frames += 1;
        let frame_chan = decorrelate(frame_chan, header.decorrelation);
        for c in 0..info.channels {
            chan[c].extend_from_slice(&frame_chan[c]);
        }
    }
    if info.total_samples > 0 && chan[0].len() as u64 != info.total_samples {
        return Err(format!(
            "FLAC decoded {} samples but STREAMINFO declares {}: \
             file is truncated or corrupt",
            chan[0].len(),
            info.total_samples
        ));
    }
    // ints_to_floats: scale exactly as FFmpeg scales integer PCM.
    let scale = 1.0 / (1u64 << (info.bits_per_sample - 1)) as f64;
    let channels: Vec<Vec<f64>> = chan
        .iter()
        .map(|c| c.iter().map(|&v| v as f64 * scale).collect())
        .collect();
    // decoder.py flac_probe_report(path, stats): discards honestly
    // empty; STREAMINFO total may be 0 = unknown -> duration null.
    let duration = if info.total_samples > 0 {
        py_json_float6(info.duration_sec())
    } else {
        "null".to_string()
    };
    let report_json = format!(
        "{{\"decoder\":{},\"format\":{},\"sample_rate_hz\":{},\"channels\":{},\
         \"bits_per_sample\":{},\"duration_sec\":{},\"discards\":[],\
         \"exactness\":{},\"prediction\":{}}}",
        json_str(DECODER_FLAC),
        json_str(&info.format_name()),
        info.sample_rate,
        info.channels,
        info.bits_per_sample,
        duration,
        json_str(
            "exact: FLAC is lossless; decoded samples \
             are the stored samples, CRC-verified"
        ),
        stats.report_json(),
    );
    Ok(Decoded {
        channels,
        sample_rate: info.sample_rate,
        decoder: DECODER_FLAC,
        discards_json: "[]".to_string(),
        report_json,
    })
}

/// Owned WAV/FLAC decode from bytes.
/// Ok(Some) = owned and decoded; Ok(None) = not WAV/FLAC or WAV
/// codec not owned (caller falls back and names it); Err = fLaC
/// magic present but stream corrupt/unsupported (reported, never
/// silently handed to fallback — flac.py is_owned_flac bound).
pub fn decode_wav_flac(bytes: &[u8]) -> Result<Option<Decoded>, String> {
    let decoded = if bytes.len() >= 4 && &bytes[0..4] == b"fLaC" {
        decode_flac(bytes).map(Some)
    } else if bytes.len() >= 4
        && (&bytes[0..4] == b"RIFF" || &bytes[0..4] == b"RF64") {
        Ok(decode_wav(bytes))
    } else {
        Ok(None)
    }?;
    Ok(decoded.map(sanitize_and_surface_antiphase))
}

/// B2/B8 float sanitise + G8 antiphase surfacing, decoder.py
/// SanitizeStats/AntiphaseTracker parity. Sanitising is a
/// named bound, never silent: non-finite -> 0.0, magnitude
/// above 4.0 clamped, counts in discards as
/// "sample-sanitisation". Antiphase stereo (both channels
/// sounding, correlation <= -0.9, >=1024 frames) is named
/// "stereo-cancellation" so a mono downmix is UNKNOWN, not
/// silence/noise. Python surfaces antiphase only on a mono
/// target; Rust Decoded is native-channel, so the bound is
/// surfaced at native decode for any mono consumer to join.
fn sanitize_and_surface_antiphase(mut d: Decoded) -> Decoded {
    let (mut nonfinite, mut clamped, mut total) = (0usize, 0usize, 0usize);
    for chan in d.channels.iter_mut() {
        total += chan.len();
        for v in chan.iter_mut() {
            if !v.is_finite() { *v = 0.0; nonfinite += 1; }
            else if *v > 4.0 { *v = 4.0; clamped += 1; }
            else if *v < -4.0 { *v = -4.0; clamped += 1; }
        }
    }
    let mut entries: Vec<String> = Vec::new();
    if nonfinite > 0 || clamped > 0 {
        entries.push(format!(
            "{{\"kind\":\"sample-sanitisation\",\"detail\":{},\"nonfinite_replaced\":{},\"extreme_clamped\":{},\"clamp_bound\":4.0,\"total_samples\":{}}}",
            json_str(&format!(
                "{} non-finite sample(s) replaced with 0.0 and {} extreme sample(s) clamped to +/-4.0 of {} decoded sample(s); the stored values were not analysable audio and are not reported as heard",
                nonfinite, clamped, total)),
            nonfinite, clamped, total));
    }
    if d.channels.len() == 2 {
        let (l, r) = (&d.channels[0], &d.channels[1]);
        let n = l.len().min(r.len());
        if n >= 1024 {
            let (mut sl2, mut sr2, mut slr) = (0.0, 0.0, 0.0);
            for i in 0..n {
                sl2 += l[i] * l[i];
                sr2 += r[i] * r[i];
                slr += l[i] * r[i];
            }
            let rms_l = (sl2 / n as f64).sqrt();
            let rms_r = (sr2 / n as f64).sqrt();
            if rms_l >= 1e-3 && rms_r >= 1e-3 {
                let corr = (slr / n as f64) / (rms_l * rms_r);
                if corr <= -0.9 {
                    let mono_rms = ((sl2 + sr2 + 2.0 * slr)
                        / n as f64).max(0.0).sqrt() / 2.0f64.sqrt();
                    let mono_db = 20.0 * mono_rms.max(1e-7).log10();
                    entries.push(format!(
                        "{{\"kind\":\"stereo-cancellation\",\"detail\":{},\"correlation\":{},\"left_rms_db\":{},\"right_rms_db\":{},\"mono_rms_db\":{}}}",
                        json_str(&format!(
                            "stereo channels are in antiphase (correlation {:.3}); the mono downmix cancels to {:.1} dB RMS while each channel sounds at {:.1}/{:.1} dB RMS: mono hearing of this file is UNKNOWN, not silence",
                            corr, mono_db,
                            20.0 * rms_l.log10(), 20.0 * rms_r.log10())),
                        py_num(round_dp(corr, 4)),
                        py_num(round_dp(20.0 * rms_l.log10(), 2)),
                        py_num(round_dp(20.0 * rms_r.log10(), 2)),
                        py_num(round_dp(mono_db, 2))));
                }
            }
        }
    }
    if !entries.is_empty() {
        d.discards_json = format!("[{}]", entries.join(","));
        d.report_json = d.report_json.replacen(
            "\"discards\":[]",
            &format!("\"discards\":{}", d.discards_json), 1);
    }
    d
}

/// FFmpeg-fallback Decoded record (decoder.py decode_audio /
/// mp3_fallback_report / aac_fallback_report shape): the caller
/// supplies samples it decoded by fallback; discards are unknown.
/// With a named reason, discards carry the owned-decoder-fallback
/// entry and the report names fallback_reason; without one,
/// discards_json is "null" (unknown, not absent).
pub fn fallback_decoded(
    channels: Vec<Vec<f64>>,
    sample_rate: u32,
    fallback_reason: Option<&str>,
) -> Decoded {
    let (discards_json, report_json) = match fallback_reason {
        Some(reason) => {
            let discards = format!(
                "[{{\"kind\":\"owned-decoder-fallback\",\"detail\":{}}}]",
                json_str(&format!(
                    "{}; decoded by FFmpeg fallback, named here, never guessed",
                    reason
                ))
            );
            let report = format!(
                "{{\"decoder\":{},\"sample_rate_hz\":{},\"channels\":{},\
                 \"discards\":{},\"exactness\":{},\"fallback_reason\":{}}}",
                json_str(DECODER_FFMPEG),
                sample_rate,
                channels.len(),
                discards,
                json_str(
                    "ffmpeg decode (owned-decoder bound); \
                     discards beyond the fallback reason \
                     not reported by ffmpeg"
                ),
                json_str(reason),
            );
            (discards, report)
        }
        None => {
            let report = format!(
                "{{\"decoder\":{},\"sample_rate_hz\":{},\"channels\":{},\
                 \"discards\":null,\"exactness\":{}}}",
                json_str(DECODER_FFMPEG),
                sample_rate,
                channels.len(),
                json_str("ffmpeg decode; discards not reported by ffmpeg"),
            );
            ("null".to_string(), report)
        }
    };
    Decoded {
        channels,
        sample_rate,
        decoder: DECODER_FFMPEG,
        discards_json,
        report_json,
    }
}

// ------------------------------------------------------------ RESAMPLE

const PHASES: usize = 1024;
const HALF_WIDTH: f64 = 32.0; // zero crossings each side, at the lower rate

fn kernel_table(in_rate: u32, out_rate: u32) -> &'static (Vec<Vec<f64>>, usize) {
    // Bundle exact optimisation: cached kernel table, same values.
    static CACHE: std::sync::OnceLock<std::sync::Mutex<std::collections::HashMap<(u32, u32), &'static (Vec<Vec<f64>>, usize)>>> =
        std::sync::OnceLock::new();
    let cache = CACHE.get_or_init(|| std::sync::Mutex::new(std::collections::HashMap::new()));
    {
        let guard = cache.lock().unwrap();
        if let Some(t) = guard.get(&(in_rate, out_rate)) { return t; }
    }
    let built = kernel_table_build(in_rate, out_rate);
    let leaked: &'static (Vec<Vec<f64>>, usize) = Box::leak(Box::new(built));
    cache.lock().unwrap().insert((in_rate, out_rate), leaked);
    leaked
}

fn kernel_table_build(in_rate: u32, out_rate: u32) -> (Vec<Vec<f64>>, usize) {
    let ratio = out_rate as f64 / in_rate as f64;
    let cutoff = ratio.min(1.0) * 0.92;
    // taps span HALF_WIDTH/cutoff input samples each side
    let half_taps = (HALF_WIDTH / cutoff).ceil() as usize;
    let mut table = Vec::with_capacity(PHASES);
    for phase in 0..PHASES {
        let frac = phase as f64 / PHASES as f64;
        let mut coeffs = Vec::with_capacity(2 * half_taps + 1);
        let mut total = 0.0;
        for k in -(half_taps as i64)..=(half_taps as i64) {
            let x = (k as f64 - frac) * cutoff;
            let sinc = if x.abs() < 1e-9 {
                1.0
            } else {
                (std::f64::consts::PI * x).sin() / (std::f64::consts::PI * x)
            };
            // Blackman window over the kernel span
            let t = (k as f64 - frac) / half_taps as f64;
            let window = if t.abs() >= 1.0 {
                0.0
            } else {
                0.42 + 0.5 * (std::f64::consts::PI * t).cos()
                    + 0.08 * (2.0 * std::f64::consts::PI * t).cos()
            };
            let c = sinc * window * cutoff;
            coeffs.push(c);
            total += c;
        }
        if total != 0.0 {
            for c in coeffs.iter_mut() {
                *c /= total;
            }
        }
        table.push(coeffs);
    }
    (table, half_taps)
}

/// decoder.py resample_channel: anti-aliased resample of one
/// channel (whole-buffer). Identity / empty returns a copy.
/// A zero rate cannot be resampled (Python raises); here it
/// returns empty rather than inventing samples.
pub fn resample(samples: &[f64], from: u32, to: u32) -> Vec<f64> {
    if from == to || samples.is_empty() {
        return samples.to_vec();
    }
    if from == 0 || to == 0 {
        return Vec::new();
    }
    let (table, half_taps) = kernel_table(from, to);
    let half_taps = *half_taps;
    let ratio = from as f64 / to as f64; // input samples per output sample
    let out_len = (samples.len() as f64 / ratio) as usize;
    let n = samples.len() as i64;
    let mut out = vec![0.0f64; out_len];
    for (i, slot) in out.iter_mut().enumerate() {
        let pos = i as f64 * ratio;
        let base = pos as i64; // int(pos), pos >= 0
        let phase = (((pos - base as f64) * PHASES as f64) as usize) % PHASES;
        let coeffs = &table[phase];
        let mut acc = 0.0;
        let start = base - half_taps as i64;
        for (j, &c) in coeffs.iter().enumerate() {
            let idx = start + j as i64;
            if idx >= 0 && idx < n {
                acc += c * samples[idx as usize];
            }
        }
        *slot = acc;
    }
    out
}

// ------------------------------------------------------------ discards

// discards.py constants (documented evidence-strength bounds).
const LOW_BITRATE_KBPS: i64 = 96;

/// Minimal field extraction from a discards JSON array string:
/// entries are segmented at each "kind" key; fields are read
/// within their entry segment. Missing / null reads as None
/// (unknown), never as lossless — discards.py discard_bounds.
struct DiscardEntry<'a> {
    kind: String,
    segment: &'a str,
}

fn discard_entries(discards_json: &str) -> Vec<DiscardEntry<'_>> {
    let mut starts: Vec<usize> = Vec::new();
    let bytes = discards_json.as_bytes();
    let needle = b"\"kind\"";
    let mut i = 0;
    while i + needle.len() <= bytes.len() {
        if &bytes[i..i + needle.len()] == needle {
            starts.push(i);
            i += needle.len();
        } else {
            i += 1;
        }
    }
    let mut entries = Vec::new();
    for (n, &start) in starts.iter().enumerate() {
        let end = starts.get(n + 1).copied().unwrap_or(discards_json.len());
        let segment = &discards_json[start..end];
        if let Some(kind) = json_string_field(segment, "kind") {
            entries.push(DiscardEntry { kind, segment });
        }
    }
    entries
}

/// Value position just after `"key" :` in a JSON fragment.
fn field_value_pos(fragment: &str, key: &str) -> Option<usize> {
    let pat = format!("\"{}\"", key);
    let at = fragment.find(&pat)? + pat.len();
    let rest = &fragment[at..];
    let colon = rest.find(':')?;
    let mut p = at + colon + 1;
    while p < fragment.len() && fragment.as_bytes()[p].is_ascii_whitespace() {
        p += 1;
    }
    Some(p)
}

fn parse_json_string(s: &str) -> Option<String> {
    let bytes = s.as_bytes();
    if bytes.first() != Some(&b'"') {
        return None;
    }
    let mut out = String::new();
    let mut i = 1;
    while i < bytes.len() {
        match bytes[i] {
            b'"' => return Some(out),
            b'\\' => {
                i += 1;
                match *bytes.get(i)? {
                    b'"' => out.push('"'),
                    b'\\' => out.push('\\'),
                    b'/' => out.push('/'),
                    b'b' => out.push('\u{08}'),
                    b'f' => out.push('\u{0c}'),
                    b'n' => out.push('\n'),
                    b'r' => out.push('\r'),
                    b't' => out.push('\t'),
                    b'u' => {
                        let hex = s.get(i + 1..i + 5)?;
                        let mut cp = u32::from_str_radix(hex, 16).ok()?;
                        i += 4;
                        // surrogate pair
                        if (0xD800..0xDC00).contains(&cp)
                            && s.get(i + 1..i + 3) == Some("\\u")
                        {
                            if let Some(lo) = s
                                .get(i + 3..i + 7)
                                .and_then(|h| u32::from_str_radix(h, 16).ok())
                            {
                                if (0xDC00..0xE000).contains(&lo) {
                                    cp = 0x10000
                                        + ((cp - 0xD800) << 10)
                                        + (lo - 0xDC00);
                                    i += 6;
                                }
                            }
                        }
                        out.push(char::from_u32(cp).unwrap_or('\u{fffd}'));
                    }
                    _ => return None,
                }
                i += 1;
            }
            _ => {
                // copy one UTF-8 char
                let ch_len = s[i..].chars().next()?.len_utf8();
                out.push_str(&s[i..i + ch_len]);
                i += ch_len;
            }
        }
    }
    None
}

fn json_string_field(fragment: &str, key: &str) -> Option<String> {
    let p = field_value_pos(fragment, key)?;
    parse_json_string(&fragment[p..])
}

fn json_raw_number_field(fragment: &str, key: &str) -> Option<String> {
    let p = field_value_pos(fragment, key)?;
    let rest = &fragment[p..];
    if rest.starts_with("null") { return None; }
    let end = rest.find(|c: char| !(c.is_ascii_digit() || matches!(c, '-' | '+' | '.' | 'e' | 'E'))).unwrap_or(rest.len());
    Some(rest[..end].to_string())
}

fn json_number_field(fragment: &str, key: &str) -> Option<f64> {
    let p = field_value_pos(fragment, key)?;
    let rest = &fragment[p..];
    if rest.starts_with("null") {
        return None;
    }
    let end = rest
        .find(|c: char| !(c.is_ascii_digit() || matches!(c, '-' | '+' | '.' | 'e' | 'E')))
        .unwrap_or(rest.len());
    rest[..end].parse::<f64>().ok()
}

/// histogram_kbps object keys (bitrate entry) as ints.
fn histogram_rates(segment: &str) -> Vec<i64> {
    let mut rates = Vec::new();
    let Some(p) = field_value_pos(segment, "histogram_kbps") else {
        return rates;
    };
    let rest = &segment[p..];
    if !rest.starts_with('{') {
        return rates;
    }
    // flat object of "kbps": count — scan to its closing brace,
    // skipping quoted strings so braces inside them cannot end it.
    let bytes = rest.as_bytes();
    let mut i = 1;
    let mut expect_key = true;
    while i < bytes.len() {
        match bytes[i] {
            b'}' => break,
            b'"' => {
                if let Some(s) = parse_json_string(&rest[i..]) {
                    if expect_key {
                        if let Ok(rate) = s.parse::<i64>() {
                            rates.push(rate);
                        }
                    }
                    // advance past the closing quote (raw scan,
                    // escape-aware enough for numeric keys/values)
                    i += 1;
                    while i < bytes.len() && bytes[i] != b'"' {
                        if bytes[i] == b'\\' {
                            i += 1;
                        }
                        i += 1;
                    }
                    i += 1; // closing quote
                    expect_key = false;
                } else {
                    break;
                }
            }
            b',' => {
                expect_key = true;
                i += 1;
            }
            _ => i += 1,
        }
    }
    rates
}

fn unknown_entry(topic: &str, what: &str, evidence: &str) -> String {
    format!(
        "{{\"topic\":{},\"what\":{},\"evidence\":{}}}",
        json_str(topic),
        json_str(what),
        json_str(evidence)
    )
}

/// discards.py discard_unknowns, as a JSON array string.
/// `discards_json` is the discards array text, or "null" when
/// discards are unknown (FFmpeg fallback). Lossless decoders get
/// the honest statement; unknown discards get their own unknown;
/// otherwise bandwidth / joint-stereo / low-bitrate bounds that
/// actually apply. Strings match discards.py exactly.
pub fn discard_unknowns_json(
    decoder: &str,
    discards_json: &str,
    fallback_reason: Option<&str>,
) -> String {
    let lossless = decoder == DECODER_WAV || decoder == DECODER_FLAC;
    if lossless {
        return format!(
            "[{}]",
            unknown_entry(
                "encoder_discards",
                "nothing discarded by the format (lossless)",
                &format!(
                    "decoded by {}; stored samples are the original \
                     samples, so hearing bounds are the tool's own, \
                     not the file's",
                    decoder
                ),
            )
        );
    }
    let trimmed = discards_json.trim();
    let entries = discard_entries(discards_json);
    let unknown_discards = trimmed.is_empty()
        || trimmed == "null"
        || entries.iter().any(|e| e.kind == "owned-decoder-fallback");
    if unknown_discards {
        let reason = match fallback_reason {
            Some(r) if !r.is_empty() => format!(" ({})", r),
            _ => String::new(),
        };
        return format!(
            "[{}]",
            unknown_entry(
                "encoder_discards",
                "what the encoder discarded is unknown",
                &format!(
                    "decoded by FFmpeg fallback{}; FFmpeg reports no \
                     discards, so bandwidth, bitrate and \
                     stereo-sharing bounds on this hearing are \
                     unknown, not absent",
                    reason
                ),
            )
        );
    }
    let mut bandwidth_p95: Option<f64> = None;
    let mut bandwidth_raw: Option<String> = None;
    let mut nyquist: Option<f64> = None;
    let mut nyquist_raw: Option<String> = None;
    let mut joint_share: Option<f64> = None;
    let mut ms_share: Option<f64> = None;
    let mut intensity_share: Option<f64> = None;
    let mut bitrate_max: Option<i64> = None;
    let mut bitrate_detail: Option<String> = None;
    for entry in &entries {
        match entry.kind.as_str() {
            "encoder-bandwidth" => {
                bandwidth_p95 = json_number_field(entry.segment, "bandwidth_p95_hz");
                bandwidth_raw = json_raw_number_field(entry.segment, "bandwidth_p95_hz");
                nyquist = json_number_field(entry.segment, "nyquist_hz");
                nyquist_raw = json_raw_number_field(entry.segment, "nyquist_hz");
            }
            "bitrate" => {
                let rates = histogram_rates(entry.segment);
                if !rates.is_empty() {
                    bitrate_max = rates.iter().max().copied();
                }
                bitrate_detail = json_string_field(entry.segment, "detail");
            }
            "joint-stereo" => {
                joint_share = json_number_field(entry.segment, "joint_frame_share");
                ms_share = json_number_field(entry.segment, "ms_frame_share");
                intensity_share =
                    json_number_field(entry.segment, "intensity_frame_share");
            }
            _ => {}
        }
    }
    let mut out: Vec<String> = Vec::new();
    if let Some(bw) = bandwidth_p95 {
        let bw = bandwidth_raw.clone().unwrap_or_else(|| py_num(bw));
        let nyq = match nyquist {
            Some(n) if n != 0.0 => format!(" of {} Hz Nyquist",
                nyquist_raw.clone().unwrap_or_else(|| py_num(n))),
            _ => String::new(),
        };
        out.push(unknown_entry(
            "encoder_bandwidth",
            &format!("content above ~{} Hz was discarded by the encoder", bw),
            &format!(
                "highest spectral content p95 {} Hz{}; treble hearing \
                 above that bound is limited by the file, not the tool",
                bw, nyq
            ),
        ));
    }
    if let Some(joint) = joint_share {
        if joint != 0.0 {
            out.push(unknown_entry(
                "joint_stereo",
                "stereo placement was partly shared by the encoder",
                &format!(
                    "{:.1}% joint-stereo frames, {:.1}% mid/side, \
                     {:.1}% intensity; left/right claims are bounded \
                     by that sharing",
                    joint * 100.0,
                    ms_share.unwrap_or(0.0) * 100.0,
                    intensity_share.unwrap_or(0.0) * 100.0,
                ),
            ));
        }
    }
    if let Some(max_rate) = bitrate_max {
        if max_rate <= LOW_BITRATE_KBPS {
            out.push(unknown_entry(
                "low_bitrate",
                "fine spectral detail was discarded at low bitrate",
                &format!(
                    "{}; at <= {} kbps the encoder keeps only \
                     psychoacoustically dominant content, so quiet \
                     detail under loud sound is not in the file to hear",
                    bitrate_detail.as_deref().unwrap_or("low bitrate"),
                    LOW_BITRATE_KBPS
                ),
            ));
        }
    }
    format!("[{}]", out.join(","))
}

// ------------------------------------------------------------ tests

#[cfg(test)]
mod tests {
    use super::*;

    fn wav_bytes(tag: u16, channels: u16, rate: u32, bits: u16, data: &[u8]) -> Vec<u8> {
        let mut b = Vec::new();
        b.extend_from_slice(b"RIFF");
        b.extend_from_slice(&(36 + data.len() as u32).to_le_bytes());
        b.extend_from_slice(b"WAVEfmt ");
        b.extend_from_slice(&16u32.to_le_bytes());
        b.extend_from_slice(&tag.to_le_bytes());
        b.extend_from_slice(&channels.to_le_bytes());
        b.extend_from_slice(&rate.to_le_bytes());
        b.extend_from_slice(&(rate * channels as u32 * (bits as u32 / 8)).to_le_bytes());
        b.extend_from_slice(&(channels * (bits / 8)).to_le_bytes());
        b.extend_from_slice(&bits.to_le_bytes());
        b.extend_from_slice(b"data");
        b.extend_from_slice(&(data.len() as u32).to_le_bytes());
        b.extend_from_slice(data);
        b
    }

    #[test]
    fn wav_pcm16_stereo_exact() {
        let mut data = Vec::new();
        for v in [0i16, 16384, -32768, 32767] {
            data.extend_from_slice(&v.to_le_bytes());
        }
        let d = decode_wav_flac(&wav_bytes(1, 2, 44100, 16, &data))
            .unwrap()
            .unwrap();
        assert_eq!(d.decoder, "tinytunes-wav");
        assert_eq!(d.sample_rate, 44100);
        assert_eq!(d.channels[0], vec![0.0, -1.0]);
        assert_eq!(d.channels[1], vec![0.5, 32767.0 / 32768.0]);
        assert_eq!(d.discards_json, "[]");
        assert!(d.report_json.contains("\"format\":\"wav-pcm16\""));
        assert!(d.report_json.contains("\"duration_sec\":4.5e-05"));
    }

    #[test]
    fn wav_pcm8_24_float32_scaling() {
        let d = decode_wav_flac(&wav_bytes(1, 1, 8000, 8, &[128, 255, 0]))
            .unwrap()
            .unwrap();
        assert_eq!(d.channels[0], vec![0.0, 127.0 / 128.0, -1.0]);
        // 24-bit: 0x400000 = 4194304 -> 0.5 ; -8388608 -> -1.0
        let d = decode_wav_flac(&wav_bytes(
            1,
            1,
            8000,
            24,
            &[0x00, 0x00, 0x40, 0x00, 0x00, 0x80],
        ))
        .unwrap()
        .unwrap();
        assert_eq!(d.channels[0], vec![0.5, -1.0]);
        let mut data = Vec::new();
        data.extend_from_slice(&0.25f32.to_le_bytes());
        let d = decode_wav_flac(&wav_bytes(3, 1, 48000, 32, &data))
            .unwrap()
            .unwrap();
        assert_eq!(d.channels[0], vec![0.25]);
        assert!(d.report_json.contains("wav-float32"));
    }

    #[test]
    fn float_sanitize_and_antiphase_discards() {
        // B2/B8: NaN/Inf -> 0, 1e30 clamped, counts named.
        let mut data = Vec::new();
        for v in [f32::NAN, f32::INFINITY, 1e30f32, -1e30, 0.5] {
            data.extend_from_slice(&v.to_le_bytes());
        }
        let d = decode_wav_flac(&wav_bytes(3, 1, 44100, 32, &data))
            .unwrap().unwrap();
        assert_eq!(d.channels[0], vec![0.0, 0.0, 4.0, -4.0, 0.5]);
        assert!(d.discards_json.contains("sample-sanitisation"),
                "{}", d.discards_json);
        assert!(d.discards_json.contains("\"nonfinite_replaced\":2"));
        assert!(d.discards_json.contains("\"extreme_clamped\":2"));
        assert!(d.report_json.contains("sample-sanitisation"));
        // G8: antiphase stereo named stereo-cancellation.
        let mut data = Vec::new();
        for i in 0..44100 {
            let v = (0.5 * (2.0 * std::f64::consts::PI * 440.0
                            * i as f64 / 44100.0).sin() * 32767.0) as i16;
            data.extend_from_slice(&v.to_le_bytes());
            data.extend_from_slice(&(-v).to_le_bytes());
        }
        let d = decode_wav_flac(&wav_bytes(1, 2, 44100, 16, &data))
            .unwrap().unwrap();
        assert!(d.discards_json.contains("stereo-cancellation"),
                "{}", d.discards_json);
        assert!(d.report_json.contains("stereo-cancellation"));
        // In-phase stereo: no discard invented.
        let mut data = Vec::new();
        for i in 0..44100 {
            let v = (0.5 * (2.0 * std::f64::consts::PI * 440.0
                            * i as f64 / 44100.0).sin() * 32767.0) as i16;
            data.extend_from_slice(&v.to_le_bytes());
            data.extend_from_slice(&v.to_le_bytes());
        }
        let d = decode_wav_flac(&wav_bytes(1, 2, 44100, 16, &data))
            .unwrap().unwrap();
        assert_eq!(d.discards_json, "[]");
    }

    #[test]
    fn not_owned_is_none_not_guessed() {
        assert!(decode_wav_flac(b"not audio at all").unwrap().is_none());
        assert!(decode_wav_flac(b"").unwrap().is_none());
        // WAV container, unowned codec tag 6 (alaw): fallback bound.
        assert!(decode_wav_flac(&wav_bytes(6, 1, 8000, 8, &[0, 0]))
            .unwrap()
            .is_none());
        // PCM12 not owned.
        assert!(decode_wav_flac(&wav_bytes(1, 1, 8000, 12, &[0, 0]))
            .unwrap()
            .is_none());
    }

    struct BitWriter {
        bytes: Vec<u8>,
        acc: u32,
        bits: u32,
    }
    impl BitWriter {
        fn new() -> Self {
            BitWriter { bytes: Vec::new(), acc: 0, bits: 0 }
        }
        fn write(&mut self, value: u64, bits: u32) {
            for i in (0..bits).rev() {
                self.acc = (self.acc << 1) | ((value >> i) & 1) as u32;
                self.bits += 1;
                if self.bits == 8 {
                    self.bytes.push(self.acc as u8);
                    self.acc = 0;
                    self.bits = 0;
                }
            }
        }
        fn align(&mut self) {
            if self.bits > 0 {
                self.bytes.push((self.acc << (8 - self.bits)) as u8);
                self.acc = 0;
                self.bits = 0;
            }
        }
    }

    /// Minimal native FLAC: mono 16-bit, one constant-subframe
    /// frame of 16 samples at 16384 (0.5), CRC-8/16 correct.
    fn flac_constant_bytes() -> Vec<u8> {
        let mut b = Vec::new();
        b.extend_from_slice(b"fLaC");
        b.push(0x80); // last metadata block, type 0 STREAMINFO
        b.extend_from_slice(&[0, 0, 34]);
        let mut si = [0u8; 34];
        si[0..2].copy_from_slice(&16u16.to_be_bytes()); // min blocksize
        si[2..4].copy_from_slice(&16u16.to_be_bytes()); // max blocksize
        let packed: u64 = (44100u64 << 44) | (0 << 41) | (15 << 36) | 16;
        si[10..18].copy_from_slice(&packed.to_be_bytes());
        b.extend_from_slice(&si);
        // frame header
        let frame_start = b.len();
        let mut w = BitWriter::new();
        w.write(0b11111111111110, 14); // sync
        w.write(0, 1); // reserved
        w.write(0, 1); // fixed blocksize stream
        w.write(6, 4); // blocksize: 8-bit (n-1) follows
        w.write(0, 4); // rate from STREAMINFO
        w.write(0, 4); // 1 channel
        w.write(4, 3); // 16 bps
        w.write(0, 1); // reserved
        w.write(0, 8); // frame number (UTF-8 coded)
        w.write(15, 8); // blocksize - 1 = 15
        w.align();
        let header = w.bytes.clone();
        b.extend_from_slice(&header);
        b.push(crc8(&b[frame_start..]) as u8);
        // constant subframe: pad 0, type 000000, wasted flag 0, sample
        let mut w = BitWriter::new();
        w.write(0, 1);
        w.write(0, 6);
        w.write(0, 1);
        w.write(16384, 16);
        w.align();
        b.extend_from_slice(&w.bytes);
        let crc = crc16(&b[frame_start..]) as u16;
        b.extend_from_slice(&crc.to_be_bytes());
        b
    }

    #[test]
    fn flac_constant_frame_crc_verified() {
        let d = decode_wav_flac(&flac_constant_bytes()).unwrap().unwrap();
        assert_eq!(d.decoder, "tinytunes-flac");
        assert_eq!(d.sample_rate, 44100);
        assert_eq!(d.channels.len(), 1);
        assert_eq!(d.channels[0], vec![0.5; 16]);
        assert_eq!(d.discards_json, "[]");
        assert!(d.report_json.contains("\"format\":\"flac-16bit\""));
        assert!(d.report_json.contains("\"frames_decoded\":1"));
        assert!(d.report_json.contains("\"constant\""));
        // Corrupt one frame byte: CRC must refuse, not fall back.
        let mut bad = flac_constant_bytes();
        let n = bad.len();
        bad[n - 3] ^= 0xFF;
        assert!(decode_wav_flac(&bad).is_err());
        // fLaC magic, broken header: Err, never None.
        assert!(decode_wav_flac(b"fLaCxxxx").is_err());
    }

    #[test]
    fn resample_identity_and_downsample() {
        let x = vec![0.1, -0.2, 0.3];
        assert_eq!(resample(&x, 16000, 16000), x);
        assert_eq!(resample(&[], 44100, 16000), Vec::<f64>::new());
        // Constant signal stays ~constant away from the edges;
        // out_len = int(44100 / (44100/16000)) = 16000.
        let dc = vec![0.5f64; 44100];
        let out = resample(&dc, 44100, 16000);
        assert_eq!(out.len(), 16000);
        assert!((out[8000] - 0.5).abs() < 1e-9);
        let up = resample(&vec![0.5f64; 16000], 16000, 44100);
        assert_eq!(up.len(), 44100);
        assert!((up[22050] - 0.5).abs() < 1e-9);
    }

    #[test]
    fn discard_unknowns_bounds() {
        // lossless
        let s = discard_unknowns_json("tinytunes-flac", "[]", None);
        assert!(s.contains("nothing discarded by the format (lossless)"));
        assert!(s.contains("decoded by tinytunes-flac"));
        // unknown (null discards, named fallback reason)
        let s = discard_unknowns_json("ffmpeg", "null", Some("intensity stereo"));
        assert!(s.contains("what the encoder discarded is unknown"));
        assert!(s.contains("FFmpeg fallback (intensity stereo)"));
        // owned-decoder-fallback entry also reads unknown
        let s = discard_unknowns_json(
            "ffmpeg",
            "[{\"kind\":\"owned-decoder-fallback\",\"detail\":\"x\"}]",
            None,
        );
        assert!(s.contains("unknown, not absent"));
        // bandwidth + joint + low bitrate
        let discards = "[\
            {\"kind\":\"bitrate\",\"detail\":\"CBR 64 kbps\",\
             \"histogram_kbps\":{\"64\":100}},\
            {\"kind\":\"joint-stereo\",\"joint_frame_share\":0.5,\
             \"ms_frame_share\":0.25,\"intensity_frame_share\":0.0},\
            {\"kind\":\"encoder-bandwidth\",\"bandwidth_p50_hz\":7000,\
             \"bandwidth_p95_hz\":8000,\"nyquist_hz\":22050}]";
        let s = discard_unknowns_json("tinytunes-mp3", discards, None);
        assert!(s.contains("content above ~8000 Hz was discarded"));
        assert!(s.contains("p95 8000 Hz of 22050 Hz Nyquist"));
        assert!(s.contains("50.0% joint-stereo frames, 25.0% mid/side"));
        assert!(s.contains("CBR 64 kbps; at <= 96 kbps"));
        // high bitrate, no joint/bandwidth: no entries
        let s = discard_unknowns_json(
            "tinytunes-mp3",
            "[{\"kind\":\"bitrate\",\"detail\":\"CBR 320 kbps\",\
              \"histogram_kbps\":{\"320\":10}}]",
            None,
        );
        assert_eq!(s, "[]");
    }

    #[test]
    fn fallback_helper_records() {
        let d = fallback_decoded(vec![vec![0.0]], 44100, None);
        assert_eq!(d.decoder, "ffmpeg");
        assert_eq!(d.discards_json, "null");
        let d = fallback_decoded(vec![vec![0.0]], 44100, Some("free format"));
        assert!(d.discards_json.contains("owned-decoder-fallback"));
        assert!(d.report_json.contains("\"fallback_reason\":\"free format\""));
        // fallback discards feed discard_unknowns as unknown
        let s = discard_unknowns_json(d.decoder, &d.discards_json, Some("free format"));
        assert!(s.contains("what the encoder discarded is unknown"));
    }
}
