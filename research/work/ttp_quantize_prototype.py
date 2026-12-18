import sys, math, zlib, json
sys.path.insert(0,'/home/hatch/workspace/tinytunes-work')
import numpy as np
from partials_data_prototype import decode_stereo, encode, decode, snr, CFG, BANDS, SEED, SR
# Quantize: per peak: bin delta (varint-ish 1-2B via zlib on int16), log-amp uint8, phase uint8.
# Neighbours: store complex ratio to peak as int8 real/imag scaled.
# Band RMS: log uint8. Frame max amp stored float32 per frame/channel.
def quantize_frames(frames):
    body=bytearray(); qframes=[]
    for peaks,vals,band in frames:
        peak_vals=vals[1::3]; amps=np.abs(peak_vals)
        fmax=amps.max() if len(amps) else 1.0
        body+=np.float32(fmax).tobytes()
        # bins int16
        body+=peaks.astype('<i2').tobytes()
        logamp=np.clip(np.round(255*(np.log10(amps+1e-12)-np.log10(fmax)-(-4))/4),0,255).astype(np.uint8)
        phase=np.clip(np.round((np.angle(peak_vals)+np.pi)/(2*np.pi)*255),0,255).astype(np.uint8)
        body+=logamp.tobytes(); body+=phase.tobytes()
        # neighbour ratios int8
        ratios=[]
        for i in range(len(peaks)):
            for j in (0,2):
                r=vals[3*i+j]/(peak_vals[i]+1e-18)
                ratios.append(np.clip(np.round(r.real*64),-127,127))
                ratios.append(np.clip(np.round(r.imag*64),-127,127))
        body+=np.array(ratios,dtype=np.int8).tobytes()
        bmax=band.max() if len(band) else 1.0
        body+=np.float32(bmax).tobytes()
        blog=np.clip(np.round(255*(np.log10(band+1e-12)-np.log10(bmax+1e-12)-(-4))/4),0,255).astype(np.uint8)
        body+=blog.tobytes()
        # dequantize for SNR
        qamp=fmax*10**((logamp/255*4-4))
        qphase=phase/255*2*np.pi-np.pi
        qpeak=qamp*np.exp(1j*qphase)
        qvals=np.zeros_like(vals)
        ratios=np.array(ratios).reshape(-1,2)/64
        for i in range(len(peaks)):
            qvals[3*i+1]=qpeak[i]
            qvals[3*i]=qpeak[i]*(ratios[2*i,0]+1j*ratios[2*i,1])
            qvals[3*i+2]=qpeak[i]*(ratios[2*i+1,0]+1j*ratios[2*i+1,1])
        qband=bmax*10**((blog/255*4-4))
        qframes.append((peaks,qvals,qband))
    return bytes(body),qframes
def run(path,start,dur,label):
    left,right=decode_stereo(path,start,dur)
    data=encode(left,right)
    rl,rr=decode(data)
    gain=math.sqrt((np.sum(left**2)+np.sum(right**2))/(np.sum(rl**2)+np.sum(rr**2)))
    body=bytearray(); qblocks=[]
    for name,lo,hi,fl,fr in data['blocks']:
        bl,qfl=quantize_frames(fl); br,qfr=quantize_frames(fr)
        body+=bl; body+=br; qblocks.append((name,lo,hi,qfl,qfr))
    comp=zlib.compress(bytes(body),9)
    qdata={'n':data['n'],'blocks':qblocks}
    dl,dr=decode(qdata); dl*=gain; dr*=gain
    print(f"{label}: quantized file ~{len(comp)} bytes = {len(comp)/dur/1024:.1f} KB/s | "
          f"SNR L {snr(left,dl):.2f} R {snr(right,dr):.2f} dB")
    return dl,dr
run('/home/hatch/workspace/user/media_library/video/25/25c059594f8706191175283d7ad0290820c3dc0b383abb723070bf0b72e8d1ca.mp4',50,30,'weight-seg')
run('/home/hatch/workspace/tinytunes-work/gate-tests/gate-fast-rhythm.wav',0,15,'fast')
run('/home/hatch/workspace/your_files/kun-full-original.mp3',120,30,'kun-seg')
