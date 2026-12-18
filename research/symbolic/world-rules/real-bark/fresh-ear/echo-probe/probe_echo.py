# Echo excerpt probe implementing PROBE-RULE.md (sha256 b17e5a23...)
# Mechanical only, no listening. First passing chronological window per source.
import json, subprocess, re, hashlib, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import stft

base = pathlib.Path.home()/"workspace/tinytunes-symbolic/world-rules/real-bark"
outdir = base/"fresh-ear/echo-probe"
sources = [
 dict(id="54823", route="FSD50K", uploader="Satoration", licence="CC-BY",
      licence_url="http://creativecommons.org/licenses/by/3.0/",
      title="dog Genij barking in the hall.wav",
      file=base/"acquisition/pool/54823.wav", flag="none"),
 dict(id="183992", route="FSD50K", uploader="qubodup", licence="CC0",
      licence_url="http://creativecommons.org/publicdomain/zero/1.0/",
      title="Supermarket Dog.flac",
      file=base/"acquisition/pool/183992.wav",
      flag="growl tags; owner-discipline speech risk; hedged echo text"),
 dict(id="450180", route="ARCA23K", uploader="kyles", licence="CC0",
      licence_url="http://creativecommons.org/publicdomain/zero/1.0/",
      title="sled dog bark whine distant echo.flac",
      file=base/"fresh-ear/topup/pool/450180.wav", flag="whine in title/description/tags"),
 dict(id="66620", route="ARCA23K", uploader="GaryBard", licence="CC-BY",
      licence_url="http://creativecommons.org/licenses/by/3.0/",
      title="Cowbell_Dog_03_GaryBard.wav",
      file=base/"fresh-ear/topup/pool/66620.wav", flag="cowbell in title"),
]

def loudnorm(path):
    p = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),
                        '-af','loudnorm=print_format=json','-f','null','-'],
                       capture_output=True, text=True)
    m = re.search(r'\{\s*"input_i".*?\}', p.stderr, re.S)
    if not m: return None
    d = json.loads(m.group(0))
    return float(d['input_i']), float(d['input_tp'])

def render_mp3(wav_path, mp3_path, gain_db):
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(wav_path),
                    '-af',f'volume={gain_db:.3f}dB','-codec:a','libmp3lame','-b:a','192k',
                    str(mp3_path)], check=True)

