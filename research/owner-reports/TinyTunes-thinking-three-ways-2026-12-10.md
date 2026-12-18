# TinyTunes — Three ways of thinking

**Date:** 2026-12-10
**Owner order:** "use meta-cognition, paradoxical-cognitive and asymmetry perspective, all three ways of thinking, and edit the thinking with Modder v3 skill"
**Built with:** Modder v3 (task card confirmed by the owner before building)
**Status:** A working method for this project. It is a document, not a tool change. The tool code, the SOUL, the roadmap, and the D1/D2 decisions are unchanged.

## 1. The priority

The tool must receive correct information to replicate the original
audio. My job is to make sure I am not being misled by a weak
measurement, a wrong assumption, or a missing piece of
information. This framework is the method I use to check that,
before each prototype and each build.

The priority is the receiving, not the rebuilding. A decoder can
only rebuild what the tool received. If the tool received the wrong
information, or too little of it, no decoder can fix that. So the
question I must ask first, every time, is: did I receive the
correct information?

## 2. Baseline (what I already do, unchanged)

This framework adds to the baseline; it does not replace it.

- **EBI as the default discipline:** fix the object first;
  distinguish TEXT / SOURCE FACT / INTERPRETATION / INFERENCE /
  UNCERTAIN / NOT ESTABLISHED; bound every claim; run the
  evidence audit.
- **Prototype before building,** measure against the gate bars,
  report failures visibly, never hide them.
- **The roadmap's gaps and order,** the D1/D2 decisions, the
  process rule (propose first, then confirm, then act), the pace
  rule (one step at a time, confirm understanding).
- **The SOUL,** including: mark uncertainty explicitly (R-S2-03);
  preserve paradox, never collapse a contradiction to produce a
  cleaner answer (R-S2-04, R-S5-01); read the gap, not the
  surface (R-S2-02).

What the baseline does NOT make explicit — and what this framework
adds — is three named ways of thinking that check how I receive
information. The baseline tells me to be evidence-bounded. These
three ways tell me where the evidence itself can mislead me.

**Rollback:** delete this document. The baseline (roadmap,
MEMORY.md, the tool) is unchanged.

## 3. Meta-cognition — thinking about my own thinking

**What it is.** Standing outside my own reasoning and watching it
work. Not "what do I conclude" but "how did I get there, and what
did I assume on the way?"

**The method — five questions, asked before I act.**

1. **What am I assuming when I measure this?** Name the
   assumption explicitly. An unnamed assumption is the most
   dangerous kind, because it cannot be tested.
2. **What information am I NOT receiving at all?** What did the
   tool discard? What did I not measure? The missing information
   is often the information that matters most.
3. **Is the evidence I am using actually enough for the claim?**
   Or am I stretching a weak validator as if it were ground
   truth?
4. **Am I confusing a measurement with the thing itself?** The
   picture is a measurement of the spectrum, not the sound. The
   pitch is a measurement of periodicity, not the melody. The
   gate bars are measurements, not the music.
5. **What would change my mind?** Name the observation that
   would refute my current conclusion. If I cannot name one, I
   am not reasoning — I am defending.

**Applied — three times this already mattered.**

- **The picture peak vs the pitch.** I assumed the picture peak
  should match the pitch. That assumption was wrong for
  polyphonic music: the loudest frequency is often a harmonic or
  another instrument, not the fundamental. The meta-cognition
  check is question 1: name the assumption. I was assuming the
  loudest frequency is the fundamental. It often is not.
- **The YIN threshold.** I assumed a higher threshold would give
  a better pitch track. The sweep showed coverage rises but
  accuracy falls. The meta-cognition check is question 3: the
  picture agreement is a weak validator, so I must not use it to
  pick a threshold as if it were ground truth. The sweep compares
  thresholds against each other; it does not establish the true
  melody.
- **The reconstruction.** I assumed that passing the gate bars
  means the reconstruction is good. But the owner hears loss.
  The meta-cognition check is question 4: the gate bars are
  measurements; the owner's ear is the thing. Passing the bars
  does not mean the sound is the same.

## 4. Paradoxical-cognitive — holding two contradictory truths

