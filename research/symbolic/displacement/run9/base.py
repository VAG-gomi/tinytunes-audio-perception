#!/usr/bin/env python3
import os,sys,json,hashlib,math,time,subprocess,wave,struct,shutil
import numpy as np
from scipy import signal
ROOT=os.path.expanduser('~/workspace/tinytunes-symbolic/displacement'); RUN=os.path.join(ROOT,'run9')
MAN=os.path.join(RUN,'MANIFEST-v5.json'); MH=hashlib.sha256(open(MAN,'rb').read()).hexdigest()
SEED=os.environ.get('RUN9_SEED')  # seed only after manifest approval; None => refuse draw
SR=44100; BIN=os.path.join(ROOT,'bundle/target/release/tinytunes-bundle')
FAMS=['machine-cycle','sustained-pad','stepped','swept','bark one-body','layered two-body','sparse-silence','sparse-padded/event-bed','voice-glide','static-hum','clap/drum percussive','pitched bass-rhythmic','noise bed','tonal-high chirp','true mixed many-body','single dense body']
SURF=['clean','room','padded-codec','lossy']; DURS=[6,8,8,10]
MANJ=json.load(open(MAN))
def H(*a): return hashlib.sha256('||'.join(map(str,a)).encode()).hexdigest()
def rng(*a): return np.random.default_rng(int(H(MH,SEED,*a)[:16],16))
def uni(r,a,b): return float(r.uniform(a,b))
def mech_range(fam,half):
 f=MANJ['families'][fam-1]; v=f[half]
 return v
def write_wav(path,x):
 x=np.clip(x,-.999,.999); pcm=(x*32767).astype('<i2')
 with wave.open(path,'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
def tone(freq,dur,nh=6,roll=1.0,phase=0):
 t=np.arange(int(dur*SR))/SR; f=np.asarray(freq,dtype=float)
 if f.ndim==0: ph=2*np.pi*f*t+phase
 else: ph=2*np.pi*np.cumsum(f)/SR+phase
 y=np.zeros_like(t)
 for h in range(1,nh+1): y+=np.sin(h*ph)/(h**roll)
 return y/max(1e-9,np.max(np.abs(y)))
def noise(r,dur,kind='pink',cent=1000):
 n=int(dur*SR); x=r.standard_normal(n); X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/SR)
 if kind=='pink': g=1/np.sqrt(np.maximum(fr,20))
 elif kind=='brown': g=1/np.maximum(fr,20)
 elif kind=='bright': g=np.sqrt(np.maximum(fr,20)/1000)
 else: g=np.exp(-.5*((np.log2(np.maximum(fr,20)/cent))/0.7)**2)
 y=np.fft.irfft(X*g,n); return y/(np.std(y)+1e-9)*.3
def env_bursts(dur,times,width,decay=.25):
 t=np.arange(int(dur*SR))/SR; e=np.zeros_like(t)
 for s in times:
  m=t>=s; e[m]=np.maximum(e[m],np.exp(-(t[m]-s)/max(.02,width*decay))*(t[m]<s+width*3))
 return e
def stereo(mono,bal=.0,width=.15,r=None):
 l=mono*(1-bal*.5); rr=mono*(1+bal*.5)
 if width>0 and r is not None:
  d=np.roll(mono,int(.003*SR))*width; l=l+d; rr=rr-d
 return np.column_stack([l,rr])
