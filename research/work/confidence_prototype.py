import json
def level(v): return 'high' if v>=0.75 else 'medium' if v>=0.4 else 'low'
def confidence(d):
    dur=d['source']['duration_sec']; s=d['summary']; m=d['melody']
    tw=s.get('tempo_window_sec')
    tempo_cov=((tw[1]-tw[0])/dur) if tw and s.get('estimated_tempo_bpm') else 0.0
    total_frames=m['yin_frames']+m['ac_only_frames']+m['interp_frames']
    yin_share=m['yin_frames']/total_frames if total_frames else 0
    # section boundary sharpness: loudness jump at boundaries
    tl=d['timeline']; jumps=[]
    for sec in d['sections'][1:]:
        i=min(range(len(tl)),key=lambda j:abs(tl[j]['end_sec']-sec['start_sec']))
        if 0<i<len(tl): jumps.append(abs(tl[i]['rms_db']-tl[i-1]['rms_db']))
    sharp=min(1.0,(sum(jumps)/len(jumps))/6.0) if jumps else 0
    checks=d['self_check']['checks']; passed=sum(c['passed'] for c in checks)/len(checks)
    fields={
     'loudness_bands':(passed,'direct measurement, self-check'),
     'tempo':(tempo_cov,f"supporting window covers {tempo_cov:.0%} of file"),
     'melody_pitch':(0.3+0.7*yin_share,f"YIN anchors {yin_share:.0%} of frames, rest autocorrelation"),
     'sections':(0.4+0.6*sharp,f"loudness-only labels, boundary jump avg {sum(jumps)/len(jumps):.1f} dB" if jumps else 'no boundaries'),
     'separation_timbre_peakiness':(0.65,'measured on 64-bin picture 50-8000 Hz, mono'),
     'picture':(0.6,'64 bins, mono 16 kHz, no phase/stereo/above-8k'),
    }
    return {k:{'confidence':round(v,2),'level':level(v),'basis':b} for k,(v,b) in fields.items()}
d=json.load(open('/home/hatch/workspace/your_files/tinytunes-weight-session/weight-analysis.json'))
print(json.dumps(confidence(d),indent=1))
