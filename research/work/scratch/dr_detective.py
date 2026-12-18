import math, struct, wave, sys, statistics
sys.path.insert(0, '/home/hatch/workspace/tinytunes-audio-perception')
from audio_perception import analyze_audio
SR=16000
def write_wav(path, samples):
    with wave.open(path,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', max(-32767,min(32767,int(s*32767)))) for s in samples))
def sine(amp, dur, freq=440.0):
    return [amp*math.sin(2*math.pi*freq*t/SR) for t in range(int(dur*SR))]
def silence(dur): return [0.0]*int(dur*SR)
cases={}
cases['steady_0.35_4s']=sine(0.35,4)
cases['step_quiet_loud_2s+2s']=sine(0.10,2)+sine(0.40,2)  # +12.04 dB step
cases['silence1s_loud3s']=silence(1)+sine(0.40,3)
cases['loud3s_silence1s']=sine(0.40,3)+silence(1)
cases['silence_only_2s']=silence(2)
for name,s in cases.items():
    p=f'/tmp/dr_{name}.wav'; write_wav(p,s)
    r=analyze_audio(p)
    rms=[w['rms_db'] for w in r['timeline']]
    srt=sorted(rms)
    def pct(q): return srt[int(q/100*(len(srt)-1))]
    print(f"{name}: n={len(rms)} cur_peak-minus-mean={r['summary']['dynamic_range_db']} peak={r['summary']['peak_rms_db']} avg={r['summary']['average_rms_db']}")
    print(f"  peak-min={max(rms)-min(rms):.2f} peak-p5={max(rms)-pct(5):.2f} peak-p10={max(rms)-pct(10):.2f} p95-p5={pct(95)-pct(5):.2f} p90-p10={pct(90)-pct(10):.2f} min={min(rms)} p5={pct(5):.2f} p10={pct(10):.2f}")
