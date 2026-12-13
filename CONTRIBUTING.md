# Contributing to TinyTunes

TinyTunes is an MIT-licensed research project. These rules keep it honest.

## The working method

1. **Prototype first.** New information channels start as a
   workspace prototype with measured numbers, not as tool code.
2. **Evidence before claims.** Every name and number carries its
   basis. Honest `UNKNOWN` is never a failure; false confidence is.
3. **The owner's ear is the final bar** for anything that changes
   sound. Numbers and ear are both judges; neither collapses
   the other.
4. **Smallest change.** One ministry, one job. Only schema data
   crosses ministry borders.
5. **Tests before push.** Baseline first, targeted test, full
   suite (`python3 -m unittest discover -s tests`), then commit
   and verify remote main equals local HEAD.
6. **Write it down.** Every completion updates `CHANGELOG.md`
   with what changed and why, before it counts as done.

## Code rules

- Pure Python standard library. No new Python dependencies.
  FFmpeg/FFprobe is the only external helper.
- Delivered listening audio is clean: volume 101% + safety
  limiter only. No EQ, bass boost, hiss cleaning, or lowpass
  unless the owner explicitly asks (owner ear ruling 2026-12-12).
- A flagged defect is not a work order: report it, propose the
  fix with exact scope, wait for the owner's word.