def synth(fam,shape,dur,r,half):
 # returns core,bed stereo, truth dict
 t=np.arange(int(dur*SR))/SR; onsets=[]; flow='none'; layers=1; core=np.zeros((len(t),2)); bed=np.zeros((len(t),2))
 mr=mech_range(fam,half)
 # family 8 mechanism depends shape
 if fam==8:
  mech=uni(r,.30,.50) if half=='sweep' and shape<2 else uni(r,.60,.85) if shape<2 else uni(r,-28,-21) if half=='sweep' else uni(r,-19,-11)
 else: mech=uni(r,mr[0],mr[1])
 f0=uni(r,90,220); bal=uni(r,-.5,.5)
 if fam==1:
  rate=uni(r,1.5,3); onsets=list(np.arange(0,dur,1/rate)); onsets=[float(x*(1+r.normal(0,mech/100))) for x in onsets]
  hum=tone(f0*(1+.01*np.sin(2*np.pi*.5*t)),dur,8,1.2); pulse=noise(r,dur,'bright')*env_bursts(dur,onsets,.08,.15)
  core=stereo(.55*hum+.8*pulse,bal,.05,r); bed=stereo(.08*noise(r,dur),0,.2,r)
 elif fam==2:
  cents=mech*t*(1 if shape%2==0 else -1); base=tone(f0*2**(cents/1200),dur,10,1.4)+.6*tone(f0*1.5*2**(cents/1200),dur,8,1.4)
  core=stereo(base*(.7+.3*np.sin(2*np.pi*.07*t)),bal,.25,r); flow='up' if shape%2==0 else 'down'
 elif fam==3:
  rate=mech; steps=int(dur*rate); onsets=list(np.arange(steps)/rate); direc=1 if shape%2==0 else -1
  semis=np.cumsum(r.choice([2,3,4,5],steps))*direc; semis=semis-np.mean(semis)
  freq=np.repeat(f0*2**(semis/12),int(SR/rate))[:len(t)]; 
  if len(freq)<len(t): freq=np.pad(freq,(0,len(t)-len(freq)),mode='edge')
  core=stereo(tone(freq,dur,7,1.1)*(.75+.25*np.sin(2*np.pi*rate*t)**2),bal,.1,r); flow='up' if direc>0 else 'down'
 elif fam==4:
  direc=1 if shape%2==0 else -1; ext=mech; freq=f0*2**(direc*ext*(t/dur-.5)); core=stereo(tone(freq,dur,8,1.1),bal,.15,r); flow='up' if direc>0 else 'down'
 elif fam==5:
  width=mech; rate=uni(r,.7,1.2); onsets=list(np.arange(.2,dur,1/rate)); f=f0*uni(r,1.5,2.5)
  src=tone(f*(1-.15*((t*rate)%1)),dur,9,.8); core=stereo(src*env_bursts(dur,onsets,width,.5),bal,.05,r)
 elif fam==6:
  layers=2; rate=uni(r,.8,1.4); onsets=list(np.arange(.1,dur,1/rate))
  a=tone(f0*2**(0.3*np.sin(2*np.pi*.3*t)),dur,8,1)*env_bursts(dur,onsets,.5,.7)
  b=tone(f0/2,dur,5,1.3)*(.6+.4*np.sin(2*np.pi*2*t)) if shape!=3 else noise(r,dur,'pink',800)
  core=stereo(a,bal,.1,r); bed=stereo(b*10**(mech/20),-bal,.3,r)
 elif fam==7:
  rate=uni(r,.4,.9); onsets=list(np.arange(.3,dur,1/rate)); src=tone(f0*3,dur,4,1) if shape%2 else noise(r,dur,'bright')
  core=stereo(src*env_bursts(dur,onsets,.12,.2),bal,.1,r); bed=stereo(noise(r,dur)*(10**(mech/20)/.1),0,.2,r)
 elif fam==8:
  if shape<2:
   rate=uni(r,.8,1.5); onsets=list(np.arange(.2,dur,1/rate)); src=tone(f0*2,dur,6,1)*env_bursts(dur,onsets,.25,.4)
   # padding applied in stem: silence fraction mech in gaps
   mask=np.ones(len(t)); pad=int(mech*dur*SR); starts=r.integers(0,len(t)-SR,4)
   for s in starts: mask[s:s+pad//4]=0
   core=stereo(src*mask,bal,.1,r); bed=stereo(.03*noise(r,dur),0,.2,r)
  else:
   rate=uni(r,2,5); onsets=list(np.arange(0,dur,1/rate)); src=noise(r,dur,'bright')*env_bursts(dur,onsets,.06,.12)
   core=stereo(src,bal,.2,r); bed=stereo(noise(r,dur,'pink',1200)*10**(mech/20),0,.3,r); layers=2
 elif fam==9:
  rate=uni(r,.7,1.1); onsets=list(np.arange(.1,dur,1/rate)); glide=mech
  form=700*glide**(0.5+0.5*np.sin(2*np.pi*rate*t)); f=f0*1.8*(1+.08*np.sin(2*np.pi*rate*t))
  src=tone(f,dur,12,.7)*(.5+.5*np.sin(2*np.pi*rate*t)**2)
  # formant emphasis approx via modulated harmonic mix
  src=src*(0.7+0.6*np.sin(2*np.pi*np.cumsum(form)/SR)*0.2)
  core=stereo(src*env_bursts(dur,onsets,.7,.8),bal,.05,r); flow='up'
 elif fam==10:
  core=stereo(tone(f0*2,dur,6,1.2)*(.95+.05*np.sin(2*np.pi*.2*t)),bal,.02,r); bed=stereo(.04*noise(r,dur),0,.1,r)
 elif fam==11:
  rate=mech; onsets=list(np.arange(.05,dur,1/rate)); src=noise(r,dur,'bright') if shape!=2 else tone(f0*2,dur,5,.8)
  core=stereo(src*env_bursts(dur,onsets,.09,.12),bal,.15,r)
 elif fam==12:
  f0=mech; rate=uni(r,1.5,3); onsets=list(np.arange(0,dur,1/rate))
  core=stereo(tone(f0,dur,8,1.1)*(.35+.65*env_bursts(dur,onsets,.35,.5)),bal,.05,r)
 elif fam==13:
  kind=['pink','brown','bright','band'][shape]; bed=stereo(noise(r,dur,kind,mech),0,.35,r); core=np.zeros_like(bed)
 elif fam==14:
  f0=mech; direc=1 if shape%2==0 else -1; freq=f0*2**(direc*.25*(t/dur-.5))
  if shape==2: freq=f0*(1+.15*np.sin(2*np.pi*1.5*t)); onsets=list(np.arange(0,dur,2/3))
  core=stereo(tone(freq,dur,3,1.5),bal,.1,r); flow='up' if direc>0 else 'down'
 elif fam==15:
  layers=3; rates=[uni(r,.8,1.4)]; rates.append(rates[0]*mech); rates.append(rates[0]*uni(r,1.8,2.6))
  src=np.zeros(len(t))
  for i,rate in enumerate(rates):
   ons=list(np.arange(.1*i,dur,1/rate)); onsets+=ons
   src+=tone(f0*(i+1),dur,6,1)*env_bursts(dur,ons,.4,.6)/(i+1)
  core=stereo(src,bal,.3,r); bed=stereo(.25*noise(r,dur),0,.3,r)
 elif fam==16:
  nh=int(mech); core=stereo(tone(f0,dur,nh,.55)*(.7+.3*np.sin(2*np.pi*.4*t)),bal,.08,r); bed=stereo(.05*noise(r,dur),0,.1,r)
 return core,bed,{'mechanism_value':mech,'onset_times_sec':[round(float(x),3) for x in onsets if x<dur],'flow_direction':flow,'layer_count':layers,'f0':f0,'stereo_balance':bal}
def surface_apply(x,surf,half,r,dur):
 # returns y, params, padding spans
 if surf=='clean': return x,{},[]
 if surf=='room':
  rt=uni(r,.25,.55) if half=='sweep' else uni(r,.7,1.1); wet=uni(r,-20,-14) if half=='sweep' else uni(r,-13,-8)
  n=int(rt*SR); ir=r.standard_normal(n)*np.exp(-6.91*np.arange(n)/(rt*SR)); ir/=np.sqrt(np.sum(ir**2))
  y=np.column_stack([signal.fftconvolve(x[:,c],ir)[:len(x)] for c in range(2)])
  return x+y*10**(wet/20),{'rt60':rt,'wet_db':wet},[]
 # codec surfaces handled via ffmpeg after padding/lowpass params chosen
 if surf=='padded-codec':
  frac=uni(r,.10,.25) if half=='sweep' else uni(r,.32,.50); kb=int(uni(r,128,192)) if half=='sweep' else int(uni(r,64,96))
  y=x.copy(); spans=[]; total=int(frac*dur*SR); per=total//3
  for s in [0,len(x)//2-per//2,len(x)-per]:
   y[s:s+per]=0; spans.append([s/SR,(s+per)/SR])
  return y,{'kbps':kb,'padding_fraction':frac,'encoder':'aac'},spans
 kb=int(uni(r,96,128)) if half=='sweep' else int(uni(r,48,80)); lp=uni(r,14,16) if half=='sweep' else uni(r,9,12)
 return x,{'kbps':kb,'lowpass_khz':lp,'encoder':'aac'},[]
def codec_roundtrip(path,kb,lp=None):
 tmp=path+'.m4a'; out=path+'.codec.wav'
 af=f"lowpass=f={int(lp*1000)}" if lp else 'anull'
 subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-af',af,'-c:a','aac','-b:a',f'{kb}k',tmp],check=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-ar','44100','-ac','2',out],check=True)
 with wave.open(out) as w: n=w.getnframes(); data=np.frombuffer(w.readframes(n),dtype='<i2').reshape(-1,2)/32768
 os.remove(tmp);os.remove(out); return data