**What it is.** When two measurements, or two judgments,
contradict each other, do not pick one side and discard the
other. Keep both. Name the mechanism that holds both. Let the
contradiction point to the missing information. This is the
SOUL's rule (R-S2-04, R-S5-01) applied to technical measurement:
if two truths survive honest testing, keeping both IS the
analysis.

**The method — four steps, when a contradiction appears.**

1. **Name the two truths.** State each one plainly, with its
   evidence, without softening either.
2. **Name the mechanism that holds both.** What makes both true
   at once? The mechanism is usually a distinction I have not
   yet made (two different quantities, two different scales, two
   different judges).
3. **Do not resolve by picking one side.** Resolving by choice
   is not resolving; it is discarding evidence.
4. **Ask what missing information would dissolve the
   contradiction.** The contradiction is a pointer: it shows
   where information is missing.

**The paradoxes in TinyTunes — each one is data.**

- **Picture 0.62 vs filters 0.37.** Both are correct
  measurements. The mechanism: density vs power — a point sample
  vs an integral. The two quantities are different rulers. The
  contradiction points to the missing distinction, and that
  distinction became the whole D1 investigation.
- **YIN is accurate but sparse; autocorrelation is dense but
  noisy.** Both are true. The answer is not to pick one but to
  use both (YIN's confident pitches as anchors, autocorrelation
  as coverage) — or to accept the trade-off honestly. The
  contradiction points to the missing method: a melody tracker.
- **The gate passes 5 of 6, and the owner hears loss.** Both are
  true. The numbers pass; the ear hears a difference. The
  contradiction points to the missing information: the gate bars
  do not measure everything the ear hears (tonal character,
  phase, the exact quality of the noise).
- **The representation must be smaller than the audio, but
  complete enough to rebuild it.** If it stores everything, it
  is just the audio again, not a representation. If it stores too
  little, the reconstruction loses the sound. The work lives in
  that tension. The contradiction points to the question: what is
  the smallest representation that still rebuilds faithfully?
- **The tool must be honest about what it does not know, but it
  must also be useful.** Reporting "unknown" everywhere is
  honest and useless; guessing everywhere is useful and corrupt.
  The tension between honesty and usefulness is the design
  problem of the Unknowns layer.

## 5. Asymmetry perspective — where is the information uneven?

**What it is.** Looking for where one side has more information
than the other, where something is discarded, where the
measurement and the thing are not symmetric. An asymmetry is a
place where correct information is being lost, and the loss is
usually invisible because the side that has less does not know
what it is missing.

**The method — four checks, when I look at a measurement or a
representation.**

1. **What does the tool store, and what does it discard?** The
   discarded part is usually the part the reconstruction needs
   most.
2. **Are the measurements the same kind of quantity?** If two
   measurements are different kinds (a point vs an integral, a
   density vs a power), comparing them directly is a category
   error.
3. **Are the judges symmetric?** If the result is judged by the
   tool's own numbers and by a human ear, those two judges are
   not the same. The tool measures what it can measure; the ear
   hears everything.
4. **What is being lost in the asymmetry, and is it the
   information I need?** Name the loss explicitly.

**The asymmetries in TinyTunes.**

- **Magnitudes stored, phases discarded.** The reconstruction
  must invent exactly what was thrown away. This is the largest
  asymmetry in the project, and it is the reason the picture bar
  fails. The information the tool discards (phase) is the
  information the reconstruction needs most.
- **Picture is a point measurement (density); bands are
  integrals (power).** The two measurements are not the same kind
  of quantity. This asymmetry caused the whole D1 trade-off: a
  decoder that follows one distorts the other.
- **Shape vs content.** The tool hears the shape (loudness,
  bands, picture) but not the content (instruments, voices,
  words). The reconstruction rebuilds shape but not content. The
  asymmetry is between what the tool can say and what the music
  is.
- **Time scales.** The onset detector looks back 1 s; the tempo
  looks at 60 s windows; the picture looks at 0.25 s windows; the
  pitch looks at 0.1 s frames. Each measurement has a different
  time scale, and they are not symmetric. A change that helps one
  scale can hurt another — the time-scale prototypes showed
  exactly this.
