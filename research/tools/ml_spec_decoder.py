#!/usr/bin/env python3
"""Independent .ttml decoder written ONLY from docs/ml-format.md.
No TinyTunes imports. Proof: creation without TinyTunes.
Decodes v3 (v2 construction + fixed-8 confidence mask),
v2 (top-16 + neighbour ratios) and v1 (top-32, no neighbour
tensor) by tensor presence.  Files without a mask tensor are
historical: confidence mask-unknown, never all-measured."""
import cmath, json, math, struct, sys
from pathlib import Path

DT = {"F32":("f",4),"F16":("e",2),"I64":("q",8),"I16":("h",2),"I8":("b",1),"U8":("B",1)}
class SpecRefusal(ValueError):
    """Truncated/corrupt .ttml: honest refusal, no traceback (B11)."""
def load(path):
    data=Path(path).read_bytes()
    if len(data)<8: raise SpecRefusal(f"truncated .ttml: {len(data)} byte(s), no header length")
    (hl,)=struct.unpack("<Q",data[:8])
    if hl<=0 or 8+hl>len(data):
        raise SpecRefusal(f"truncated .ttml: header length {hl} exceeds file size {len(data)}")
    try: header=json.loads(data[8:8+hl])
    except (ValueError,UnicodeDecodeError) as e:
        raise SpecRefusal(f"corrupt .ttml header JSON: {e}") from e
    if not isinstance(header,dict) or "__metadata__" not in header:
        raise SpecRefusal("corrupt .ttml: header has no __metadata__")
    base=8+hl; tensors={}
    for name,info in header.items():
        if name=="__metadata__": continue
        if info.get("dtype") not in DT:
            raise SpecRefusal(f"corrupt .ttml: tensor {name} dtype {info.get('dtype')!r} not in spec")
        fmt,size=DT[info["dtype"]]; s,e=info["data_offsets"]
        if s<0 or e<s or base+e>len(data) or (e-s)%size:
            raise SpecRefusal(f"truncated .ttml: tensor {name} offsets [{s},{e}) exceed file size {len(data)}")
        tensors[name]=(info["shape"],list(struct.unpack(f"<{(e-s)//size}{fmt}",data[base+s:base+e])))
    return header["__metadata__"],tensors
def fft(x,invert=False):
    n=len(x)
    if n==1: return x
    even=fft(x[0::2],invert); odd=fft(x[1::2],invert)
    ang=(2j if invert else -2j)*math.pi/n; w=1+0j; out=[0j]*n
    for k in range(n//2):
        t=w*odd[k]; out[k]=even[k]+t; out[k+n//2]=even[k]-t; w*=cmath.exp(ang)
    if invert and n==2048: out=[v/n for v in out]
    return out
def main():
    meta,t=load(sys.argv[1]); sr=int(meta["sample_rate"]); frame=int(meta["frame"])
    hop=int(meta["hop"]); topk=int(meta["top_k"]); bands=int(meta["residual_bands"])
    dur=float(meta["duration_sec"]); n=int(dur*sr)
    shape,bins=t["partial_bin"]; frames=shape[0]
    _,amps=t["partial_amp_q"]; _,phases=t["partial_phase_q"]; _,resid=t["residual_band_q"]
    neigh=t.get("partial_neigh_q",[None,None])[1]
    nscale=float(meta.get("neighbour_scale",64))
    window=[0.5-0.5*math.cos(2*math.pi*i/(frame-1)) for i in range(frame)]; wsum=sum(window)
    edges=[30*(20000/30)**(i/bands) for i in range(bands+1)]
    def band_of(b):
        freq=b*sr/frame; band=0
        while band<bands-1 and freq>=edges[band+1]: band+=1
        return band
    band_count=[0]*bands
    for b in range(frame//2+1): band_count[band_of(b)]+=1
    out=[[0.0]*(n+frame) for _ in range(2)]; norm=[0.0]*(n+frame)
    for ch in range(2):
        state=12345+ch
        for f in range(frames):
            spec=[0j]*frame; keep=set(); base=(f*2+ch)*topk
            peak_val={}
            for k in range(topk):
                b=bins[base+k]
                if b<0: continue
                keep.update((b-1,b,b+1))
                db=-80+amps[base+k]/255*80; amp=10**(db/20)
                phase=phases[base+k]/255*2*math.pi-math.pi
                peak_val[b]=amp*wsum/2*cmath.exp(1j*phase)
            # Neighbour ratios first (k order), peaks overwrite.
            if neigh is not None:
                for k in range(topk):
                    b=bins[base+k]
                    if b<0 or b not in peak_val: continue
                    nb=(base+k)*4
                    for off,idx in ((-1,nb),(1,nb+2)):
                        ratio=complex(neigh[idx]/nscale,neigh[idx+1]/nscale)
                        spec[b+off]=peak_val[b]*ratio
                        spec[frame-(b+off)]=spec[b+off].conjugate()
            for b,val in peak_val.items():
                spec[b]=val; spec[frame-b]=val.conjugate()
            rbase=(f*2+ch)*bands
            for b in range(1,frame//2):
                state=(1103515245*state+12345)%(2**31)
                if b in keep: continue
                band=band_of(b); db=-80+resid[rbase+band]/255*80; rms=10**(db/20)
                mag=rms*math.sqrt(band_count[band])*wsum/2/math.sqrt(frame//2)*2
                spec[b]=mag*cmath.exp(1j*2*math.pi*state/2**31); spec[frame-b]=spec[b].conjugate()
            seg=fft(spec,invert=True); s=f*hop
            for i in range(frame):
                out[ch][s+i]+=seg[i].real*window[i]
                if ch==0: norm[s+i]+=window[i]**2
    inter=[]
    for i in range(n):
        d=norm[i] if norm[i]>0.2 else 1.0
        inter.extend((max(-1,min(1,out[0][i]/d)),max(-1,min(1,out[1][i]/d))))
    pcm=struct.pack(f"<{len(inter)}h",*[int(v*32767) for v in inter])
    hdr=b"RIFF"+struct.pack("<I",36+len(pcm))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,sr,sr*4,4,16)+b"data"+struct.pack("<I",len(pcm))
    Path(sys.argv[2]).write_bytes(hdr+pcm)
    mask=t.get("confidence_unknown_mask")
    mask_state=("present" if mask and mask[0]==[8]
                and all(v in (0.0,1.0) for v in mask[1])
                else meta.get("confidence_mask_state")
                or "unknown-historical-v1")
    print(json.dumps({"decoded_from_spec_only":True,"samples":n,
                      "tensors":sorted(t),"format":meta.get("format"),
                      "confidence_mask_state":mask_state,
                      "historical_v1":mask_state=="unknown-historical-v1"}))
if __name__=="__main__":
    # B11: structured refusal + nonzero exit, never a traceback.
    try:
        if len(sys.argv)!=3:
            raise SpecRefusal("usage: ml_spec_decoder.py INPUT.ttml OUTPUT.wav")
        main()
    except (OSError,ValueError,KeyError,IndexError,struct.error) as e:
        print(json.dumps({"ok":False,"refusal":True,"error":str(e),
                          "error_kind":type(e).__name__}))
        sys.exit(1)