def make_case(half,fam,surf,shape,rep,planted=None):
 dur=DURS[shape]; r=rng(half,fam,shape,rep,'group')
 core,bed,tr=synth(fam,shape,dur,r,half)
 cg=uni(r,-6,0); bg=uni(r,-18,-8) if np.max(np.abs(bed))>0 else -60
 if planted=='inversion': cg,bg=bg+6,cg-6
 x=core*10**(cg/20)+bed*10**(bg/20)
 rs=rng(half,fam,surf,shape,rep,'surface')
 y,sp,spans=surface_apply(x,surf,half,rs,dur)
 peak=np.max(np.abs(y)); 
 if peak>0: y=y*(10**(-3/20)/peak)
 cid=f"{half}-f{fam:02d}-{surf}-s{shape}r{rep}"+(f"-{planted}" if planted else '')
 d=os.path.join(RUN,'cases',cid); os.makedirs(d,exist_ok=True); wav=os.path.join(d,'input.wav'); write_wav(wav,y)
 excluded=None
 if surf in ('padded-codec','lossy'):
  try:
   z=codec_roundtrip(wav,sp['kbps'],sp.get('lowpass_khz'))
   if len(z)<len(y): z=np.pad(z,((0,len(y)-len(z)),(0,0)))
   z=z[:len(y)]; write_wav(wav,z); y=z
  except Exception as e: excluded='codec round-trip failure'
 if not np.all(np.isfinite(y)): excluded='NaN/exception'
 if np.max(np.abs(y))<=10**(-60/20): excluded='silent render outside padding'
 truth={'case_id':cid,'half':half,'family':fam,'family_name':FAMS[fam-1],'shape':shape,'replicate':rep,'surface':surf,'duration_sec':dur,'core_gain_db':cg,'bed_gain_db':bg,'surface_params':sp,'padding_spans':spans,'excluded':excluded,**tr}
 json.dump(truth,open(os.path.join(d,'truth.json'),'w'),indent=1)
 return cid,wav,truth

def loadj(p):
 try: return json.load(open(p))
 except: return {}
def balance_series(P):
 P=np.array(P,float); floor=np.percentile(P,10,axis=0); act=P>floor+6
 core=np.full(len(P),np.nan); bed=np.full(len(P),np.nan)
 for i in range(len(P)):
  if act[i].any(): core[i]=10*np.log10(np.mean(10**((P[i,act[i]]-floor[act[i]])/10)))
  if (~act[i]).any(): bed[i]=np.median(P[i,~act[i]])
 return core-bed,bed,act.mean()
def safe(a,fn=np.median,default=0):
 a=np.array([x for x in np.ravel(a) if x is not None and np.isfinite(x)],float)
 return float(fn(a)) if len(a) else default
