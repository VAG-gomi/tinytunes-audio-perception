import sys, json, time
sys.path.insert(0,'/home/hatch/workspace/tinytunes-audio-perception')
from pathlib import Path
from ministries.naming import _decode_mono, naming_features, name_from_features, NAMING_SR
def timeline(path, window=5.0):
    samples=_decode_mono(Path(path), None)
    out=[]; w=int(window*NAMING_SR)
    for s in range(0,len(samples),w):
        seg=samples[s:s+w]
        if len(seg)<NAMING_SR: break
        r=name_from_features(naming_features(seg))
        out.append({'start':round(s/NAMING_SR,1),'end':round((s+len(seg))/NAMING_SR,1),
                    'name':r['name'],'evidence':r['evidence']})
    return out
if __name__=='__main__':
    t=time.time(); rows=timeline(sys.argv[1], float(sys.argv[2]) if len(sys.argv)>2 else 5)
    for r in rows: print(f"{r['start']:6.1f}-{r['end']:6.1f}  {r['name']}  | {r['evidence']}")
    print('runtime',round(time.time()-t,1),'s')
    json.dump(rows,open(sys.argv[3],'w'),indent=1) if len(sys.argv)>3 else None
