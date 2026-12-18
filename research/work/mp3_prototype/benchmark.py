"""Judgement measurements: error vs FFmpeg, speed, discards. numpy only for comparison."""
import json, math, os, subprocess, time
import numpy as np
from mp3dec import MP3Decoder, hdr_valid, hdr_frame_bytes, hdr_bitrate_kbps, hdr_hz

TD = os.path.join(os.path.dirname(__file__), "testdata")
os.makedirs(TD, exist_ok=True)
KUN = os.path.expanduser("~/workspace/your_files/kun-full-original.mp3")
WEIGHT_MP4 = os.path.expanduser("~/workspace/user/media_library/video/25/25c059594f8706191175283d7ad0290820c3dc0b383abb723070bf0b72e8d1ca.mp4")


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def make_files():
    files = {}
    # Kun 30s segment (stream copy)
    p = f"{TD}/kun30.mp3"
    run(["ffmpeg","-v","error","-y","-t","30","-i",KUN,"-c","copy",p]); files["kun30_320k"] = p
    # Weight 30s segment encoded 128k from mp4 audio
    p = f"{TD}/weight30_128k.mp3"
    run(["ffmpeg","-v","error","-y","-ss","50","-t","30","-i",WEIGHT_MP4,"-vn","-c:a","libmp3lame","-b:a","128k",p])
    files["weight30_128k"] = p
    # generated from Kun 15s wav source at several bitrates/modes/rates
    src = f"{TD}/src15.wav"
    run(["ffmpeg","-v","error","-y","-ss","60","-t","15","-i",KUN,src])
    for name, args in [
        ("gen64_joint", ["-b:a","64k","-joint_stereo","1"]),
        ("gen128_joint", ["-b:a","128k","-joint_stereo","1"]),
        ("gen320_stereo", ["-b:a","320k","-joint_stereo","0"]),
        ("gen128_mono", ["-b:a","128k","-ac","1"]),
        ("gen128_48k", ["-b:a","128k","-ar","48000"]),
        ("gen96_32k", ["-b:a","96k","-ar","32000"]),
        ("gen_vbr", ["-q:a","4"]),
        ("gen32_joint", ["-b:a","32k"]),
        ("gen_mpeg2_22050", ["-b:a","64k","-ar","22050"]),
        ("gen_mpeg25_11025", ["-b:a","24k","-ar","11025"]),
    ]:
        p = f"{TD}/{name}.mp3"
        run(["ffmpeg","-v","error","-y","-i",src,"-c:a","libmp3lame"]+args+[p])
        files[name] = p
    return files


def align_snr(pcm, ref, ch):
    a = np.asarray(pcm, dtype=np.float64)
    # lag search per-channel on first channel, middle chunk
    am = a[::ch]
    rm = ref[::ch].astype(np.float64)
    start = min(100000, max(0, len(am)//3))
    seg_len = min(50000, len(am)-start-4000)
    seg = am[start:start+seg_len]
    best_lag, best = 0, -1e30
    for lag in range(-4000, 4001):
        s = rm[start+lag:start+lag+seg_len]
        if len(s) < seg_len:
            continue
        v = float(np.dot(seg, s))
        if v > best:
            best, best_lag = v, lag
    # a[i] aligns with ref[i+best_lag] per channel
    L = best_lag * ch
    if L >= 0:
        x, y = a[:len(ref)-L], ref[L:]
    else:
        x, y = a[-L:], ref[:len(a)+L]
    n = min(len(x), len(y)); x, y = x[:n], y[:n].astype(np.float64)
    err = x - y
    snr = 10*math.log10(float((y**2).sum())/float((err**2).sum())) if (err**2).sum() > 0 else 999.0
    return {"lag_samples_per_channel": best_lag, "compared_samples": int(n),
            "max_abs_diff": float(np.abs(err).max()),
            "rms_diff": float(np.sqrt((err**2).mean())), "snr_db": snr}


def measure(name, path):
    ref_path = path + ".ref.f32"
    run(["ffmpeg","-v","error","-y","-i",path,"-f","f32le",ref_path])
    ref = np.fromfile(ref_path, dtype=np.float32)
    data = open(path, "rb").read()
    dec = MP3Decoder()
    t0 = time.perf_counter()
    pcm, hz, ch = dec.decode(data)
    dt = time.perf_counter() - t0
    dur = len(pcm) / ch / hz
    st = dec.stats
    hi = sorted(st.pop("hi_index_hist"))
    def pct(q):
        return hi[min(len(hi)-1, int(q*len(hi)))] if hi else None
    res = {
        "file": os.path.basename(path), "bytes": len(data), "hz": hz, "channels": ch,
        "decoded_seconds": dur, "decode_time_s": dt, "x_realtime": dur/dt,
        "error_vs_ffmpeg": align_snr(pcm, ref, ch),
        "profile_s": {k: st[k] for k in ("time_huffman_s","time_transform_s","time_synth_s")},
        "frames": st["frames"], "skipped_reservoir": st["skipped_frames_reservoir"],
        "bitrates_kbps": st["bitrates"], "modes": st["modes"],
        "joint_share": st["joint_frames"]/max(1, st["frames"]+st["xing_info_frames"]),
        "ms_share": st["ms_frames"]/max(1, st["frames"]),
        "is_share": st["is_frames"]/max(1, st["frames"]),
        "crc_frames": st["crc_frames"], "xing_info_frames": st["xing_info_frames"],
        "block_types": st["block_types"],
        "main_data_begin_mean": st["main_data_begin_sum"]/max(1, st["frames"]),
        "main_data_begin_max": st["main_data_begin_max"],
        "reservoir_bytes_per_frame_mean": st["reservoir_bytes_used_sum"]/max(1, st["frames"]),
        "bandwidth_hz_est": {
            "p50": pct(0.5)/576*hz/2 if hi else None,
            "p95": pct(0.95)/576*hz/2 if hi else None,
            "max": hi[-1]/576*hz/2 if hi else None,
        },
    }
    print(name, json.dumps(res))
    return res


def header_scan(path):
    data = open(path, "rb").read()
    pos = 0
    if data[:3] == b"ID3":
        size = ((data[6]&0x7F)<<21)|((data[7]&0x7F)<<14)|((data[8]&0x7F)<<7)|(data[9]&0x7F)
        pos = 10 + size
    frames = 0; bitrates = {}; modes = {}; hz = set(); id3 = pos
    while pos + 4 <= len(data):
        h = data[pos:pos+4]
        if not hdr_valid(h) or ((h[1]>>1)&3) != 1:
            nxt = data.find(b"\xff", pos+1)
            if nxt < 0: break
            pos = nxt; continue
        fb = hdr_frame_bytes(h)
        if fb <= 0 or pos + fb > len(data): break
        frames += 1
        bitrates[hdr_bitrate_kbps(h)] = bitrates.get(hdr_bitrate_kbps(h), 0) + 1
        modes[(h[3]>>6)&3] = modes.get((h[3]>>6)&3, 0) + 1
        hz.add(hdr_hz(h))
        pos += fb
    return {"bytes": len(data), "id3v2_bytes": id3, "frames": frames,
            "bitrates_kbps": bitrates, "modes": modes, "hz": sorted(hz),
            "trailing_bytes": len(data)-pos}


if __name__ == "__main__":
    files = make_files()
    results = {name: measure(name, path) for name, path in files.items()}
    results["kun_full_header_scan"] = header_scan(KUN)
    out = os.path.expanduser("~/workspace/your_files/tinytunes-mp3-judgement/numbers.json")
    json.dump(results, open(out, "w"), indent=2)
    print("wrote", out)