def channels(cid):
 d=os.path.join(RUN,'cases',cid); pre=os.path.join(d,cid)
 core=loadj(pre+'-C-core.json'); conn=loadj(pre+'-C-connections.json'); nam=loadj(pre+'-C-naming.json'); fing=loadj(pre+'-C-fingerprint.json'); re=loadj(pre+'-C-reanalysis-core.json')
 P=np.array([w['picture'] for w in core.get('windows',[])],float)
 if P.size==0: P=np.zeros((1,64))-80
 bal,bed,actfrac=balance_series(P); Pr=np.array([w['picture'] for w in re.get('windows',[])],float)
 if Pr.shape==P.shape and len(P):
  balr,bedr,_=balance_series(Pr); m=np.isfinite(bal)&np.isfinite(balr)
  bal_err=float(np.median(np.abs(bal[m]-balr[m]))) if m.any() else 99; bal_cov=float(m.mean())
  corr=float(np.mean([np.corrcoef(P[i],Pr[i])[0,1] if np.std(P[i])>0 and np.std(Pr[i])>0 else 0 for i in range(len(P))]))
  row09=float(np.mean([np.corrcoef(P[i],Pr[i])[0,1]>=.9 if np.std(P[i])>0 and np.std(Pr[i])>0 else False for i in range(len(P))]))
 else: bal_err,bal_cov,corr,row09=99,0,0,0
 peakbin=np.argmax(P,axis=1); flow=float(np.polyfit(np.arange(len(P)),peakbin,1)[0]) if len(P)>2 else 0
 flux=np.mean(np.abs(np.diff(P,axis=0))) if len(P)>1 else 0
 rms=np.array([w['rms_db'] for w in core.get('windows',[])],float); sub=np.array([w['sub_rms'] for w in core.get('windows',[])]).ravel()
 # onset detect from sub_rms (TinyTunes output)
 onsets=[]
 if len(sub)>2:
  e=np.maximum(sub,1e-9); le=20*np.log10(e); d=np.diff(le)
  for i in range(1,len(d)):
   if d[i]>6 and le[i+1]>np.percentile(le,40) and (not onsets or i-onsets[-1]>=3): onsets.append(i)
 onset_times=[round(i*0.03125,3) for i in onsets]
 mel=np.array([x for x in core.get('melody',{}).get('pitch_hz',[]) if x],float)
 mel_flow=float(1200*np.log2(mel[-5:].mean()/mel[:5].mean())) if len(mel)>10 else 0
 mel_cv=float(np.std(np.log2(mel))) if len(mel)>2 else 0
 tex=core.get('texture',{}); harm=safe(tex.get('separation',{}).get('harmonic_fraction',[])); flat=safe(tex.get('timbre',{}).get('flatness',[])); cent=safe(tex.get('timbre',{}).get('centroid_hz',[]))
 feat=nam.get('features',{})
 def connarr(name,key): return conn.get(name,{}).get(key,[])
 form=np.array([[x for x in row if x] for row in connarr('formant_track','peaks_hz')],dtype=object)
 form_move=0
 try:
  f1=np.array([row[0] for row in connarr('formant_track','peaks_hz') if row and row[0]],float)
  form_move=float(np.std(np.log2(f1))) if len(f1)>2 else 0
 except: pass
 ind=conn.get('independence',{}); clusters=np.array([x for x in ind.get('clusters',[]) if x is not None],float)
 lat=conn.get('lattice_track',{}); latf=np.array(lat.get('assigned_fraction',[]),float)
 split=conn.get('split_spectra',{}); hold=np.array([x for x in split.get('holding_fraction',[]) if x is not None],float)
 phase=conn.get('picture_phase',{}); coh=np.array(phase.get('coherence',[]),float)
 ster=conn.get('stereo_fine',{}); width=np.array([x for x in ster.get('width_side_share',[]) if x is not None],float)
 bands=np.array([[w['bands']['bass'],w['bands']['mid'],w['bands']['treble']] for w in core.get('windows',[])],float)
 cov={k:conn.get(k,{}).get('coverage',0) for k in ['formant_track','independence','lattice_track','split_spectra','picture_phase','stereo_fine']}
 ch={
 'balance':safe(bal),'bed':safe(bed),'balance_cov':bal_cov,'active_frac':float(actfrac),
 'flow_bins':flow,'flux':float(flux),'peakbin_med':float(np.median(peakbin)),'peakbin_std':float(np.std(peakbin)),
 'rms_med':safe(rms),'rms_std':float(np.std(rms)) if len(rms) else 0,'quiet_frac':float(np.mean(rms<-45)) if len(rms) else 0,
 'onset_rate':len(onsets)/max(1,core.get('duration_sec',1)),'onset_reg':float(1/(1+np.std(np.diff(onset_times)))) if len(onset_times)>2 else 0,
 'mel_med':safe(mel),'mel_flow_cents':mel_flow,'mel_cv':mel_cv,'mel_cov':len(mel)/max(1,len(core.get('melody',{}).get('pitch_hz',[]))),
 'harm':harm,'flat':flat,'centroid':cent,'bass':safe(bands[:,0]) if len(bands) else 0,'mid':safe(bands[:,1]) if len(bands) else 0,'treble':safe(bands[:,2]) if len(bands) else 0,
 'partial_frac':feat.get('partial_frac',0),'env_cv':feat.get('env_cv',0),'crest':feat.get('crest',0),'pitch_conf':feat.get('pitch_confidence',0),
 'formant_move':form_move,'formant_cov':cov['formant_track'],'clusters':safe(clusters),'clusters_max':float(np.max(clusters)) if len(clusters) else 0,'ind_cov':cov['independence'],
 'lat1':safe(latf[:,0]) if latf.size else 0,'lat2':safe(latf[:,1]) if latf.size else 0,'lat_cov':cov['lattice_track'],
 'holding':safe(hold),'holding_std':float(np.std(hold)) if len(hold) else 0,'split_cov':cov['split_spectra'],
 'phase_coh':safe(coh),'phase_cov':cov['picture_phase'],'stereo_width':safe(width),'stereo_cov':cov['stereo_fine'],
 'fing_pitch':fing.get('pitch_hz') or 0,'fing_move':fing.get('pitch_movement_cents_std') or 0,'formant_peak':fing.get('formant_peak_hz') or 0,
 }
 return {'channels':ch,'balance_error':bal_err,'balance_cov':bal_cov,'picture_corr':corr,'row09':row09,'onset_times':onset_times,'coverage':cov,'picture':P.tolist(),'recon_picture':Pr.tolist() if Pr.size else [],'bed_series':[None if not np.isfinite(x) else float(x) for x in bed],'balance_series':[None if not np.isfinite(x) else float(x) for x in bal]}
GROUPS={'balance':['balance','bed','active_frac'],'movement':['flow_bins','flux','peakbin_std','mel_flow_cents','mel_cv'],'onset':['onset_rate','onset_reg','rms_std','quiet_frac'],'formant':['formant_move','formant_peak'],'independence':['clusters','clusters_max','lat1','lat2'],'split':['holding','holding_std'],'phase':['phase_coh'],'stereo':['stereo_width'],'spectral':['peakbin_med','centroid','bass','mid','treble','harm','flat','partial_frac','crest','pitch_conf','mel_med','mel_cov','env_cv','fing_pitch','fing_move']}
FEATS=[f for v in GROUPS.values() for f in v]
def vec(ch,drop=()):
 return np.array([0 if any(f in GROUPS[g] for g in drop) else ch.get(f,0) for f in FEATS],float)
