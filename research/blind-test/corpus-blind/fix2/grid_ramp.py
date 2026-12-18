import sys,itertools; sys.path.insert(0,'.')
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
best=[]
capmodes=[dict(C1=.65,C2=.62,C3=.62,C4=.62,C5=.60,C6=.62,N1=.65,N2=.65),
          dict(C1=.60,C2=.60,C3=.60,C4=.60,C5=.60,C6=.60,N1=.60,N2=.65),
          dict(C1=.70,C2=.65,C3=.65,C4=.65,C5=.62,C6=.65,N1=.70,N2=.70)]
for a in [x*.05 for x in range(4,13)]:
 for b in [x*.05 for x in range(0,9)]:
  for wl,wh in [(0.3,0.6),(0.35,0.65),(0.3,0.7),(0.4,0.7),(0.35,0.8),(0.25,0.55),(0.4,0.85)]:
   for c in [x*.05 for x in range(0,9)]:
    for mh in [0.15,0.2,0.25,0.3,0.4,0.5]:
     for capmode,capv in enumerate(capmodes):
        fs=evalr(data['fresh_sweep'],a,b,wl,wh,c,mh,capv); bu=evalr(data['burned'],a,b,wl,wh,c,mh,capv)
        pi=evalr(data['pilot'],a,b,wl,wh,c,mh,capv); ol=evalr(data['old_sweep'],a,b,wl,wh,c,mh,capv)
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
        # margin of safety bonus: prefer gaps above bar, clamp below
        viol[0]-=min(fs['gap'],0.25)*0.2+min(bu['gap'],0.25)*0.2
        best.append((viol[0],(round(a,2),round(b,2),wl,wh,round(c,2),mh,capmode),fs,bu,pi,ol,det))
best.sort(key=lambda t:t[0])
for viol,par,fs,bu,pi,ol,det in best[:10]:
    print(round(viol,3),par,det)
    for nm,st in (('fs',fs),('bu',bu),('pi',pi),('ol',ol)):
        print(' ',nm,{k:(round(v,3) if isinstance(v,float) else v) for k,v in st.items()})
