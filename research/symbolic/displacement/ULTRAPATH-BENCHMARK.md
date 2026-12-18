# Ultra fast-path benchmark — beyond 90x, smoke only (2026-12-16)

Owner asked even faster than the approved 90x path. Benchmark/design
only on the 4 declared 4 s smoke fixtures. No seed, no draw, no
tuning, no bars change, **manifest NOT amended** (hash still
`7fb89194…`). Optimised binary built only in `/tmp` crate copy;
repo untouched.

## 1. Where the remaining 1.86 s goes (4 s glide, median)

Comparators A+B naming ≈0.19 s. Candidate: decodes 0.061, core
0.143, connections 0.063, naming 0.107, stereo 0.017, fingerprint
0.049, **ttp-encode 0.666**, ml-export 0.094. NPC 0.184,
re-analysis (decode+core+naming) 0.304. Process startup ≈1.5 ms
each (~12 processes ≈18 ms total); JSON/file IO small (analysis
23 KB, connections stdout 39 KB, .ttp 1.08 MB, rebuilt wav 1.41 MB;
workspace vs tmpfs ttp-encode identical within noise). IO/startup
are NOT the bottleneck. Other smoke fixtures: ttp 0.60–0.67 s,
connections 0.054–0.073, naming 0.044–0.110.

Root cause found in `step4.rs::fft`: twiddle factors recomputed
with cos/sin for every stage of every FFT (~n trig calls per FFT).
Also ttp-encode tries both long+short configs per 1 s block
(encode+decode each), then decodes again for gain, then NPC
decodes again from file.

## 2. Measured exact optimisation: twiddle cache

Cache twiddles per (size, direction), same f64 formula/values.
Verified **byte-identical** stdout (core/naming/connections/
stereo/fingerprint, all 4 fixtures) and byte-identical .ttp and
NPC rebuilt wav on glide.

| mode | before | twiddle-cache | +LTO/native |
|---|---|---|---|
| ttp-encode | 659 ms | 451 | 412 |
| npc | 188 | 145 | 137 |
| naming | 107 | 73 | 69 |
| connections | 63 | 52 | 50 |
| ml-export | 94 | 64 | 59 |
| fingerprint | 49 | 32 | 30 |
| core | 142 | 134 | 132 |
| stereo | 17 | 14 | 13 |

(LTO + `target-cpu=native` build: outputs still byte-identical on
smoke; binary becomes CPU-specific — fine on this VM, portability
bound if programme moves machine. Build once ~27–36 s, excluded.)

End-to-end per 4 s case: 1.86 s → **1.43 s twiddle-cache (118x**
vs 168 s Python baseline) → **1.35 s +LTO/native (125x)**.
Producer time for 1024 avg-8 s cases: ≈1.1 h → **≈0.77 h**.
No ruling needed beyond manifest amendment naming the optimised
binary hash (semantic parity already approved; this is stronger:
byte-identical on smoke).

## 3. Parallelism (wall clock, same CPU work)

VM cap 1.5 shared CPUs (nproc 4). 4× ttp-encode: 1 worker 2.70 s,
2 workers 1.88 s (**1.43x**), 3–4 workers no better. Earlier bundle
test 1.48x. Two case-workers ⇒ producer wall ≈0.77/1.43 ≈
**0.54 h**, ≈**180x wall** vs Python baseline. Checkpoint per case
unchanged; determinism per case unchanged.

## 4. Design estimates, not measured

- **Single-process bundle** (one Rust process per case: shared
  decode views, shared picture rows core/connections, in-memory
  traces, no f32/JSON round-trips): startup+decode+picture reuse
  ≈5–10% further. Combined with §2+§3 ≈ **190–200x wall**,
  producer ≈0.48 h. Needs bundle implementation + parity gate;
  mono44 derived in-memory must match decode-path rounding exactly
  or be declared semantic.
- **Reuse trial decode**: encode already decodes chosen config;
  reusing it for gain+NPC saves ≈0.27 s/case but trial decode is
  unquantized while NPC-from-.ttp is quantized, and gain would
  change. Semantic change — owner ruling + tolerance parity
  required. Est. ≈225x wall with parallel. NPC provenance
  (rebuild from stored information only) must be re-proven, e.g.
  quantize-dequantize in memory before the single decode.
- **f32 FFT/partials**: maybe 1.5–2x on FFT-bound parts, breaks
  exact parity; semantic tolerance ruling required. Not needed
  for ~200x.

## 5. Not bars-permitted without ruling

- **.ttml-only reconstruction** (drop .ttp+NPC): saves ≈0.55 s/case
  (≈250x wall est.) but manifest/card require .ttp + NPC rebuild +
  re-analysis; .ttml top-16 partials are a weaker trace than .ttp
  top-128/64, trace-survival bar 8 meaning changes. Bar/input
  change, not proposed silently.
- Dropping NPC/re-analysis, fingerprint, or stereo: consumed
  inputs / bar 8; same category.

## 6. Verdict

Max honest speedup without new semantic rulings: **≈125x CPU,
≈180x wall** (twiddle cache + LTO/native + 2 workers), producer
≈0.54 h/1024 cases; single-process bundle design estimate
≈200x wall / ≈0.48 h. Sub-tool/filter time still excluded
(not built; 8 h programme cap still governs). Next step if owner
wants it: amend manifest input-production to optimised Rust
binary (hash-pinned) + 2 workers, rehash, then seed gate.