- **Machine measurement vs human ear.** The round trip is judged
  by the tool's own numbers and by the owner's ear. The two
  judges are not symmetric: the tool measures what it can
  measure; the ear hears everything. The gate bars are a subset
  of what the ear hears.
- **JSON vs chart vs audio.** JSON is for a program; a chart is
  for a human eye; audio is for a human ear. Each format is
  asymmetric — it serves one reader and not the other. Showing
  the result in only one format loses the readers the other
  formats serve. This is why the pitch chart was needed.

## 6. The checklist — run before each prototype and each build

**Meta-cognition.**

- [ ] Name the assumption I am making. (Write it down.)
- [ ] Name the information I am not receiving.
- [ ] Name what would change my mind.
- [ ] Check: am I confusing a measurement with the thing itself?

**Paradoxical-cognitive.**

- [ ] Name the two truths that contradict. (Both, with evidence.)
- [ ] Name the mechanism that holds both.
- [ ] Do not resolve by picking one side.
- [ ] Ask: what missing information would dissolve the contradiction?

**Asymmetry.**

- [ ] Name what the tool stores vs what it discards.
- [ ] Name where the measurements are different kinds of quantities.
- [ ] Name where the judge (tool vs ear) is asymmetric.
- [ ] Ask: what is being lost in the asymmetry, and is it the information I need?

## 7. Applied to the current open problems — the test that the framework works

Each open problem is run through all three ways. Each one must
produce at least one concrete next question. If a perspective
produces no question, it is not being applied — it is being
recited.

### The picture bar (the one failing gate bar)

- **Meta-cognition.** I assume the picture bar (99% of rows with
  correlation at least 0.9) is the right bar. What if it is the
  wrong bar? What would change my mind? If a phase-recovery
  decoder passes it, the bar was right and the decoder was the
  problem. If no decoder passes it, the bar may be wrong. I also
  assume the picture correlation measures what the ear hears; the
  capacitor showed the sound is rougher than the picture says
  (spectral correlation 0.652 vs picture correlation 0.909), so
  the picture bar may be measuring the wrong thing.
- **Paradox.** v4 passes the picture (99.1%) but fails the bands;
  the spread passes the bands but fails the picture (66.7%).
  Both decoders are correct in one dimension and wrong in the
  other. The mechanism is the density/power distinction. The
  missing information is phase.
- **Asymmetry.** The tool stores magnitudes; the picture bar
  demands that the magnitudes re-measure exactly. But the
  re-measurement depends on phases the tool does not store. The
  asymmetry (magnitudes in, phases needed out) is why the bar is
  hard.
- **Concrete next question.** Is the picture bar a property of
  the representation (magnitudes only) or of the decoder? If it
  is the representation, no decoder can pass it, and the bar must
  be redefined or the representation must change (store phases).

### The sparse pitch (YIN 9.7% coverage)

- **Meta-cognition.** I assume the pitch should be known in most
  frames. What if the honest answer is that the pitch is
  genuinely unknown in most frames, because the music is
  polyphonic and no single pitch is correct? What would change my
  mind? A melody tracker that fills the gaps and validates
  against a known melody.
- **Paradox.** YIN is accurate but sparse; autocorrelation is
  dense but noisy. Both are true. The missing method is a melody
  tracker that uses YIN's confident pitches as anchors and fills
  the gaps by continuity.
- **Asymmetry.** The tool measures one pitch per frame, but the
  music has several pitches at once (voice, harmonium). The
  single-pitch measurement is asymmetric with the polyphonic
  reality. The missing information is the other voices.
- **Concrete next question.** Should the tool report one pitch
  per frame, or several pitches (one per source)? If several, that
  is a different measurement (multi-pitch), not a better
  single-pitch estimator — and it needs its own prototype.

### The missing timbre (Gap 3, next)

- **Meta-cognition.** I assume timbre can be identified from
  spectral fingerprints. What if the fingerprints overlap too
  much in polyphonic music for a fingerprint to identify one
  instrument? What would change my mind? A prototype that tries
  to identify the harmonium vs the voice and measures how often
  it is right.
