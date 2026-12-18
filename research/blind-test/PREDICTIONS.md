# TinyTunes blind naming pilot — predictions (pre-reveal)

Bar: >=5/6 texture matches AND zero identity claims. Pilot only, not blind-tested proof.
Frozen commit: `052e9ee0d3ec6a82e31f46398e8941cfcf542e41`
Predictions JSON SHA-256: `57ebe5e3bd5110a6c8920caf95d0fc638496206511d913f18c55a8cafc0d089e`

| Clip | Duration | Predicted texture name | Confidence | Unknown |
|---|---|---|---|---|
| clip_1 | 30.836 s | noise-like sound, no stable pitch | 0.9 | exact noise source |
| clip_2 | 28.29 s | sparse events in silence | 0.9 | what the events are |
| clip_3 | 220.733 s | dense bass-heavy ensemble | 0.75 | individual instruments/voices, acoustic vs electronic |
| clip_4 | 60.0 s | sparse events in silence | 0.9 | what the events are |
| clip_5 | 11.52 s | mixed sound, texture only | 0.5 | source identity |
| clip_6 | 46.741 s | mixed sound, texture only | 0.5 | source identity |

## Evidence and timeline segments

### clip_1 — noise-like sound, no stable pitch
- Evidence (OBSERVED): residual 0.555, pitch confidence 0.48
- Unknown (UNKNOWN): exact noise source
- Timeline segments: 0.0–5.0s noise-like sound, no stable pitch; 5.0–15.0s mixed sound, texture only; 15.0–30.0s noise-like sound, no stable pitch

### clip_2 — sparse events in silence
- Evidence (OBSERVED): crest factor 20.36, envelope variation 0.483
- Unknown (UNKNOWN): what the events are
- Timeline segments: 0.0–5.0s mixed sound, texture only; 5.0–10.0s sparse events in silence; 10.0–20.0s mixed sound, texture only; 20.0–28.29s sparse events in silence

### clip_3 — dense bass-heavy ensemble
- Evidence (OBSERVED): bass share 0.88, partials 0.922, centroid 207 Hz
- Unknown (UNKNOWN): individual instruments/voices, acoustic vs electronic
- Timeline segments: 0.0–20.0s mixed sound, texture only; 20.0–25.0s noise-like sound, no stable pitch; 25.0–45.0s dense bass-heavy ensemble; 45.0–55.0s mixed sound, texture only; 55.0–60.0s dense bass-heavy ensemble; 60.0–65.0s mixed sound, texture only; 65.0–155.0s dense bass-heavy ensemble; 155.0–160.0s mixed sound, texture only; 160.0–195.0s dense bass-heavy ensemble; 195.0–220.0s mixed sound, texture only

### clip_4 — sparse events in silence
- Evidence (OBSERVED): crest factor 127.46, envelope variation 0.999
- Unknown (UNKNOWN): what the events are
- Timeline segments: 0.0–60.0s sparse events in silence

### clip_5 — mixed sound, texture only
- Evidence (OBSERVED): partials 0.799, flatness 0.0369
- Unknown (UNKNOWN): source identity
- Timeline segments: 0.0–10.0s mixed sound, texture only; 10.0–11.52s percussive / rhythmic hits

### clip_6 — mixed sound, texture only
- Evidence (OBSERVED): partials 0.846, flatness 0.2224
- Unknown (UNKNOWN): source identity
- Timeline segments: 0.0–5.0s percussive / rhythmic hits; 5.0–40.0s mixed sound, texture only; 40.0–46.741s percussive / rhythmic hits

