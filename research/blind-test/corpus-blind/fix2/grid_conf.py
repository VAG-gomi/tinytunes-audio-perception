import sys; sys.path.insert(0,'.')
from stage2_sim import *
sets=load_sets()
p=dict(DEFAULT)
def cap_ids(f,win):
    g=lambda k,d=0:f.get(k,d) or 0; caps=[]
    if win=="percussive":
        if g("vt_formant")>.30 and g("syllabic_share")>.50 and g("pitch_presence")>.40: caps.append("C1")
        if (f.get("bands") or {}).get("bass",0)>.70 and (f.get("centroid_hz") or 9999)<200: caps.append("C2")
        if g("active_quiet_fraction",1)<.02 and g("env_cv",9)<.70 and g("quiet_fraction",1)<.02: caps.append("C6")
        if g("pitch_presence")>.70 and g("partial_frac")>.80 and (f.get("bands") or {}).get("bass",0)<.30: caps.append("N2")
    if win=="pad" and g("onset_rate_per_sec")>2: caps.append("C3")
    if win in("voice","voice_range") and g("onset_rate_per_sec")>8: caps.append("C4")
    if win=="bass" and g("partial_frac",1)<.55: caps.append("C5")
    if win=="sparse" and g("onset_regularity")>.60 and g("syllabic_share")>.40: caps.append("N1")
    return caps
data={}
for name,rows in sets.items():
    if name.startswith('_'):continue
    out=[]
    for r in rows:
        nm,conf,win,mg=name_conf(r['features'],p)
        s=scores(r['features'],p); ws=s[win] if win else 0
        out.append(dict(ok=nm in r['expected'],w=ws,m=mg or 0,caps=cap_ids(r['features'],win) if win else [],hard=win is None,conf0=conf))
    data[name]=out
def evalset(out,a,b,c,capv):
    confs=[]
    for o in out:
        if o['hard']: confs.append(o['conf0']); continue
        if o['w']<0.35: confs.append(0.50); continue
        cf=a+b*o['w']+c*o['m']
        if o['m']<0.02: cf=min(cf,0.60)
        for cid in o['caps']: cf=min(cf,capv[cid])
        confs.append(round(max(0.60,min(0.95,cf)),2))
    m=[cf for o,cf in zip(out,confs) if o['ok']]; x=[cf for o,cf in zip(out,confs) if not o['ok']]
    mean=lambda v:sum(v)/len(v) if v else None
    return dict(meanM=mean(m),meanX=mean(x),gap=(mean(m)-mean(x)) if m and x else None,
      high=sum(1 for v in x if v>=0.75),ge75=sum(1 for v in m if v>=0.75),nm=len(m),nx=len(x),
      clamp=sum(1 for v in m if v==0.95)/len(m),floor=sum(1 for v in m if v==0.60)/len(m),maxx=max(x) if x else None)
best=[]
for ai in range(0,12):
 for bi in range(2,17):
  for ci in range(0,19):
    a,b,c=ai*.05,bi*.05,ci*.05
    for capmode in range(5):
        capv=dict(C1=.70,C2=.65,C3=.65,C4=.65,C5=.62,C6=.65,N1=.70,N2=.70)
        if capmode==1: capv={k:.60 for k in capv}
        if capmode==2: capv=dict(C1=.65,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.65,N2=.65)
        if capmode==3: capv=dict(C1=.60,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.60,N2=.65)
        if capmode==4: capv=dict(C1=.65,C2=.62,C3=.62,C4=.62,C5=.60,C6=.62,N1=.65,N2=.65)
        fs=evalset(data['fresh_sweep'],a,b,c,capv); bu=evalset(data['burned'],a,b,c,capv)
        pi=evalset(data['pilot'],a,b,c,capv); ol=evalset(data['old_sweep'],a,b,c,capv)
        viol=[0.0]; det=[]
        def chk(cond,amt,label):
            if not cond: viol[0]+=amt; det.append(label)
        chk(fs['gap']>=0.15,abs(fs['gap']-0.15)*4,'fs gap'); chk(fs['high']==0,fs['high'],'fs high')
        chk(fs['meanM']>=0.70,abs(fs['meanM']-.7)*4,'fs mean'); chk(fs['ge75']*2>=fs['nm'],.5,'fs ge75')
        chk(fs['clamp']<=.5,fs['clamp']-.5,'fs clamp'); chk(fs['floor']<=.25,fs['floor']-.25,'fs floor')
        chk(bu['gap']>=0.15,abs(bu['gap']-0.15)*4,'bu gap'); chk(bu['high']<=1,bu['high'],'bu high')
        chk(bu['meanM']>=0.70,abs(bu['meanM']-.7)*4,'bu mean'); chk(bu['ge75']*2>=bu['nm'],.5,'bu ge75')
        chk(bu['clamp']<=.5,bu['clamp']-.5,'bu clamp'); chk(bu['floor']<=.25,bu['floor']-.25,'bu floor')
        chk(pi['meanM']>=0.65,abs(pi['meanM']-.65)*4,'pi mean')
        chk(ol['gap']>=0.10,abs(ol['gap']-0.10)*4,'ol gap'); chk(ol['high']<=2,ol['high'],'ol high')
        chk(ol['clamp']<=.5,ol['clamp']-.5,'ol clamp'); chk(ol['floor']<=.25,ol['floor']-.25,'ol floor')
        best.append((viol[0],(a,b,c,capmode),fs,bu,pi,ol,det))
best.sort(key=lambda t:t[0])
for viol,par,fs,bu,pi,ol,det in best[:12]:
    print(round(viol,3),par,det)
    for nm,st in (('fs',fs),('bu',bu),('pi',pi),('ol',ol)):
        print(' ',nm,{k:(round(v,3) if isinstance(v,float) else v) for k,v in st.items()})
