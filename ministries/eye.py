"""Owner-eye ministry: visual page of what TinyTunes provides.

Information-gap 6 (owner, 2026-12-13): the owner could not
see what TinyTunes hands Muse without trusting Muse's
reading. This ministry renders the analysis result as one
self-contained HTML page: picture, loudness arc, naming
timeline segments, confidence bars, summary. Pure Python,
no external assets.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from ministries.discards import discards_summary_line

_TEMPLATE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TinyTunes eye — __TITLE__</title>
<style>body{font-family:system-ui;background:#111;color:#eee;margin:16px}
h1{font-size:20px}h2{font-size:15px;color:#9cf;margin:18px 0 6px}
canvas{width:100%;background:#000;border-radius:8px}
.bar{height:14px;background:#333;border-radius:7px;overflow:hidden}
.fill{height:100%;background:#4caf50}.low{background:#e53935}
.medium{background:#fb8c00}.unknown{background:#666}
.row{display:grid;grid-template-columns:170px 1fr 130px;gap:8px;
align-items:center;margin:4px 0;font-size:13px}
.seg{display:flex;height:34px;border-radius:8px;overflow:hidden;
font-size:11px}
.seg div{display:flex;align-items:center;justify-content:center;
text-align:center;padding:2px;color:#000}
small{color:#aaa}</style></head><body>
<h1>TinyTunes eye — __TITLE__</h1>
<small>What TinyTunes provides Muse, made visible for the owner.</small>
<div id="discards"><small>__DISCARDS__</small></div>
<div id="schema"><small>__SCHEMA__</small></div>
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
'percussive / rhythmic hits':'#ffcc80',
'dense bass-heavy sound':'#90caf9',
'mixed sound, texture only':'#ce93d8',
'noise-like sound, no stable pitch':'#b0bec5',
'sparse events in silence':'#fff59d',
'sustained tonal bed / pad, no single pitch':'#80cbc4',
'tonal layered sound with rhythmic layer':'#9fa8da'};
const seg=document.getElementById('seg');
D.segments.forEach(s=>{const d=document.createElement('div');
 d.style.width=((s.end_sec-s.start_sec)/D.duration*100)+'%';
 d.style.background=colors[s.name]||'#ccc';
 d.textContent=s.name;seg.appendChild(d);});
document.getElementById('seglist').innerHTML=D.segments.map(s=>
 `<div><small>${s.start_sec.toFixed(0)}–${s.end_sec.toFixed(0)}s</small> ${s.name}</div>`).join('')
 || '<small>Run with --naming to fill the naming timeline.</small>';
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
document.getElementById('conf').innerHTML=
 Object.entries(D.confidence||{}).map(([k,v])=>{
  const entry=(v&&typeof v==='object')?v:{};
  const known=typeof entry.confidence==='number'&&Number.isFinite(entry.confidence);
  const level=known?(entry.level||'unknown'):'unknown';
  const width=known?Math.max(0,Math.min(100,entry.confidence*100)):0;
  const label=known?`${entry.confidence} ${level}`:'UNKNOWN';
  const proof=entry.proof_state?` (proof: ${esc(entry.proof_state)})`:'';
  const content=('content_confidence' in entry)
    ?` content: ${entry.content_confidence===null?'UNKNOWN':esc(entry.content_confidence)}`:'';
  return `<div class="row"><span>${esc(k)}</span><div class="bar">`+
   `<div class="fill ${esc(level)}" style="width:${width}%"></div></div>`+
   `<span>${esc(label)}${content}</span></div>`+
   `<small>${esc(entry.basis||'basis not stated')}${proof}</small>`;}).join('')
 || '<small>Confidence not run.</small>';
document.getElementById('sum').textContent=
 JSON.stringify(D.summary,null,1);
</script></body></html>"""


def render_eye_html(result: dict) -> str:
    naming = result.get("naming", {})
    segments = naming.get("timeline", {}).get("segments", [])
    data = {
        "duration": result["source"]["duration_sec"],
        "summary": result["summary"],
        "confidence": result.get("confidence", {}),
        "segments": segments,
        "picture": result["picture"]["windows_db"][::2],
        "timeline": [{"t": frame["end_sec"], "rms": frame["rms_db"]}
                     for frame in result["timeline"][::2]],
    }
    title = result["source"].get("file_name", "audio")
    schema = str(result.get("schema_version") or "schema not stated")
    if schema == "tinytunes.audio-perception/v1":
        schema_note = (f"{schema} — historical v1; numeric confidence "
                       "floors are stored history, not v2 honest UNKNOWN")
    elif schema == "tinytunes.audio-perception/v2":
        schema_note = (f"{schema}; proof "
                       f"{result.get('proof_state_schema') or 'tinytunes.proof-state/v2'}; "
                       "null confidence = UNKNOWN (absent evidence)")
    else:
        schema_note = f"{schema}; confidence null = UNKNOWN"
    return (_TEMPLATE.replace("__TITLE__", html.escape(str(title)))
            .replace("__DISCARDS__", html.escape(
                discards_summary_line(result["source"])))
            .replace("__SCHEMA__", html.escape(schema_note))
            .replace("__DATA__", json.dumps(data)))


def write_eye_page(result: dict, out_prefix: str) -> dict:
    page = Path(f"{out_prefix}-eye.html")
    page.write_text(render_eye_html(result), encoding="utf-8")
    return {
        "method": "owner-eye ministry: visual page of the "
                  "information TinyTunes provides (picture, arc, "
                  "naming timeline, confidence)",
        "eye_html": str(page),
        "file_bytes": page.stat().st_size,
    }