results = []
for s in sources:
    sr, data = wavfile.read(s['file'])
    x = data.astype(np.float64)
    if x.ndim > 1: x = x.mean(axis=1)
    x /= 32768.0
    dur = len(x)/sr
    frame = int(sr*0.010)
    nfr = len(x)//frame
    rms = np.sqrt(np.mean(x[:nfr*frame].reshape(nfr,frame)**2, axis=1) + 1e-12)
    rms_db = 20*np.log10(rms + 1e-12)
    floor = float(np.percentile(rms_db, 20))
    T = max(floor+12.0, -55.0)
    above = rms_db >= T
    # onset candidates: crossing, >=0.5s below before, peak next 0.5s >= floor+18
    cands = []
    for i in range(1, nfr):
        if above[i] and not above[i-1]:
            if i < 50 or above[i-50:i].any(): continue
            if rms_db[i:i+50].max() < floor+18.0: continue
            cands.append(i)
    rej = {}
    chosen = None
    for ci in cands:
        onset = ci*0.010
        start = onset - 0.25
        def fail(reason):
            rej[reason] = rej.get(reason,0)+1
        if start < 0 or start+4.0 > dur:
            fail('window_out_of_file'); continue
        a, b = int(start*sr), int((start+4.0)*sr)
        seg = x[a:b]
        wfr = rms_db[int(start*100):int(start*100)+400]
        active = wfr >= floor+10.0
        act_frac = float(active.mean())
        if not (0.03 <= act_frac <= 0.70):
            fail('active_fraction'); continue
        peak_db = 20*np.log10(np.abs(seg).max()+1e-12)
        if peak_db > -0.5:
            fail('clipping_peak'); continue
        # tonal screen
        f, t, Z = stft(seg, fs=sr, window='hann', nperseg=2048, noverlap=1536)
        mag = np.abs(Z)+1e-12
        flat = np.exp(np.mean(np.log(mag),axis=0))/np.mean(mag,axis=0)
        fr_rms_db = 20*np.log10(np.sqrt(np.mean(seg[: (len(seg)//512)*512].reshape(-1,512)**2,axis=1))+1e-12)
        m = min(len(flat), len(fr_rms_db))
        flat, fr_rms_db = flat[:m], fr_rms_db[:m]
        act = fr_rms_db >= floor+10.0
        tonal_frac = float(((flat < 0.05) & act).sum()/max(act.sum(),1))
        if tonal_frac > 0.25:
            fail('tonal_sustained'); continue
        # cluster screen
        wabove = wfr >= T
        clusters = 0
        for i in range(1, len(wabove)):
            if wabove[i] and not wabove[i-1] and (i < 40 or not wabove[i-40:i].any()):
                clusters += 1
        if wabove[0]: clusters += 1
        if clusters > 6:
            fail('cluster_count'); continue
        # low-frequency screen
        spec = np.abs(np.fft.rfft(seg*np.hanning(len(seg))))**2
        freqs = np.fft.rfftfreq(len(seg), 1/sr)
        lf_frac = float(spec[freqs < 100].sum()/spec.sum())
        if lf_frac > 0.40:
            fail('low_frequency'); continue
        # loudness feasibility on WAV excerpt
        wav_path = outdir/f"echo-{s['id']}-excerpt.wav"
        wavfile.write(wav_path, sr, (np.clip(seg,-1,1)*32767).astype(np.int16))
        meas = loudnorm(wav_path)
        if meas is None:
            fail('loudnorm_measure'); continue
        i_lufs, tp = meas
        gain = -16.0 - i_lufs
        achieved_at_cap = i_lufs + min(gain, -1.0-tp)
        if abs(gain) > 18 or achieved_at_cap < -17.0:
            fail('loudness_feasibility'); continue
        # delivered MP3, <=3 gain iterations
        mp3_path = outdir/f"echo-{s['id']}-excerpt.mp3"
        g = min(gain, -1.1-tp)
        final = None
        for it in range(3):
            render_mp3(wav_path, mp3_path, g)
            mm = loudnorm(mp3_path)
            if mm is None: break
            final = (mm[0], mm[1], g, it+1)
            if -17.0 <= mm[0] <= -15.0 and mm[1] <= -1.0:
                break
            step = -16.0 - mm[0]
            g = g + step
            if mm[1] + step > -1.1:
                g = g - (mm[1]+step+1.1)
        if final is None or not (-17.0 <= final[0] <= -15.0 and final[1] <= -1.0):
            fail('mp3_loudness'); continue
        chosen = dict(start_s=round(start,3), end_s=round(start+4.0,3),
                      onset_s=round(onset,3), active_fraction=round(act_frac,3),
                      peak_dbfs=round(float(peak_db),2),
                      tonal_fraction_of_active=round(tonal_frac,3),
                      clusters=int(clusters), lf_fraction=round(lf_frac,3),
                      wav_lufs=i_lufs, wav_true_peak=tp,
                      mp3_lufs=final[0], mp3_true_peak=final[1],
                      gain_db=round(final[2],3), gain_iterations=final[3],
                      excerpt_wav=str(wav_path), excerpt_mp3=str(mp3_path),
                      excerpt_mp3_sha256=hashlib.sha256(mp3_path.read_bytes()).hexdigest())
        break
    r = dict(id=s['id'], route=s['route'], uploader=s['uploader'], licence=s['licence'],
             licence_url=s['licence_url'], title=s['title'], second_event_flag=s['flag'],
             source_duration_s=round(dur,3), noise_floor_dbfs=round(floor,2),
             onset_threshold_dbfs=round(T,2), onset_candidates=len(cands),
             rejections=rej, verdict='PASS' if chosen else 'FAIL', chosen=chosen)
    results.append(r)
    print(s['id'], r['verdict'], 'cands', len(cands), 'rej', rej,
          chosen if chosen else '')

out = dict(rule_sha256="b17e5a23b9cf645eba2b53c82080d0b0e79197772289a757efccb255f32769a4",
           yield_pass=sum(r['verdict']=='PASS' for r in results), results=results)
(outdir/"probe-results.json").write_text(json.dumps(out, indent=2))
print("YIELD", out['yield_pass'])
