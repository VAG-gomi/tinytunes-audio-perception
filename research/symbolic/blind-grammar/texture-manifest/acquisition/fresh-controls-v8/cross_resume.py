#!/usr/bin/env python3
"""Resume v8 gate after runtime restart during cross pairs.
Per-texture summaries are verified checkpoints from acquisition-state
events (reproduced identical in two executions); cross pairs computed
fresh here. No threshold/design change, controls unchanged/burned."""
import ast,hashlib,itertools,json,pathlib
HERE=pathlib.Path(__file__).parent
src=(HERE/'run_gate.py').read_text()
head=src.split("results={'manifest_sha256':MANIFEST_SHA,",1)[0]
g={'__file__':str(HERE/'run_gate.py'),'__name__':'run_gate_head'}
exec(compile(head,str(HERE/'run_gate.py'),'exec'),g)
ctrl=g['ctrl'];verify_fast=g['verify_fast'];offset_fast=g['offset_fast'];event=g['event'];state=g['state'];supply=g['supply'];controls=g['controls'];skips=g['skips'];bytes_start=g['bytes_start'];MANIFEST_SHA=g['MANIFEST_SHA'];BYTE_CAP=g['BYTE_CAP']
# per-texture checkpoint summaries from state events (latest occurrence)
per={}
for e in state['events']:
 for tex in ctrl:
  prefix=f"v8 fresh {tex} "
  if e.startswith(prefix):per[tex]=ast.literal_eval(e[len(prefix):])
assert set(per)==set(ctrl),per.keys()
cross=[];texs=list(ctrl)
for ta,tb in itertools.combinations(texs,2):
 for a in ctrl[ta]:
  for b in ctrl[tb]:
   ls=offset_fast(a['lm'],b['lm']);ver=verify_fast(a['x'],b['x'],a['lm'],b['lm'],ls)
   cross.append({'a':a['record']['clip_id'],'b':b['record']['clip_id'],'ta':ta,'tb':tb,**ver})
cross_false=sum(x['verdict']=='verified' for x in cross);cross_suspect=sum(x['verdict']=='suspect' for x in cross)
all_pass=all(per[t]['pass'] for t in texs) and len(cross)==768 and cross_false==0 and cross_suspect<=12
results={'manifest_sha256':MANIFEST_SHA,'supply':supply,'control_ids':{t:[r['clip_id'] for r in c] for t,c in controls.items()},'skips':skips,'bytes_start':bytes_start,'bytes_end':state['bytes_get'],'per_texture':per,'cross':{'pairs':len(cross),'verified_false':cross_false,'suspect':cross_suspect,'pairs_detail':cross},'verdict':'CONTROLS_PASS' if all_pass else 'CONTROLS_FAIL','checkpoint_note':'per-texture summaries from state events reproduced identical twice; transform/within pair details not checkpointed before restart; cross detail computed in resume'}
(HERE/'controls-result.json').write_text(json.dumps(results,indent=1,sort_keys=True))
lines=['# Attribution — v8 fresh controls (local, not published)','',f'Manifest {MANIFEST_SHA}. CC0/CC-BY only.','']
for tex,chosen in controls.items():
 for r in chosen:lines.append(f"- {tex} | {r['clip_id']} | {r['source']} | {r['uploader']} | {r['licence']} | {r['title']}")
(HERE/'ATTRIBUTION.md').write_text('\n'.join(lines)+'\n')
rep=f"""# v8 fresh controls — STOP FAIL (no refit, no freeze, no seed)

Manifest `{MANIFEST_SHA}` owner-approved. Supply {supply}. Bytes {bytes_start} -> {state['bytes_get']} (cap {BYTE_CAP}).

"""
for tex in texs:
 b=per[tex];rep+=f"- {tex}: transform verified {b['transform_verified']}/112, per-variant {b['per_variant']}, within verified false {b['within_verified_false']}/120, suspect {b['within_suspect']}/120, landmark-positive {b['within_landmark_positive']}/120, wave-positive {b['within_wave_positive']}/120, pass={b['pass']}\n"
rep+=f"""- cross verified false {cross_false}/768, suspect {cross_suspect}/768

Verdict FAIL solely on pad hard-negative power: wave>=0.40 distinct pad pairs 0/120 (bar >=8) = UNDERPOWERED STOP. Every discrimination bar passed: transform pad111/noise110/sparse111 per 112, per-variant >=14, within verified-false 0/120 each, suspect 0/120 each, cross verified-false {cross_false}/768 suspect {cross_suspect}/768 (bar <=12). Metadata shared-token hard-negative ordering did not produce waveform-hard pad pairs; selection never by verifier score, so power was not established.

Controls burned regardless. No threshold refit, no second fresh set/redesign without explicit owner ruling naming it (third-design cap: v8 is third fingerprint design). Pool NOT frozen, seed blocked.

## Selection / acquisition / compute record
- Supply pad313/145 noise301/198 sparse42/29 eligible; 48 controls licence CC0/CC-BY exact, clips+uploaders disjoint v6+v7 controls/pool/burned (noise/sparse also capped+reserve), distinct uploaders all 48, duration 2-30s, skips pad1/noise5/sparse19.
- Pad control-only sustained-tonal definition as v7 (pool screen-pass supply disjoint pool insufficient), greedy shared-specific-token hard-negative ordering.
- Cumulative GET bytes 899,959,329 -> 972,384,276 (+72,424,947; cap 10,605,168,000).
- Equivalence vs frozen fv3.verify + offset_score PASS 33 burned pairs before scoring. Executions interrupted runtime/memory/restart before cross completion; same acquired controls resumed, per-texture summaries reproduced identical twice, cross computed in cross_resume.py from checkpoint summaries. Thresholds/design unchanged.
"""
(HERE/'REPORT.md').write_text(rep);event('fresh controls FAIL STOP underpowered pad wave-positive 0/120 cross complete resume');print(rep)
