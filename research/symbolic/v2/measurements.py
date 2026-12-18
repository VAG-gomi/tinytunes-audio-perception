"""Graded atoms v2 incl NEW formant track + independence (L4/L8).
Anchors from manifest; missing/weak measurement -> uncertainty, not zero-fill
beyond measured strength. SPACE = UNKNOWN (mono suite, L9 bounded).
"""
import math, sys
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/tinytunes-audio-perception")
from ministries.measure import naming_features
SR=44100
def ramp(x,lo,hi): return float(max(0.0,min(1.0,(x-lo)/(hi-lo)))) if hi!=lo else 0.0
def corr(a,b):
    if np.std(a)<1e-12 or np.std(b)<1e-12: return 0.0
    return float(np.corrcoef(a,b)[0,1])

def atoms(samples,f=None):
    x=np.asarray(samples,dtype=float); f=f or naming_features(list(x))
    # envelope 10ms
    w=441; n=len(x)//w; env=np.sqrt(np.mean(x[:n*w].reshape(n,w)**2,axis=1)+1e-18)
    env_db=20*np.log10(env+1e-12)
    jumps=np.diff(np.log(env+1e-9))
    # spectral frames
    N=4096; hop=2048; starts=list(range(0,max(0,len(x)-N+1),hop))
    win=np.hanning(N); freqs=np.fft.rfftfreq(N,1/SR)
    band_env={"bass":[],"mid":[],"high":[]}; cents=[]; dom=[]; form_c=[]; flat=[]
    for s in starts:
        mag=np.abs(np.fft.rfft(x[s:s+N]*win)); powr=mag**2
        for name,(lo,hi) in {"bass":(20,250),"mid":(250,2000),"high":(2000,8000)}.items():
            m=(freqs>=lo)&(freqs<hi); band_env[name].append(math.sqrt(float(np.sum(powr[m]))+1e-18))
        m=(freqs>=50)&(freqs<=10000); cents.append(float(np.sum(freqs[m]*powr[m])/(np.sum(powr[m])+1e-18)))
        dom.append(float(freqs[m][np.argmax(mag[m])]))
        fm=(freqs>=300)&(freqs<=3500)
        # formant centroid: sqrt-power weighting emphasises envelope peaks
        form_c.append(float(np.sum(freqs[fm]*np.sqrt(powr[fm]))/(np.sum(np.sqrt(powr[fm]))+1e-18)))
        flat.append(float(np.exp(np.mean(np.log(mag+1e-12)))/(np.mean(mag)+1e-12)))
    be={k:np.array(v) for k,v in band_env.items()}; cents=np.array(cents); dom=np.array(dom); form_c=np.array(form_c)
    band_share={k:float(np.mean(v**2)) for k,v in be.items()}; tot=sum(band_share.values())+1e-18
    band_share={k:v/tot for k,v in band_share.items()}
    frame_rms=np.array([np.sqrt(np.mean(x[s:s+N]**2)) for s in starts]) if starts else np.array([])
    active=frame_rms>10**(-50/20) if len(frame_rms) else np.array([],bool)
    # formant excursion over active frames (p90/p10)
    bass_frac=(be["bass"]**2)/((be["bass"]**2+be["mid"]**2+be["high"]**2)+1e-18) if len(be["bass"]) else np.array([])
    form_active=active&(bass_frac<0.75) if len(bass_frac)==len(active) else active
    if form_active.sum()>=8:
        fc=form_c[form_active]; exc=float(np.percentile(fc,90)/max(np.percentile(fc,10),1))
        dom_a=dom[active]
    elif active.sum()>=8:
        exc=1.0; dom_a=dom[active]
    else: exc=1.0; dom_a=dom
    # phrase structure: groups of env above -40dB separated by gaps
    above=env_db>-40; groups=0; gaps=[]; i=0
    # count transitions
    groups=int(np.sum((~above[:-1])&above[1:])) if len(above)>1 else 0
    quiet_mid=float(np.mean(~above)) if len(above) else 0
    phrase_raw=0.0
    if groups>=3 and 0.03<quiet_mid<0.75:
        phrase_raw=min(1.0,groups/8)*(1-abs(quiet_mid-0.3)/0.7)
    # trajectory: dominant freq path continuity + excursion
    if len(dom_a)>=8:
        steps=np.abs(1200*np.log2(np.maximum(dom_a[1:],1)/np.maximum(dom_a[:-1],1)))
        cont=float(np.mean(steps<120)); excursion=float(np.percentile(1200*np.log2(np.maximum(dom_a,1)),90)-np.percentile(1200*np.log2(np.maximum(dom_a,1)),10))
        moving=float(np.mean((steps>=3)&(steps<150)))
        traj_raw=ramp(moving,0.12,0.45)*ramp(excursion,150,600)
        pitch_jitter_cents=float(np.std(1200*np.log2(np.maximum(dom_a,1)/np.median(dom_a))))
    else: traj_raw=0.0; pitch_jitter_cents=999.0; cont=0.0; excursion=0.0
    # independence: band envelope decorrelation + separate band onsets
    def smooth(v):
        k=5; return np.convolve(v,np.ones(k)/k,mode="same") if len(v)>=k else v
    bes={k:smooth(v) for k,v in be.items()}
    pairs=[("bass","mid"),("bass","high"),("mid","high")]
    corrs=[]; weights=[]
    for a,b in pairs:
        wgt=min(band_share[a],band_share[b])
        if wgt>0.02:
            corrs.append(corr(np.log(bes[a]+1e-9),np.log(bes[b]+1e-9))); weights.append(wgt)
    if corrs:
        coherence=float(np.average([max(0,c) for c in corrs],weights=weights))
        decor=float(1-np.average([abs(c) for c in corrs],weights=weights))
    else: coherence=0.0; decor=0.0
    onset_sets={}
    for k,v in bes.items():
        if band_share[k]<=0.02: onset_sets[k]=set(); continue
        lv=np.log(v+1e-9); j=lv[3:]-lv[:-3]
        onset_sets[k]=set((np.where(j>0.8)[0]+3).tolist())
    all_on=set().union(*onset_sets.values()) if onset_sets else set()
    if all_on:
        separate=sum(1 for o in all_on if sum(o in s or o-1 in s or o+1 in s for s in onset_sets.values())==1)/len(all_on)
    else: separate=0.0
    indep_raw=0.55*decor+0.45*separate
    # cycle stability: dom freq stability + onset regularity, gated by sustain below in grammar
    cycle_raw=max(ramp(60-pitch_jitter_cents,0,55), 0.0)
    if f.get("onset_regularity",0)>0.8 and f.get("onset_rate_per_sec",0)>3:
        cycle_raw=max(cycle_raw,0.75*f["onset_regularity"])
    bed_db=f.get("bed_level_db",-140); quiet=f.get("quiet_fraction",0)
    support=float(np.mean(active)) if len(active) else 0.0
    A={}
    def put(name,strength,sup=None,unc=0.25):
        A[name]={"strength":round(float(max(0,min(1,strength))),4),
                 "support":round(float(support if sup is None else sup),4),
                 "uncertainty":round(float(unc),4)}
    put("pitched_body",ramp(f.get("pitch_presence",0)*f.get("pitch_confidence",0),0.15,0.55))
    # hf tonal pitched body above pitch tracker: partials+centroid
    if (f.get("centroid_hz") or 0)>3500 and f.get("partial_frac",0)>0.7:
        A["pitched_body"]["strength"]=max(A["pitched_body"]["strength"],0.85)
    put("formant_movement",ramp(exc,1.05,1.30),unc=0.35)
    put("phrase_structure",ramp(phrase_raw,0.25,0.60))
    put("breath_noise",ramp(f.get("vt_breath",0),0.2,0.6))
    put("pitch_variability",ramp(f.get("pitch_movement_cents",0),15,80))
    put("syllabic_modulation",ramp(f.get("syllabic_share",0),0.2,0.5))
    put("cycle_stability_high",cycle_raw,unc=0.35)
    sustain_raw=(1-quiet)* (1-ramp(f.get("env_cv",0),0.8,1.8)*0.5)
    put("sustain_excitation",ramp(sustain_raw,0.35,0.75))
    strike_raw=float(np.percentile(jumps,99)) if len(jumps) else 0
    put("strike_excitation",ramp(strike_raw,0.3,1.4))
    put("event_train",ramp(f.get("onset_rate_per_sec",0),0.4,1.5))
    put("discrete_decay",ramp(max(f.get("active_quiet_fraction",0),quiet*0.8),0.25,0.6))
    put("regular_repeater",ramp(f.get("onset_regularity",0),0.45,0.8))
    put("broadband_turbulence",ramp(max(f.get("flatness") or 0,f.get("residual_frac",0)*0.7),0.2,0.45))
    put("bass_body",ramp((f.get("bands") or {}).get("bass",0),0.35,0.65))
    put("hf_body",ramp(f.get("hf_tonal_share",0),0.35,0.65))
    put("continuous_bed",ramp(1-quiet,0.55,0.85))
    room = ramp(bed_db,-62,-52)*(1-ramp(bed_db,-34,-26)) if bed_db>-90 else 0.0
    put("room_tone_bed",room)
    put("digital_padding_bed",ramp(-bed_db,70,90)*ramp(quiet,0.15,0.4))
    bed_mod=float(np.std(env_db[env_db>-60])) if np.sum(env_db>-60)>10 else 0
    event_bed=ramp(bed_db,-48,-30)*ramp(f.get("residual_frac",0),0.15,0.45)*(1-quiet)
    put("event_bed",ramp(event_bed,0.3,0.65))
    put("trajectory_continuity",ramp(traj_raw,0.4,0.8),unc=0.35)
    put("independence_evidence",ramp(indep_raw,0.35,0.65),unc=0.4)
    put("envelope_coherence_single",ramp(coherence,0.55,0.85),unc=0.35)
    raw={"formant_excursion_ratio":round(exc,4),"phrase_raw":round(phrase_raw,4),
         "trajectory_raw":round(traj_raw,4),"dominant_excursion_cents":round(excursion,1),
         "pitch_jitter_cents_dom":round(pitch_jitter_cents,1),
         "independence_raw":round(indep_raw,4),"band_decorrelation":round(decor,4),
         "separate_band_onset_fraction":round(separate,4),"band_coherence":round(coherence,4),"band_share":{k:round(v,4) for k,v in band_share.items()},
         "space":"UNKNOWN"}
    return A,f,raw
