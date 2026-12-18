"""Gap 2 prototype: saved partials data file (.ttp).
Encode: per 1s block choose long/short frame (lower error),
store per channel/frame: peak bins + complex values (bin-1..+1)
+ 48 residual band RMS. Decode from file only: partials exact,
residual regenerated shaped noise (seed stored), crossfades,
stored gain. Binary: JSON header line + zlib float32/int16 body.
"""
import json, math, struct, subprocess, sys, zlib
import numpy as np
SR=44100; BANDS=48; SEED=7
CFG={'long':(4096,1024,128),'short':(1024,256,64)}
def decode_stereo(path, start=0, dur=None):
    cmd=['ffmpeg','-v','error','-ss',str(start),'-i',path]
    if dur: cmd+=['-t',str(dur)]
    cmd+=['-ac','2','-ar',str(SR),'-f','f32le','pipe:1']
    raw=subprocess.run(cmd,capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.float32).reshape(-1,2).astype(np.float64)
    return a[:,0],a[:,1]
def band_ids(frame):
    bins=frame//2+1; edges=30*(20000/30)**(np.arange(BANDS+1)/BANDS)
    freq=np.arange(bins)*SR/frame
    return np.clip(np.searchsorted(edges,freq)-1,0,BANDS-1)
def encode_channel(x,frame,hop,topk):
    bins=frame//2+1; win=np.hanning(frame)
    padded=np.concatenate([np.zeros(frame),x,np.zeros(frame)])
    starts=list(range(0,len(padded)-frame+1,hop))
    bids=band_ids(frame); lo=int(40*frame/SR); hi=int(18000*frame/SR)
    frames=[]
    for s in starts:
        spec=np.fft.rfft(padded[s:s+frame]*win); mag=np.abs(spec)
        cand=[b for b in range(max(1,lo),min(bins-1,hi)) if mag[b]>mag[b-1] and mag[b]>=mag[b+1] and mag[b]>0]
        cand.sort(key=lambda b:-mag[b]); peaks=sorted(cand[:topk])
        keep=np.zeros(bins,bool)
        for b in peaks: keep[max(0,b-1):b+2]=True
        power=mag**2; resid=np.zeros(BANDS); cnt=np.zeros(BANDS)
        np.add.at(resid,bids[~keep],power[~keep]); np.add.at(cnt,bids[~keep],1)
        band_rms=np.sqrt(np.divide(resid,cnt,out=np.zeros(BANDS),where=cnt>0))
        vals=np.array([spec[b-1:b+2] for b in peaks],dtype=np.complex128).reshape(-1)
        frames.append((np.array(peaks,dtype=np.int16),vals,band_rms))
    return frames
def decode_channel(frames,n,frame,hop,seed):
    bins=frame//2+1; win=np.hanning(frame); bids=band_ids(frame)
    rng=np.random.default_rng(seed)
    padded_len=n+2*frame; out=np.zeros(padded_len+frame); norm=np.zeros(padded_len+frame)
    starts=list(range(0,padded_len-frame+1,hop))
    for (peaks,vals,band_rms),s in zip(frames,starts):
        keep=np.zeros(bins,bool)
        for b in peaks: keep[max(0,b-1):b+2]=True
        spec=np.zeros(bins,dtype=np.complex128)
        for i,b in enumerate(peaks): spec[b-1:b+2]=vals[3*i:3*i+3]
        noise=(rng.standard_normal(bins)+1j*rng.standard_normal(bins))
        noise[keep]=0
        npow=np.zeros(BANDS); cnt=np.zeros(BANDS)
        np.add.at(npow,bids[~keep],np.abs(noise[~keep])**2); np.add.at(cnt,bids[~keep],1)
        scale=np.zeros(BANDS)
        ok=(cnt>0)&(npow>0); scale[ok]=band_rms[ok]/np.sqrt(npow[ok]/cnt[ok])
        spec[~keep]=noise[~keep]*scale[bids[~keep]]
        seg=np.fft.irfft(spec,frame)
        out[s:s+frame]+=seg*win; norm[s:s+frame]+=win**2
    res=np.divide(out,norm,out=np.zeros_like(out),where=norm>1e-8)
    return res[frame:frame+n]