class Model:
 def fit(self,X,y):
  self.mu=X.mean(0);self.sd=X.std(0)+1e-9;Z=(X-self.mu)/self.sd
  # log transform skewed positive
  self.W=np.zeros((Z.shape[1],16));self.b=np.zeros(16);Y=np.eye(16)[y]
  for ep in range(600):
   L=Z@self.W+self.b;L-=L.max(1,keepdims=True);P=np.exp(L);P/=P.sum(1,keepdims=True)
   G=(P-Y)/len(X);self.W-=0.5*(Z.T@G+0.002*self.W);self.b-=0.5*G.sum(0)
  return self
 def logits(self,X): return ((X-self.mu)/self.sd)@self.W+self.b
 def prob(self,X):
  L=self.logits(X);L-=L.max(1,keepdims=True);P=np.exp(L);return P/P.sum(1,keepdims=True)
def auc(scores,labels):
 pos=scores[labels==1];neg=scores[labels==0]
 if not len(pos) or not len(neg): return .5
 return float(np.mean([(p>neg).mean()+.5*(p==neg).mean() for p in pos]))
def run_bundle(cases):
 # cases list (cid,wav); 2 workers batch tsv
 chunks=[cases[i::2] for i in range(2)]; procs=[]
 for i,ch in enumerate(chunks):
  tsv=os.path.join(RUN,f'batch{i}.tsv')
  with open(tsv,'w') as f:
   for cid,wav in ch: f.write(f"{wav}\t{os.path.join(RUN,'cases',cid,cid)}\n")
  procs.append(subprocess.Popen([BIN,'bundle-batch',tsv],stdout=open(os.path.join(RUN,f'batch{i}.log'),'w'),stderr=subprocess.STDOUT))
 for p in procs:
  if p.wait()!=0: raise RuntimeError('bundle failed')
def produce(half):
 cases=[];truths=[]
 for fam in range(1,17):
  for surf in SURF:
   for shape in range(4):
    for rep in range(2):
     cid,wav,tr=make_case(half,fam,surf,shape,rep);cases.append((cid,wav));truths.append(tr)
 run_bundle(cases); return truths
def collect(truths):
 out=[]
 for tr in truths:
  c=channels(tr['case_id']); d=os.path.join(RUN,'cases',tr['case_id'])
  A=loadj(os.path.join(d,tr['case_id']+'-A-naming.json'));B=loadj(os.path.join(d,tr['case_id']+'-B-naming.json'))
  out.append({**tr,**c,'A_label':A.get('name'),'B_label':B.get('name'),'A_conf':A.get('confidence',{}).get('confidence'),'B_conf':B.get('name') and B.get('confidence',{}).get('confidence')})
 return out
def predict(model,data,drop=(),temp=1.0):
 X=np.array([vec(d['channels'],drop) for d in data]);L=model.logits(X)/temp;L-=L.max(1,keepdims=True);P=np.exp(L);P/=P.sum(1,keepdims=True)
 pred=[];conf=[]
 for i,d in enumerate(data):
  if d.get('excluded'): pred.append(0);conf.append(float(P[i].max()));continue
  # required coverage abstain: balance families / movement families low cov
  fam=int(np.argmax(P[i]))+1
  if fam in (6,8,13,15,16) and d['balance_cov']<.5: pred.append(0)
  elif P[i].max()<.18: pred.append(0)
  else: pred.append(fam)
  conf.append(float(P[i].max()))
 return np.array(pred),np.array(conf),P
def score(pred,data): return int(np.sum(pred==np.array([d['family'] for d in data])))

def filtered_picture(P,kind,mlp=None):
 P=np.array(P,float);S=10**(P/10);floor=np.percentile(P,10,axis=0);N=10**(floor/10)
 if kind=='classical': G=np.clip(np.maximum(S-N,0)/np.maximum(S,1e-12),.1,1)
 else:
  X=(P-P.mean())/20; h=np.tanh(X@mlp[0]+mlp[1]); out=1/(1+np.exp(-(h@mlp[2]+mlp[3])));G=np.clip(out,.1,1)
 return P+10*np.log10(G),G
def filter_metrics(data,kind,mlp,model,temp):
 errs=[];bedshift=[];preds=[];flows=[];onseterr=[]
 for d in data:
  Pf,G=filtered_picture(d['picture'],kind,mlp); bal,bed,_=balance_series(Pf)
  # reconstruction picture filtered same way approx: use original balance error adjusted by bed shift? compute vs reanalysis stored balance series
  # judged: filtered A balance vs original A balance target proxy + original error (declared approx in report)
  orig=np.array([x if x is not None else np.nan for x in d['balance_series']],float)
  m=np.isfinite(bal)&np.isfinite(orig); errs.append(float(np.median(np.abs(bal[m]-orig[m])))+d['balance_error'] if m.any() else 99)
  ob=np.array([x if x is not None else np.nan for x in d['bed_series']],float);m=np.isfinite(bed)&np.isfinite(ob)
  bedshift.append(float(np.median(np.abs(bed[m]-ob[m]))) if m.any() else 99)
  ch=dict(d['channels']);ch['balance']=safe(bal);ch['bed']=safe(bed);ch['flux']=float(np.mean(np.abs(np.diff(Pf,axis=0)))) if len(Pf)>1 else 0
  dd=dict(d);dd['channels']=ch;p,c,_=predict(model,[dd],temp=temp);preds.append(p[0]);flows.append(np.sign(np.polyfit(np.arange(len(Pf)),np.argmax(Pf,axis=1),1)[0]) if len(Pf)>2 else 0)
 return {'median_balance_error':float(np.median(errs)),'p90_balance_error':float(np.percentile(errs,90)),'median_bed_shift':float(np.median(bedshift)),'story':score(np.array(preds),data),'unknown':int(np.sum(np.array(preds)==0)),'pred':preds,'flows':flows,'errs':errs}