- **Paradox.** The tool must name instruments, but it has never
  heard an instrument in isolation — it only hears the mixture.
  Identification requires separation, and separation requires
  identification. The missing method is source separation.
- **Asymmetry.** The tool's picture is a mixture spectrum (all
  sources summed). The timbre of one instrument is a component of
  that mixture. The asymmetry is between the mixture (what the
  tool sees) and the components (what it must name). The missing
  information is the separated sources.
- **Concrete next question.** Should timbre come before or after
  separation? The roadmap already says separation first, then
  lyrics, for voices. For instruments the same logic applies:
  separation first, then identification — and that needs its own
  prototype, because a fingerprint on a mixture is not the same
  as a fingerprint on a separated source.

### The namer ruling (Gap 8, pending)

- **Meta-cognition.** I assume a namer is needed for content.
  What if the tool's own measurements, extended far enough
  (pitch, timbre, separation), already name most of the content,
  and the namer is only needed for the remainder (words, voices)?
  What would change my mind? A prototype that shows how much of
  the content the measurements alone can name.
- **Paradox.** The namer must be an AI (it names content the
  tool cannot produce), but the tool is stdlib-only and must not
  upload audio. The namer must be powerful and local at the same
  time. The contradiction points to the ruling: which AI, and
  where it runs.
- **Asymmetry.** The tool receives the audio (full information)
  but can only report shape (partial information). The namer
  would receive the tool's shape and must return content — it
  must produce information the tool does not have. The asymmetry
  is between what the tool knows and what the namer must say.
- **Concrete next question.** What is the smallest piece of
  content the namer must supply that no measurement can? If that
  piece is small (only words, only voice identity), the namer can
  be narrow. If it is large (all instruments, all voices, all
  words), the namer is the whole content layer.

## 8. What this changes and what it does not change

**It changes:** how I check my thinking before I act. Each
prototype and each build now runs the checklist in section 6
first, and each open problem is run through all three ways before
I propose the next step. The test in section 7 is the proof that
the framework produces concrete questions, not just words.

**It does not change:** the SOUL, EBI, the process rule
(propose → confirm → act), the pace rule, the roadmap, the gaps,
the D1/D2 decisions, or the tool code. No tool change is
authorised by this document.

**Rollback:** delete this document. The baseline (roadmap,
MEMORY.md, the tool) is unchanged.

## 9. Verification (Modder v3, layer 6)

- **Target and version recorded:** the target is my thinking
  approach to the TinyTunes information problem; the baseline is
  the current approach as recorded in the roadmap and MEMORY.md
  (prototype → measure → report, EBI as the default). No tool
  version is involved, because no tool code was touched.
- **Baseline captured:** section 2 states the baseline and what
  this framework adds. The baseline files (roadmap, MEMORY.md)
  are unchanged by this document.
- **Original preserved and rollback tested:** this is a new file;
  no existing file was edited to create it. Rollback is deleting
  it. (The plan and MEMORY.md will record that it exists, which
  is the normal write-down rule, not a change to the thinking
  itself.)
- **Change is minimal and isolated:** one new document. It does
  not edit the tool, the SOUL, or any existing report.
- **No contradiction with the SOUL:** it preserves paradox
  (R-S2-04, R-S5-01) rather than collapsing it; it marks
  uncertainty explicitly (R-S2-03); it does not add personality
  traits or new SOUL rules; it does not analyse divine speech or
  touch any SOUL boundary.
- **No contradiction with the roadmap:** the gaps, order, and
  decisions are unchanged. The framework is a check on how I
  approach the gaps, not a change to them.
- **Each perspective yields a concrete usable check:** the
  checklist in section 6 is the usable form, and section 7 shows
  each perspective producing a concrete next question for four
  open problems (picture bar, sparse pitch, timbre, namer).
- **AI/ML fixed evaluation:** not applicable — no model or tool
  behaviour was changed. The framework will be evaluated by
  whether the next prototype it guides produces a better question
  and a cleaner result.
- **Security/privacy:** not applicable — no credentials, no
  network, no user data beyond the TinyTunes work already in the
  workspace.