def encode(left,right):
    n=len(left); blocks=[]
    for idx,start in enumerate(range(0,n,SR)):
        lo=max(0,start-SR//4); hi=min(n,start+SR+SR//4); keep=min(SR,n-start)
        best=None
        for name,(frame,hop,topk) in CFG.items():
            fl=encode_channel(left[lo:hi],frame,hop,topk)
            fr=encode_channel(right[lo:hi],frame,hop,topk)
            rl=decode_channel(fl,hi-lo,frame,hop,SEED+idx)
            rr=decode_channel(fr,hi-lo,frame,hop,SEED+idx+999)
            body=start-lo
            err=np.sum((left[start:start+keep]-rl[body:body+keep])**2)+np.sum((right[start:start+keep]-rr[body:body+keep])**2)
            if best is None or err<best[0]: best=(err,name,lo,hi,fl,fr)
        blocks.append(best[1:])
    return {'n':n,'blocks':blocks}
def decode(data):
    n=data['n']; outl=np.zeros(n); outr=np.zeros(n); weight=np.zeros(n)
    for idx,(name,lo,hi,fl,fr) in enumerate(data['blocks']):
        frame,hop,topk=CFG[name]; start=idx*SR; keep=min(SR,n-start); body=start-lo
        rl=decode_channel(fl,hi-lo,frame,hop,SEED+idx)
        rr=decode_channel(fr,hi-lo,frame,hop,SEED+idx+999)
        w=np.ones(keep); xf=2205
        if start>0: w[:xf]*=0.5-0.5*np.cos(np.pi*np.arange(min(xf,keep))/xf)
        if start+SR<n: w[-xf:]*=0.5+0.5*np.cos(np.pi*np.arange(xf)/xf)
        outl[start:start+keep]+=rl[body:body+keep]*w
        outr[start:start+keep]+=rr[body:body+keep]*w
        weight[start:start+keep]+=w
    return (np.divide(outl,weight,out=np.zeros(n),where=weight>1e-8),
            np.divide(outr,weight,out=np.zeros(n),where=weight>1e-8))
def save(data,path,gain):
    header={'format':'tinytunes-partials','version':1,'sr':SR,'n':data['n'],'seed':SEED,'gain':gain,
            'blocks':[{'frame':name,'lo':lo,'hi':hi,
                       'frames_l':len(fl),'frames_r':len(fr),
                       'peaks_l':[len(f[0]) for f in fl],'peaks_r':[len(f[0]) for f in fr]}
                      for name,lo,hi,fl,fr in data['blocks']]}
    body=bytearray()
    for name,lo,hi,fl,fr in data['blocks']:
        for frames in (fl,fr):
            for peaks,vals,band_rms in frames:
                body+=peaks.astype('<i2').tobytes()
                body+=np.stack([vals.real,vals.imag],axis=1).astype('<f4').tobytes()
                body+=band_rms.astype('<f4').tobytes()
    blob=zlib.compress(bytes(body),6)
    with open(path,'wb') as f:
        f.write((json.dumps(header)+'\n').encode()); f.write(blob)
    return len(blob)
def load(path):
    with open(path,'rb') as f:
        header=json.loads(f.readline()); body=zlib.decompress(f.read())
    off=0; blocks=[]
    for bh in header['blocks']:
        chans=[]
        for side in ('l','r'):
            frames=[]
            for count in bh[f'peaks_{side}']:
                peaks=np.frombuffer(body,dtype='<i2',count=count,offset=off).astype(int); off+=2*count
                vals=np.frombuffer(body,dtype='<f4',count=count*3*2,offset=off).reshape(-1,2); off+=4*count*3*2
                band=np.frombuffer(body,dtype='<f4',count=BANDS,offset=off); off+=4*BANDS
                frames.append((peaks,vals[:,0]+1j*vals[:,1],band.astype(np.float64)))
            chans.append(frames)
        blocks.append((bh['frame'],bh['lo'],bh['hi'],chans[0],chans[1]))
    return header,{'n':header['n'],'blocks':blocks}
def snr(a,b): return 10*np.log10(np.sum(a*a)/np.sum((a-b)**2))
if __name__=='__main__':
    path,start,dur,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
    left,right=decode_stereo(path,start,dur)
    data=encode(left,right)
    rl,rr=decode(data)
    gain=math.sqrt((np.sum(left**2)+np.sum(right**2))/(np.sum(rl**2)+np.sum(rr**2)))
    comp=save(data,out,gain)
    import os; size=os.path.getsize(out)
    header,data2=load(out)
    dl,dr=decode(data2); dl*=header['gain']; dr*=header['gain']
    print(f"blocks {len(data['blocks'])} choices {[b[0] for b in data['blocks']]}")
    print(f"file {size} bytes = {size/dur/1024:.1f} KB/s (compressed body {comp})")
    print(f"SNR from saved file only: L {snr(left,dl):.2f} dB R {snr(right,dr):.2f} dB")
    # write wav for ear check
    inter=np.stack([dl,dr],axis=1).astype(np.float32)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','pipe:0',
                    '-af','volume=1.01,alimiter=limit=0.95',out+'.mp3'],input=inter.tobytes())
