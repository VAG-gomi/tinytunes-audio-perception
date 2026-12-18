import subprocess, sys, json
import numpy as np
SR=44100
def load(path,start=0,dur=None):
    cmd=['ffmpeg','-v','error','-ss',str(start),'-i',path]
    if dur: cmd+=['-t',str(dur)]
    cmd+=['-ac','2','-ar',str(SR),'-f','f32le','pipe:1']
    a=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,dtype=np.float32).reshape(-1,2).astype(np.float64)
    return a[:,0],a[:,1]
def fields(left,right,window=5.0):
    rows=[]; w=int(window*SR)
    for s in range(0,len(left),w):
        l,r=left[s:s+w],right[s:s+w]
        if len(l)<SR: break
        rl,rr=np.sqrt(np.mean(l*l)),np.sqrt(np.mean(r*r))
        corr=np.mean(l*r)/(rl*rr+1e-18)
        balance=(rr-rl)/(rr+rl+1e-18)  # -1 left .. +1 right
        mid,side=(l+r)/2,(l-r)/2
        width=np.mean(side*side)/(np.mean(mid*mid)+np.mean(side*side)+1e-18)
        mono=(l+r)/2; frame=4096; hop=2048; win=np.hanning(frame)
        power=np.zeros(frame//2+1)
        for st in range(0,len(mono)-frame+1,hop):
            power+=np.abs(np.fft.rfft(mono[st:st+frame]*win))**2
        freq=np.arange(len(power))*SR/frame; total=power.sum()
        def share(a,b): return float(power[(freq>=a)&(freq<b)].sum()/total)
        rows.append({'start':round(s/SR,1),'balance':round(float(balance),3),
          'correlation':round(float(corr),3),'width_side_share':round(float(width),3),
          'above_8k':round(share(8000,22050),4),'above_12k':round(share(12000,22050),4),
          'treble_4_8k':round(share(4000,8000),4),
          'centroid_full_hz':round(float((power*freq).sum()/total))})
    return rows
if __name__=='__main__':
    cases=[('weight-full','/home/hatch/workspace/user/media_library/video/25/25c059594f8706191175283d7ad0290820c3dc0b383abb723070bf0b72e8d1ca.mp4',0,None),
           ('kun-seg','/home/hatch/workspace/your_files/kun-full-original.mp3',120,30),
           ('stereo-fixture','/home/hatch/workspace/tinytunes-work/gate-tests/gate-stereo.wav',0,15),
           ('adhan','/home/hatch/workspace/your_files/adhan-preferred.mp3',20,15)]
    out={}
    for name,path,start,dur in cases:
        l,r=load(path,start,dur); rows=fields(l,r); out[name]=rows
        bal=np.median([x['balance'] for x in rows]); cor=np.median([x['correlation'] for x in rows])
        wid=np.median([x['width_side_share'] for x in rows]); a8=np.median([x['above_8k'] for x in rows])
        print(f"{name}: balance {bal:+.3f} corr {cor:.3f} width {wid:.3f} above8k {a8:.4f} windows {len(rows)}")
        for x in rows[:4]: print('  ',x)
    json.dump(out,open('/home/hatch/workspace/your_files/tinytunes-stereo-fields.json','w'),indent=1)