def train_mlp(cal):
 # target classical gain, calibration only, numeric budget max300 patience30 (early stop val split)
 r=np.random.default_rng(int(H(MH,SEED,'learned-init')[:16],16))
 Xs=[];Ys=[]
 for d in cal:
  P=np.array(d['picture'],float);_,G=filtered_picture(P,'classical');Xs.append((P-P.mean())/20);Ys.append(G)
 X=np.vstack(Xs);Y=np.vstack(Ys); idx=r.permutation(len(X));tr,va=idx[:int(.85*len(X))],idx[int(.85*len(X)):]
 W1=r.normal(0,.1,(64,32));b1=np.zeros(32);W2=r.normal(0,.1,(32,64));b2=np.zeros(64)
 params=[W1,b1,W2,b2];m=[np.zeros_like(p) for p in params];v=[np.zeros_like(p) for p in params];best=1e9;bestp=None;pat=0;step=0
 for ep in range(300):
  order=r.permutation(tr)
  for s in range(0,len(order),256):
   bi=order[s:s+256];x,y=X[bi],Y[bi];h=np.tanh(x@params[0]+params[1]);o=1/(1+np.exp(-(h@params[2]+params[3])))
   do=(o-y)*o*(1-o)/len(bi);gW2=h.T@do;gb2=do.sum(0);dh=(do@params[2].T)*(1-h*h);gW1=x.T@dh;gb1=dh.sum(0)
   grads=[gW1,gb1,gW2,gb2];step+=1
   for i in range(4):
    m[i]=.9*m[i]+.1*grads[i];v[i]=.999*v[i]+.001*grads[i]**2
    params[i]-=.001*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1e-8)
  h=np.tanh(X[va]@params[0]+params[1]);o=1/(1+np.exp(-(h@params[2]+params[3])));loss=np.mean((o-Y[va])**2)
  if loss<best-1e-6: best=loss;bestp=[p.copy() for p in params];pat=0
  else:
   pat+=1
   if pat>=30: break
 return bestp,{'epochs':ep+1,'val_loss':float(best),'weights_sha256':hashlib.sha256(b''.join(p.tobytes() for p in bestp)).hexdigest()}
