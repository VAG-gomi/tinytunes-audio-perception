import json, sys
sys.path.insert(0,'/home/hatch/workspace/tinytunes-audio-perception')
from ministries.confidence import build_confidence
d=json.load(open('/home/hatch/workspace/your_files/tinytunes-weight-session/weight-analysis.json'))
naming=json.load(open('/home/hatch/workspace/your_files/tinytunes-naming-timeline/weight-naming-timeline.json'))
conf=build_confidence(d)
# downsample picture: every 2nd window, 64 bins -> values
rows=d['picture']['windows_db'][::2]
data={'duration':d['source']['duration_sec'],'summary':d['summary'],
 'sections':d['sections'],'arc':d['arc'],'naming':naming,'confidence':conf,
 'picture':rows,'freqs':d['picture']['frequencies_hz'],
 'timeline':[{'t':f['end_sec'],'rms':f['rms_db']} for f in d['timeline'][::2]]}
html='''<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TinyTunes eye — Weight of Reason</title>
<style>body{font-family:system-ui;background:#111;color:#eee;margin:16px}
h1{font-size:20px}h2{font-size:15px;color:#9cf;margin:18px 0 6px}
canvas{width:100%;background:#000;border-radius:8px}
.bar{height:14px;background:#333;border-radius:7px;overflow:hidden}
.fill{height:100%;background:#4caf50}.low{background:#e53935}.medium{background:#fb8c00}
.row{display:grid;grid-template-columns:170px 1fr 130px;gap:8px;align-items:center;margin:4px 0;font-size:13px}
.seg{display:flex;height:34px;border-radius:8px;overflow:hidden;font-size:11px}
.seg div{display:flex;align-items:center;justify-content:center;text-align:center;padding:2px;color:#000}
small{color:#aaa}</style></head><body>
<h1>TinyTunes eye — Weight of Reason</h1>
<small>What TinyTunes provides Muse, made visible for the owner.</small>
<h2>Picture (64 frequency bins over time, low at bottom)</h2>
<canvas id="pic" width="900" height="320"></canvas>
<h2>Loudness arc</h2><canvas id="arc" width="900" height="140"></canvas>
<h2>Naming timeline (what is sounding)</h2><div class="seg" id="seg"></div>
<div id="seglist"></div>
<h2>Confidence per field</h2><div id="conf"></div>
<h2>Summary</h2><pre id="sum"></pre>
<script>
const D=__DATA__;
const pic=document.getElementById('pic'),ctx=pic.getContext('2d');
const rows=D.picture,W=pic.width,H=pic.height;
rows.forEach((row,x)=>{row.forEach((db,b)=>{
 const v=Math.max(0,Math.min(1,(db+80)/70));
 ctx.fillStyle=`hsl(${260-v*260},90%,${v*55}%)`;
 ctx.fillRect(x*W/rows.length,H-(b+1)*H/64,W/rows.length+1,H/64+1);});});
const arc=document.getElementById('arc'),a=arc.getContext('2d');
a.strokeStyle='#4fc3f7';a.lineWidth=2;a.beginPath();
D.timeline.forEach((p,i)=>{const x=p.t/D.duration*arc.width;
 const y=arc.height-Math.max(0,Math.min(1,(p.rms+60)/55))*arc.height;
 i?a.lineTo(x,y):a.moveTo(x,y);});a.stroke();
const colors={'sustained pitched source, voice-like':'#a5d6a7',
'sustained pitched source, voice-like range':'#c5e1a5',
'percussive / rhythmic hits':'#ffcc80','dense bass-heavy ensemble':'#90caf9',
'mixed sound, texture only':'#ce93d8'};
// merge naming windows
let segs=[];D.naming.forEach(w=>{let s=segs[segs.length-1];
 if(s&&s.name===w.name)s.end=w.end;else segs.push({start:w.start,end:w.end,name:w.name});});
const seg=document.getElementById('seg');
segs.forEach(s=>{const d=document.createElement('div');
 d.style.width=((s.end-s.start)/D.duration*100)+'%';
 d.style.background=colors[s.name]||'#ccc';d.textContent=s.name;seg.appendChild(d);});
document.getElementById('seglist').innerHTML=segs.map(s=>
 `<div><small>${s.start.toFixed(0)}–${s.end.toFixed(0)}s</small> ${s.name}</div>`).join('');
document.getElementById('conf').innerHTML=Object.entries(D.confidence).map(([k,v])=>
 `<div class="row"><span>${k}</span><div class="bar"><div class="fill ${v.level}" style="width:${v.confidence*100}%"></div></div><span>${v.confidence} ${v.level}</span></div><small>${v.basis}</small>`).join('');
document.getElementById('sum').textContent=JSON.stringify(D.summary,null,1);
</script></body></html>'''
html=html.replace('__DATA__',json.dumps(data))
out='/home/hatch/workspace/your_files/tinytunes-eye-weight.html'
open(out,'w').write(html)
print(out,len(html))
