"""Fresh-scene generator, symbolic v2 stage 1 (sweep only called by runner).
Recipes follow GENERATOR-SPEC.md; mechanism value drawn from manifest half
range, secondary parameters from spec ranges, seed derivation per manifest.
"""
import hashlib, math, struct
import numpy as np
SR=44100
MANIFEST_SHA="8c174acb5e14d6a8e95829ab1c60d7795890ae69dae3196d7906d484ed2553ca"

def rng_for(family,half,slot,draw_index=0,owner_seed=21):
    h=hashlib.sha256(f"{MANIFEST_SHA}||{owner_seed}||{family}||{half}||{slot}||{draw_index}".encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8],"little"))

def t_axis(dur): return np.arange(int(dur*SR))/SR
def norm_peak(x,db=-6.0):
    p=np.max(np.abs(x)) if len(x) else 0
    return x*(10**(db/20)/p) if p>0 else x
def env_phrase(t,rng,phrase=(0.8,2.0),gap=(0.25,0.6),attack=0.03):
    e=np.zeros_like(t); pos=rng.uniform(0,0.2)
    while pos<t[-1]:
        L=rng.uniform(*phrase); a=int(pos*SR); b=min(len(t),int((pos+L)*SR))
        if b>a:
            seg=np.ones(b-a); na=min(int(attack*SR),(b-a)//2)
            if na>0:
                seg[:na]=np.linspace(0,1,na); seg[-na:]=np.linspace(1,0,na)
            e[a:b]=np.maximum(e[a:b],seg)
        pos+=L+rng.uniform(*gap)
    return e
def harmonic(t,f0,formant=None,formant_exc=1.0,nh=12,breath=0.0,rng=None,phase_mod=None):
    """Harmonic body; formant emphasis centre moves by excursion ratio."""
    if np.isscalar(f0): f0=np.full_like(t,float(f0))
    phase=2*np.pi*np.cumsum(f0)/SR
    if phase_mod is not None: phase=phase+phase_mod
    x=np.zeros_like(t)
    if formant:
        # smooth triangular excursion over phrases (period ~2.4s)
        tri=1-np.abs(2*((t/2.4)%1)-1)
        fc=formant*(formant_exc**(tri-0.5))
    for k in range(1,nh+1):
        amp=1.0/k
        if formant:
            amp=amp*(0.25+2.2*np.exp(-0.5*(np.log2(k*f0/fc)/0.45)**2))
        x+=amp*np.sin(k*phase+rng.uniform(0,0.2) if rng is not None else k*phase)
    if breath and rng is not None:
        noise=rng.standard_normal(len(t))
        # crude lowpass
        noise=np.convolve(noise,np.ones(24)/24,mode="same")*5
        x=x+breath*noise*(0.5+0.5*np.sin(2*np.pi*0.7*t))
    return x
def filtered_noise(t,rng,centroid=1200,width=1.2):
    n=rng.standard_normal(len(t)); X=np.fft.rfft(n); f=np.fft.rfftfreq(len(t),1/SR)
    g=np.exp(-0.5*(np.log2(np.maximum(f,20)/centroid)/width)**2); g[f<20]=0
    x=np.fft.irfft(X*g,len(t)); return x/(np.std(x)+1e-12)
def bursts(t,rng,dur_b,gap=(0.4,1.2),make=None):
    x=np.zeros_like(t); pos=rng.uniform(0.05,0.3)
    while pos<t[-1]-0.1:
        L=dur_b if np.isscalar(dur_b) else rng.uniform(*dur_b)
        a=int(pos*SR); b=min(len(t),int((pos+L)*SR)); seg_t=t[a:b]-pos
        seg=make(seg_t,pos)
        e=np.ones(b-a); na=min(int(0.015*SR),(b-a)//3)
        if na>0: e[:na]=np.linspace(0,1,na); e[-na:]=np.linspace(1,0,na)**1.5
        x[a:b]+=seg*e; pos+=L+rng.uniform(*gap)
    return x
def hits(t,rng,rate,decay=0.18,f0=None,jitter=0.0):
    x=np.zeros_like(t); pos=rng.uniform(0,0.2); interval=1.0/rate
    while pos<t[-1]-0.05:
        a=int(pos*SR); L=min(len(t)-a,int(decay*4*SR)); seg_t=np.arange(L)/SR
        if f0:
            f=f0*rng.uniform(0.97,1.03)
            seg=np.sin(2*np.pi*f*seg_t)+0.5*np.sin(4*np.pi*f*seg_t)+0.25*np.sin(6*np.pi*f*seg_t)
        else:
            seg=rng.standard_normal(L); seg=np.convolve(seg,np.ones(8)/8,mode="same")*3
        x[a:a+L]+=seg*np.exp(-seg_t/decay)*rng.uniform(0.8,1.0)
        pos+=interval*(1+rng.normal(0,jitter))
    return x
def room_tone(t,rng,db):
    x=filtered_noise(t,rng,500,1.6); return x*(10**(db/20))/(np.sqrt(np.mean(x*x))+1e-12)*0.7

def synth(fam,slot,dur,mech,rng):
    t=t_axis(dur); shape=fam["shapes"][slot]; idx=fam["index"]
    if idx==1:
        f0=rng.uniform(320,650)
        x=bursts(t,rng,mech,gap=(0.4,1.2),make=lambda st,p,f0=f0: harmonic(st,f0*(1-0.15*st/max(mech,0.01)) if shape=="descending_bursts" else f0,formant=1100,formant_exc=1.05,breath=0.18 if shape!="single_burst_train" else 0.08,rng=rng))
        if shape=="double_burst": x=x+0.6*np.roll(x,int(0.22*SR))
        x=norm_peak(x)+room_tone(t,rng,-52)
    elif idx==2:
        f0=rng.uniform(110,260); e=env_phrase(t,rng,(0.8,1.8),(0.3,0.8))
        voice=harmonic(t,f0*(1+0.04*np.sin(2*np.pi*0.5*t)),formant=900,formant_exc=rng.uniform(1.3,1.6),breath=0.12,rng=rng)*e
        if shape=="voice_over_machine": bed=harmonic(t,rng.uniform(70,110),nh=8)
        elif shape=="voice_over_bass_machine": bed=harmonic(t,rng.uniform(55,85),nh=6)*(0.7+0.3*np.sin(2*np.pi*2*t))
        elif shape=="voice_over_rain_bed": bed=filtered_noise(t,rng,1800,1.4)*(0.8+0.2*np.sin(2*np.pi*0.23*t))
        else: bed=filtered_noise(t,rng,900,1.5)
        bed=bed/(np.sqrt(np.mean(bed**2))+1e-12)* (10**(mech/20))*0.5
        x=norm_peak(voice)+bed
    elif idx==3:
        f0=rng.uniform(90,180)
        # jitter: smoothed random walk in cents with std=mech
        w=np.convolve(rng.standard_normal(len(t)),np.ones(4410)/4410,mode="same"); w=w/(np.std(w)+1e-12)
        f=f0*2**(mech*w/1200)
        x=harmonic(t,f,formant=700,formant_exc=1.0,nh=10,rng=rng)
        if shape=="hum_with_cycle_pulse": x=x*(0.75+0.25*np.sign(np.sin(2*np.pi*f0*t)))
        if shape=="motor_hum_slow": x=x*(0.8+0.2*np.sin(2*np.pi*3*t))
        x=norm_peak(x)
    elif idx==4:
        f0=rng.uniform(100,300); e=env_phrase(t,rng,(0.8,2.0),(0.25,0.6))
        glide=1+ (0.08*np.sin(2*np.pi*0.4*t) if shape=="pitch_glide_phrase" else 0.03*np.sin(2*np.pi*0.6*t))
        x=harmonic(t,f0*glide,formant=950,formant_exc=mech,breath=0.16 if shape=="breathy_phrase" else 0.08,rng=rng)
        if shape=="syllabic_phrases": x=x*(0.65+0.35*np.sin(2*np.pi*4*t))
        x=norm_peak(x*e)+room_tone(t,rng,-54)
    elif idx==5:
        # padding fraction: event duty = 1-mech approx via sparse bursts
        gap_mean=max(0.15, mech/(1-mech)*0.25)
        if shape=="padded_clicks": make=lambda st,p: np.exp(-st/0.01)*np.sin(2*np.pi*1800*st)
        elif shape=="padded_tone_bursts": make=lambda st,p: harmonic(st,rng.uniform(500,900),nh=4)
        elif shape=="padded_noise_pops": make=lambda st,p: rng.standard_normal(len(st))*np.exp(-st/0.05)
        else: make=lambda st,p: harmonic(st,rng.uniform(70,120),nh=5)*np.exp(-st/0.12)
        x=bursts(t,rng,0.25,gap=(gap_mean*0.7,gap_mean*1.3),make=make); x=norm_peak(x)
        # exact digital silence between events already (zeros)
    elif idx==6:
        if shape=="sparse_clicks_room": make=lambda st,p: np.exp(-st/0.01)*np.sin(2*np.pi*1600*st)
        elif shape=="sparse_tones_room": make=lambda st,p: harmonic(st,rng.uniform(450,800),nh=4)
        elif shape=="sparse_pops_room": make=lambda st,p: rng.standard_normal(len(st))*np.exp(-st/0.05)
        else: make=lambda st,p: harmonic(st,rng.uniform(80,130),nh=5)*np.exp(-st/0.12)
        x=bursts(t,rng,0.25,gap=(0.8,1.8),make=make); x=norm_peak(x)+room_tone(t,rng,mech)
    elif idx==7:
        cent={"rain_bed_drops":2000,"frying_bed_pops":2600,"traffic_bed_hits":350,"wind_bed_gusts":600}[shape]
        bed=filtered_noise(t,rng,cent,1.3)*(0.85+0.15*np.sin(2*np.pi*rng.uniform(0.1,0.4)*t))
        bed=bed/(np.sqrt(np.mean(bed**2))+1e-12)*(10**(mech/20))*0.5
        ev=hits(t,rng,rng.uniform(0.7,1.6),decay=0.1,f0=rng.uniform(300,700) if shape!="frying_bed_pops" else None)
        x=norm_peak(ev)+bed
    elif idx==8:
        centre=rng.uniform(900,2400); period=rng.uniform(1.5,4.0)
        tri=1-np.abs(2*((t/period)%1)-1)
        if shape=="down_chirp": tri=1-tri
        f=centre*2**(mech*(tri-0.5))
        x=harmonic(t,f,nh=5,rng=rng)*(0.85+0.15*np.sin(2*np.pi*0.2*t))
        if shape=="chirp_train_smooth": x=x*env_phrase(t,rng,(1.2,2.0),(0.3,0.6),attack=0.2)
        x=norm_peak(x)+room_tone(t,rng,-55)
    elif idx==9:
        f0=rng.uniform(150,400) if shape in("pitched_hits","drum_like_train") else None
        if shape=="drum_like_train": f0=rng.uniform(90,160)
        x=hits(t,rng,mech,decay=rng.uniform(0.08,0.35),f0=f0,jitter=0.03)
        x=norm_peak(x)+room_tone(t,rng,-54)
    elif idx==10:
        base=rng.uniform(200,600); step_c=rng.uniform(100,400)*( -1 if shape=="stepped_tone_down" else 1)
        steps=np.floor(t*mech); f=base*2**((steps%8)*step_c/1200)
        x=harmonic(t,f,nh=6 if shape=="stepped_harmonics" else 4,rng=rng)
        frac=(t*mech)%1; x=x*np.exp(-frac/mech/0.12)
        if shape=="stepped_bass_tone": x=harmonic(t,base/3*2**((steps%8)*step_c/1200),nh=6,rng=rng)*np.exp(-frac/mech/0.15)
        x=norm_peak(x)+room_tone(t,rng,-54)
    elif idx==11:
        base=rng.uniform(8,30); body=rng.uniform(60,160)
        # pulse train with cycle jitter mech %
        x=np.zeros_like(t); pos=0.0
        while pos<t[-1]:
            a=int(pos*SR); L=min(len(t)-a,int(0.09*SR)); st=np.arange(L)/SR
            x[a:a+L]+=harmonic(st,body,nh=7,rng=rng)*np.exp(-st/0.035)
            pos+= (1/base)*(1+rng.normal(0,mech/100))
        x=norm_peak(x)+0.25*norm_peak(harmonic(t,body,nh=6,rng=rng),-18)
    elif idx==12:
        f0=rng.uniform(110,330); f=f0*2**(mech*t/1200/ max(dur,1)*2)
        x=harmonic(t,f,formant=800,formant_exc=1.0,nh=10,rng=rng)
        if shape=="pad_chord_drift": x=x+0.6*harmonic(t,f*1.5,nh=8,rng=rng)
        x=x*(0.75+0.25*np.sin(2*np.pi*0.07*t)); x=norm_peak(x)
    elif idx==13:
        rate=rng.uniform(1,4)
        x=hits(t,rng,rate,decay=0.22,f0=mech,jitter=0.02)+0.35*harmonic(t,mech,nh=6,rng=rng)
        x=norm_peak(x)+room_tone(t,rng,-54)
    elif idx==14:
        r1=rng.uniform(1.2,2.2); r2=r1*mech
        f1=rng.uniform(140,260); f2=f1*rng.uniform(1.4,2.0)
        a=hits(t,rng,r1,decay=0.3,f0=f1,jitter=0.08)
        if shape=="voice_plus_pad":
            b=harmonic(t,f2,formant=1000,formant_exc=1.2,nh=8,rng=rng)*env_phrase(t,rng,(1.5,2.5),(0.4,0.9))
        elif shape=="pitched_plus_machine_tone":
            b=harmonic(t,f2,nh=8,rng=rng)*(0.8+0.2*np.sin(2*np.pi*r2*t))
        else:
            b=hits(t,rng,r2,decay=0.28,f0=f2,jitter=0.08)
        x=norm_peak(a+0.85*b)+room_tone(t,rng,-55)
    elif idx==15:
        x=filtered_noise(t,rng,mech,1.5 if shape!="bandpassed_bed" else 0.7)
        x=x*(1+0.08*np.sin(2*np.pi*0.15*t)); x=norm_peak(x,-12)
    elif idx==16:
        if shape in("hf_tone","hf_sweep_tone"):
            f=mech*(1+ (0.06*np.sin(2*np.pi*0.3*t) if shape=="hf_sweep_tone" else 0))
            x=np.sin(2*np.pi*np.cumsum(f)/SR)+0.3*np.sin(4*np.pi*np.cumsum(f)/SR)
        else:
            x=filtered_noise(t,rng,mech,0.45)
        x=norm_peak(x,-10)
    else: raise ValueError(idx)
    return np.asarray(x,dtype=np.float64)

def write_wav_float(path,x):
    data=x.astype("<f4").tobytes()
    hdr=b"RIFF"+struct.pack("<I",36+len(data))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,3,1,SR,SR*4,4,32)+b"data"+struct.pack("<I",len(data))
    with open(path,"wb") as fh: fh.write(hdr+data)
