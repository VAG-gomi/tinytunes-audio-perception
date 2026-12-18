import sys; sys.path.insert(0,'.')
exec(open('grid_conf.py').read().split('best=[]')[0])
def evalr(out,a,b,wl,wh,c,mh,capv):
    confs=[]
    for o in out:
        if o['hard']: confs.append(o['conf0']); continue
        if o['w']<0.35: confs.append(0.50); continue
        cf=a+b*ramp(o['w'],wl,wh)+c*ramp(o['m'],0,mh)
        if o['m']<0.02: cf=min(cf,0.60)
        for cid in o['caps']: cf=min(cf,capv[cid])
        confs.append(round(max(0.60,min(0.95,cf)),2))
    m=[cf for o,cf in zip(out,confs) if o['ok']]; x=[cf for o,cf in zip(out,confs) if not o['ok']]
    mean=lambda v:sum(v)/len(v) if v else None
    return dict(meanM=mean(m),meanX=mean(x),gap=(mean(m)-mean(x)) if m and x else None,
      high=sum(1 for v in x if v>=0.75),ge75=sum(1 for v in m if v>=0.75),nm=len(m),nx=len(x),
      clamp=sum(1 for v in m if v==0.95)/len(m),floor=sum(1 for v in m if v==0.60)/len(m),maxx=max(x) if x else None)
capmodes=[dict(C1=.65,C2=.62,C3=.62,C4=.62,C5=.60,C6=.62,N1=.65,N2=.65),
          dict(C1=.60,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.60,N2=.60),
          dict(C1=.62,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.62,N2=.62),
          dict(C1=.65,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.65,N2=.65)]
best=[]
for ai in range(42,61,2):
 for b in (0.10,0.15,0.20):
  for wl,wh in [(0.35,0.75)]:
   for ci in range(25,48,2):
    for mh in (0.18,0.20,0.22,0.25,0.28,0.30,0.35):
     a,c=ai/100,ci/100
     if a+b+c>0.97: continue
     for capmode,capv in enumerate(capmodes):
        fs=evalr(data['fresh_sweep'],a,b,wl,wh,c,mh,capv); bu=evalr(data['burned'],a,b,wl,wh,c,mh,capv)
        pi=evalr(data['pilot'],a,b,wl,wh,c,mh,capv); ol=evalr(data['old_sweep'],a,b,wl,wh,c,mh,capv)
        viol=[0.0]; det=[]
        def chk(cond,amt,label):
            if not cond: viol[0]+=amt; det.append(label)
        chk(fs['gap']>=0.17,abs(fs['gap']-0.17)*4,'fs gap'); chk(fs['high']==0,fs['high'],'fs high')
        chk(fs['meanM']>=0.72,abs(fs['meanM']-.72)*4,'fs mean'); chk(fs['ge75']*2>=fs['nm'],.5,'fs ge75')
        chk(fs['clamp']<=.4,fs['clamp']-.4,'fs clamp'); chk(fs['floor']<=.2,fs['floor']-.2,'fs floor')
        chk(bu['gap']>=0.15,abs(bu['gap']-0.15)*4,'bu gap'); chk(bu['high']<=1,bu['high'],'bu high')
        chk(bu['meanM']>=0.70,abs(bu['meanM']-.7)*4,'bu mean'); chk(bu['ge75']*2>=bu['nm'],.5,'bu ge75')
        chk(bu['clamp']<=.5,bu['clamp']-.5,'bu clamp'); chk(bu['floor']<=.25,bu['floor']-.25,'bu floor')
        chk(pi['meanM']>=0.68,abs(pi['meanM']-.68)*4,'pi mean')
        chk(ol['gap']>=0.12,abs(ol['gap']-0.12)*4,'ol gap'); chk(ol['high']<=2,ol['high'],'ol high')
        chk(ol['clamp']<=.4,ol['clamp']-.4,'ol clamp'); chk(ol['floor']<=.2,ol['floor']-.2,'ol floor')
        best.append((viol[0],(a,b,wl,wh,c,mh,capmode),fs,bu,pi,ol,det))
best.sort(key=lambda t:t[0])
for viol,par,fs,bu,pi,ol,det in best[:10]:
    print(round(viol,3),par,det)
    for nm,st in (('fs',fs),('bu',bu),('pi',pi),('ol',ol)):
        print(' ',nm,{k:(round(v,3) if isinstance(v,float) else v) for k,v in st.items()})