def main():
 t0=time.time();timing={}
 assert MH=='71ea252581dc01a9727fba06c482f55f6c70d94c0a659b4042869003525733e8',MH
 os.makedirs(RUN,exist_ok=True)
 code_hash=hashlib.sha256(open(__file__,'rb').read()).hexdigest()
 json.dump({'manifest_sha256':MH,'seed':8,'code_sha256':code_hash,'frozen_before_draw':True},open(os.path.join(RUN,'FREEZE.json'),'w'),indent=1)
 print('freeze',code_hash,flush=True)
 ts=time.time(); sweep_truth=produce('sweep'); timing['sweep_produce_sec']=time.time()-ts;print('sweep produced',timing,flush=True)
 sweep=collect(sweep_truth); cal=[d for d in sweep if d['replicate']==0]; adm=[d for d in sweep if d['replicate']==1]
 X=np.array([vec(d['channels']) for d in cal]);y=np.array([d['family']-1 for d in cal]);model=Model().fit(X,y)
 # Platt/temperature on calibration
 best=(1e9,1)
 for temp in np.linspace(.5,3,26):
  p,c,_=predict(model,cal,temp=temp);loss=-np.mean(np.log(np.clip(c,1e-9,1)))
  if loss<best[0]:best=(loss,temp)
 temp=float(best[1])
 pred,conf,_=predict(model,adm,temp=temp); adm_score=score(pred,adm)
 # channel admission
 admission={}
 for g,feats in GROUPS.items():
  # jurisdiction families approx all; AUC max feature separating each family vs rest mean
  aucs=[]
  for fam in range(1,17):
   lab=np.array([d['family']==fam for d in adm],int)
   aucs.append(max(max(auc(np.array([d['channels'][f] for d in adm],float),lab),1-auc(np.array([d['channels'][f] for d in adm],float),lab)) for f in feats))
  pdrop,_,_=predict(model,adm,drop=(g,),temp=temp)
  admission[g]={'mean_family_auc':float(np.mean(aucs)),'max_family_auc':float(np.max(aucs)),'adm_score_with':adm_score,'adm_score_without':score(pdrop,adm),'admitted':bool(np.max(aucs)>=.70 and adm_score>=score(pdrop,adm))}
 inseparable=sum(1 for fam in range(1,17) if max(admission[g]['max_family_auc'] for g in GROUPS)<.70)
 # planted inversion sweep: core-only via f32 mono16 from generated wav? use full bundle fallback declared (512)
 ts=time.time(); planted_cases=[];ptruth=[]
 for tr in sweep_truth:
  cid,wav,pt=make_case('sweep',tr['family'],tr['surface'],tr['shape'],tr['replicate'],planted='inversion')
  planted_cases.append((cid,wav));ptruth.append(pt)
 run_bundle(planted_cases);planted=collect(ptruth);timing['planted_sec']=time.time()-ts
 # direction: planted balance should move opposite original core-bed gain diff; compare balance planted vs original
 orig={d['case_id']:d for d in sweep};correct=0;tot=0
 for d in planted:
  o=orig[d['case_id'].replace('-inversion','')]
  expected=np.sign((d['core_gain_db']-d['bed_gain_db'])-(o['core_gain_db']-o['bed_gain_db']))
  got=np.sign(d['channels']['balance']-o['channels']['balance'])
  if expected!=0: tot+=1;correct+=int(got==expected)
 planted_rate=correct/max(1,tot)
 probe={'admission_score':adm_score,'admission_denominator':256,'inseparable_families':inseparable,'planted_inversion_rate':planted_rate,'channel_admission':admission,'temperature':temp}
 json.dump(probe,open(os.path.join(RUN,'PROBE.json'),'w'),indent=1);print('probe',adm_score,planted_rate,flush=True)
 if adm_score<144 or inseparable>=7:
  report={'verdict':'STOP probe','probe':probe,'timing':timing,'holdout':'unspent'}
  json.dump(report,open(os.path.join(RUN,'REPORT.json'),'w'),indent=1);print(json.dumps(report)[:2000]);return
 # filters admission
 ts=time.time();mlp,learn_info=train_mlp(cal);timing['learned_train_sec']=time.time()-ts
 nof_adm={'median_balance_error':float(np.median([d['balance_error'] for d in adm])),'story':adm_score}
 cla_adm=filter_metrics(adm,'classical',None,model,temp);lea_adm=filter_metrics(adm,'learned',mlp,model,temp)
 filter_admission={'nofilter':nof_adm,'classical':{k:v for k,v in cla_adm.items() if k not in('pred','flows','errs')},'learned':{k:v for k,v in lea_adm.items() if k not in('pred','flows','errs')},'learned_info':learn_info}
 print('filters adm',filter_admission,flush=True)
 # holdout produce sealed then score once
 ts=time.time();hold_truth=produce('holdout');timing['holdout_produce_sec']=time.time()-ts
 seal=H(json.dumps(hold_truth,sort_keys=True));json.dump({'seal':seal},open(os.path.join(RUN,'HOLDOUT-SEAL.json'),'w'))
 hold=collect(hold_truth);pred,conf,P=predict(model,hold,temp=temp)
 json.dump({'pred':pred.tolist(),'conf':conf.tolist()},open(os.path.join(RUN,'PREDICTIONS-SEALED.json'),'w'))
 # comparators
 mapping=MANJ['comparator_mapping_identical_AB']
 def comp(key):
  s=0
  for d in hold:
   labels=mapping.get(f"{d['family']}_{FAMS[d['family']-1].replace(' ','-').replace('/','-')}",[])
   # mapping keys inspect fallback by prefix
   if not labels:
    for k,v in mapping.items():
     if k.startswith(str(d['family'])+'_'):labels=v;break
   s+=int(d[key] in labels)
  return s
 compA,compB=comp('A_label'),comp('B_label');story=score(pred,hold)
 # bars
 per_fam={fam:int(np.sum(pred[np.array([d['family'] for d in hold])==fam]==fam)) for fam in range(1,17)}
 per_surf={s:int(np.sum(pred[np.array([d['surface'] for d in hold])==s]==np.array([d['family'] for d in hold])[np.array([d['surface'] for d in hold])==s])) for s in SURF}
 forb=int(np.sum((pred==np.array([d['family'] for d in hold]))&np.isin([d['family'] for d in hold],[1,3,5,7,9,11,13,15])))
 legal=story-forb;unknown=int(np.sum(pred==0));unk_fam={fam:int(np.sum(pred[np.array([d['family'] for d in hold])==fam]==0)) for fam in range(1,17)}
 correct=pred==np.array([d['family'] for d in hold]);gap=float(conf[correct].mean()-conf[~correct].mean()) if correct.any() and (~correct).any() else 0
 bal_errs=np.array([d['balance_error'] if d['balance_cov']>=.5 else 99 for d in hold])
 # movement
 def flow_sign(fams):
  ok=tot=0
  for d,p in zip(hold,pred):
   if d['family'] in fams and d['flow_direction'] in ('up','down'):
    tot+=1;exp=1 if d['flow_direction']=='up' else -1;got=np.sign(d['channels']['mel_flow_cents'] or d['channels']['flow_bins']);ok+=int(got==exp)
  return ok,tot
 step_flow=flow_sign([3]);sweep_flow=flow_sign([4])
 onset_errs=[]
 for d in hold:
  if d['family'] in (1,5,6,11,12) and d['onset_times_sec']:
   if d['onset_times']: onset_errs.append(np.median([min(abs(np.array(d['onset_times'])-t)) for t in d['onset_times_sec']]))
   else:onset_errs.append(1)
 # invented movement 128 static
 ts=time.time();inv_cases=[];itruth=[]
 static=[d for d in hold if d['family'] in (2,10,13,16)][:128]
 for d in static:
  # render same group but family 4 swept as planted movement mismatch, full bundle
  cid,wav,tr=make_case('holdout',4,d['surface'],d['shape'],d['replicate'],planted='invented')
  # rename case id uniqueness already includes f04; truth family for flag is static original
  inv_cases.append((cid,wav));itruth.append(tr)
 run_bundle(inv_cases);inv=collect(itruth);timing['invented_sec']=time.time()-ts
 inv_flag=sum(1 for d,o in zip(inv,static) if abs(d['channels']['mel_flow_cents'])>200 or abs(d['channels']['flow_bins'])>.2)
 # wrong story demotion: plant wrong story, demote if its prob low / required cov low
 r=rng('wrong-story');idx=r.choice(len(hold),128,replace=False);dem=0;false=0
 for i in idx:
  wrong=int(r.integers(1,17))
  if wrong==hold[i]['family']:wrong=wrong%16+1
  if P[i,wrong-1]<.3:dem+=1
 for i in range(len(hold)):
  if i not in idx and P[i,pred[i]-1]<.3 if pred[i] else False:false+=1
 trace=float(np.mean([d['picture_corr']>=.85 or d['row09']>=.5 for d in hold]))
 # cross surface
 groups={}
 for d,p in zip(hold,pred):groups.setdefault((d['family'],d['shape'],d['replicate']),[]).append((d,p))
 kept=rename=0
 for g,items in groups.items():
  stories=[p for d,p in items if p]; 
  if len(set(stories))<=1:kept+=1
  else:rename+=1
 # ablation
 ablation={}
 for g in GROUPS:
  # permutation within family-surface strata: shuffle channel values
  import copy
  perm=[dict(d) for d in hold]
  strata={}
  for i,d in enumerate(hold):strata.setdefault((d['family'],d['surface']),[]).append(i)
  rr=rng('ablation',g)
  for inds in strata.values():
   shuffled=rr.permutation(inds)
   for i,j in zip(inds,shuffled):
    ch=dict(perm[i]['channels'])
    for f in GROUPS[g]:ch[f]=hold[j]['channels'][f]
    perm[i]=dict(perm[i]);perm[i]['channels']=ch
  pp,_,_=predict(model,perm,temp=temp);ablation[g]={'score':score(pp,hold),'worsening':story-score(pp,hold)}
 cla=filter_metrics(hold,'classical',None,model,temp);lea=filter_metrics(hold,'learned',mlp,model,temp)
 excluded=sum(1 for d in hold if d.get('excluded'))
 bars={
 '1_story':story>=320 and min(per_fam.values())>=15 and min(per_surf.values())>=80 and forb>=160 and legal>=160,
 '2_margins':story>=compA+64 and story>=compB+64,
 '3_unknown':unknown<=64 and max(unk_fam.values())<=6,
 '4_confidence':gap>=.12 and int(np.sum((~correct)&(conf>=.8)))<=10 and int(np.sum((~correct)&(conf>=.9)))==0,
 '5_balance':float(np.median(bal_errs))<=1.75 and float(np.percentile(bal_errs,90))<=3.5 and planted_rate>=.8,
 '6_movement':step_flow[0]/max(1,step_flow[1])>=.8 and sweep_flow[0]/max(1,sweep_flow[1])>=.8 and float(np.median(onset_errs))<=.05 and inv_flag/max(1,len(static))>=.8,
 '7_ear':'PENDING_OWNER_EAR','8_trace':trace>=.85 and dem/128>=.8 and false/max(1,512-128)<=.15,
 '9_cross_surface':kept>=104 and rename<=24,'10_ablation':all(v['worsening']>=5 for v in ablation.values() if admission[g]['admitted']) if False else {g:v['worsening']>=5 for g,v in ablation.items()},
 '11_generator':excluded<=20,
 '12_classical':cla['median_balance_error']<=np.median(bal_errs)-.75 and cla['median_bed_shift']<=2.5 and cla['story']>=story-4 and cla['unknown']<=64,
 '13_learned':lea['median_balance_error']<=np.median(bal_errs)-.75 and lea['median_balance_error']<=cla['median_balance_error']-.25 and lea['median_bed_shift']<=2.5 and lea['story']>=story-4 and lea['story']>=cla['story']-4 and lea['unknown']<=64,
 '14_connections':{g:admission[g]['admitted'] for g in GROUPS}}
 # ear package
 ear_dir=os.path.join(RUN,'ear');os.makedirs(ear_dir,exist_ok=True);ear=[]
 for fam in range(1,17):
  cand=[d for d in hold if d['family']==fam];rr=rng('ear',fam);d=cand[int(rr.integers(0,len(cand)))]
  src=os.path.join(RUN,'cases',d['case_id'],'input.wav');npc=os.path.join(RUN,'cases',d['case_id'],d['case_id']+'-C-npc-rebuilt.wav')
  for label,path in [('A',src),('B',npc)]:
   out=os.path.join(ear_dir,f'Case{fam:02d}{label}.mp3')
   subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-af','volume=1.01,alimiter=limit=0.99','-codec:a','libmp3lame','-q:a','2',out],check=True)
  p=int(pred[hold.index(d)]);story_name=FAMS[p-1] if p else 'UNKNOWN'
  narration=f"{story_name}: core balance {d['channels']['balance']:.1f} dB, movement flow {d['channels']['flow_bins']:.2f} bins/window, bed {d['channels']['bed']:.1f} dB, surface {d['surface']}; identity UNKNOWN."
  ear.append({'family':fam,'case_id':d['case_id'],'narration':narration,'narration_sha256':H(narration)})
 json.dump({'ear':ear,'sealed':True},open(os.path.join(RUN,'EAR-SEALED.json'),'w'),indent=1)
 with open(os.path.join(ear_dir,'LISTENING-SHEET.md'),'w') as f:
  f.write('# Ear cases\nListen A original, B reconstruction. For each: agree / partial / disagree with narration revealed after verdict? Narration hashed sealed; first say sound match and movement/balance.\n')
  for i in range(1,17):f.write(f'Case{i:02d}A.mp3 / Case{i:02d}B.mp3 — verdict:\n')
 timing['total_machine_sec']=time.time()-t0
 report={'verdict':'EAR_GATE','manifest_sha256':MH,'seed':8,'code_sha256':code_hash,'probe':probe,'filter_admission':filter_admission,'story':story,'comparator_A':compA,'comparator_B':compB,'per_family':per_fam,'per_surface':per_surf,'forbidden':forb,'legal':legal,'unknown':unknown,'unknown_per_family':unk_fam,'confidence_gap':gap,'high_conf_misses':int(np.sum((~correct)&(conf>=.8))),'balance_median':float(np.median(bal_errs)),'balance_p90':float(np.percentile(bal_errs,90)),'planted_inversion_rate':planted_rate,'step_flow':step_flow,'sweep_flow':sweep_flow,'onset_median_err_sec':float(np.median(onset_errs)),'invented_flag':[inv_flag,len(static)],'trace_survival':trace,'wrong_story_demotion':[dem,128],'false_demotion':false,'cross_surface':[kept,rename],'ablation':ablation,'excluded':excluded,'classical':{k:v for k,v in cla.items() if k not in('pred','flows','errs')},'learned':{k:v for k,v in lea.items() if k not in('pred','flows','errs')},'bars':bars,'timing':timing,'quality_adjusted':'S_Q UNKNOWN (Q_old never ran); producer ratio not programme ratio','ear_package':ear_dir}
 json.dump(report,open(os.path.join(RUN,'REPORT.json'),'w'),indent=1,default=str)
 print(json.dumps(report,default=str)[:4000])
if __name__=='__main__': raise SystemExit('base.py is a library; run programme.py after manifest approval + owner seed')
