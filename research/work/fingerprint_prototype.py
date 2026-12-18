import subprocess, json
import numpy as np
SR=44100
def load(path,start=0,dur=15):
    cmd=['ffmpeg','-v','error','-ss',str(start),'-i',path,'-t',str(dur),
         '-ac','1','-ar',str(SR),'-f','f32le','pipe:1']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,dtype=np.float32).astype(np.float64)
def pitch_track(x):
    pitches=[]; pf,ph=4410,11025
    for s in range(0,len(x)-pf,ph):
        seg=x[s:s+pf]; seg=seg-seg.mean()
        if np.sqrt(np.mean(seg**2))<1e-4: continue
        ac=np.correlate(seg,seg,'full')[pf-1:]
        lo,hi=SR//800,SR//60
        lag=lo+np.argmax(ac[lo:hi]); conf=ac[lag]/(ac[0]+1e-18)
        if conf>0.5: pitches.append(SR/lag)
    return np.array(pitches)
def fingerprint(x):
    pitches=pitch_track(x)
    if len(pitches)==0: return {'pitch':None}
    f0=np.median(pitches)
    vibrato=float(np.std(1200*np.log2(pitches/f0)))  # cents std
    frame,hop=8192,4096; win=np.hanning(frame); bins=frame//2+1
    power=np.zeros(bins)
    for s in range(0,len(x)-frame+1,hop):
        power+=np.abs(np.fft.rfft(x[s:s+frame]*win))**2
    freq=np.arange(bins)*SR/frame
    harm=[]
    for k in range(1,11):
        target=k*f0
        if target>16000: harm.append(0.0); continue
        band=(freq>target*0.94)&(freq<target*1.06)
        harm.append(float(np.sqrt(power[band].max())) if band.any() else 0.0)
    harm=np.array(harm); harm=harm/(harm[0]+1e-18)
    odd=np.sum(harm[0::2]**2); even=np.sum(harm[1::2]**2)
    # formant-ish: strongest spectral region 300-3500 excluding f0 neighbourhood
    region=(freq>300)&(freq<3500)
    formant=float(freq[region][np.argmax(power[region])])
    return {'pitch_hz':round(float(f0)),'vibrato_cents_std':round(vibrato,1),
      'harmonics_rel':[round(float(h),3) for h in harm],
      'odd_even_power_ratio':round(float(odd/(even+1e-18)),2),
      'h2_h1':round(float(harm[1]),3),'brightness_h5plus':round(float(np.sum(harm[4:]**2)),3),
      'formant_peak_hz':round(formant)}
cases=[('adhan','/home/hatch/workspace/your_files/adhan-preferred.mp3',20,15),
('solo-voice','/home/hatch/workspace/tinytunes-work/gate-tests/gate-solo-voice.wav',0,15),
('solo-melody','/home/hatch/workspace/tinytunes-work/gate-tests/gate-solo-melody.wav',0,15),
('pad','/home/hatch/workspace/tinytunes-work/gate-tests/gate-beatless-pad.wav',0,15),
('weight-intro','/home/hatch/workspace/user/media_library/video/25/25c059594f8706191175283d7ad0290820c3dc0b383abb723070bf0b72e8d1ca.mp4',0,20),
('kun-seg','/home/hatch/workspace/your_files/kun-full-original.mp3',120,30)]
out={}
for name,path,start,dur in cases:
    fp=fingerprint(load(path,start,dur)); out[name]=fp
    print(name,json.dumps(fp))
json.dump(out,open('/home/hatch/workspace/your_files/tinytunes-fingerprint.json','w'),indent=1)
