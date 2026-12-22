# RLT-VELVET-001A developer report

2026-12-22 · Candidate `b7ce308a0f6772786369d7ed2d4241872d79d8d1`, tree `bd9ad109849344a1cfc26e4ae3d7abb9a7eedb42` · Upstream pin `ce0dc5c4082dfbeecdeb035b1884866627a9b1f8`

**Developer result: PARTIAL. 32 of 33 registered checks passed and one, control C16, failed.** The four selected Velvet contracts passed every check. C16 exposed a case where a proved partial-correctness contract and the executed program disagree. The cause is in Lean's compiler and reproduces without Velvet.

Status: AWAITING ACCEPTANCE. Both runs below were made by the candidate's author on one machine, so they are developer evidence.

## Results

| Group | Registered | Passed | Failed |
|---|---|---|---|
| Baseline B1–B6 | 6 | 6 | |
| Selected contracts S1–S4, five checks each | 4 | 4 | |
| Controls C01–C20 | 20 | 19 | C16 |
| Harness controls H1–H3 | 3 | 3 | |

### Baseline

- `lake build` and `lake build Examples` both exit 0. All 34 example files compile, with zero uses of `sorry`.
- The builds give six warnings, all in `VelvetAndIntrinsicVerification.lean` and all about Lean's experimental syntax.
- `verse-lab/velvet` main was at the pinned commit when the run started, and fork main equals it.
- `leanchecker` replayed `Loops` and `StateT`. It uses the same kernel as Lean.

### Selected contracts

| Id | Method | Plain statement proved from `.spec` | Cases run | Outside precondition | Mismatches |
|---|---|---|---|---|---|
| S1 | `isGreaterWithInvariants` | for a non-empty array it returns, and the result is true exactly when every element is `< n` | 1018 | 45 empty arrays | 0 |
| S2 | `isGreaterInlineAnnotations` | the same, for every array | 1018 | 0 | 0 |
| S3 | `countState` | from any state it returns `n` and leaves `n` in the state | 391 | 0 | 0 |
| S4 | `incrementBy` | from state `s` it ends in `s + x` | 471 | 25 with `s ≠ s₀` | 0 |

All eight theorems, the four generated ones and the four plain ones, depend only on `propext`, `Classical.choice` and `Quot.sound`. The derived testers passed every case inside the precondition and discarded every case outside it.

### Controls

- **Eight defects were rejected by the prover** (C03, C04, C06, C07, C08, C09, C15, C18), each at a clause that names the problem. For example, C06 failed at `done_with loop_done: a.size ≤ i` and C18 at its `decreasing` clause. In all eight the program alone compiled, so these are proof failures and not build failures.
- **Two were rejected at elaboration** (C13 missing `signals`, C17 missing `decreasing`).
- **Five proofs survived a wrong contract, as registered** (C05, C11, C12, C14, C20). The Python reference exposed all five. In four of them Velvet's own tester passed every case; in C11 it discarded every case.
- **C19 closed with `sorry` and exits 0.** The axiom audit exposes it.

## Findings

**F1. A proved partial-correctness contract can disagree with the executed program (C16).**
The control loops forever and then returns 0, under a contract saying any returned value is 12345. The contract is proved with standard axioms, and Lean also proves the consequence that the program is not `some 0` (`lean/diagnostics/D1_velvet.lean`). Running it returns `some 0` immediately, and the derived tester reports `fail` on the proved contract.

- **Cause:** a core-Lean program with the same shape, `D2_plain_lean.lean`, is proved equal to `none` and also runs to `some 0`. The observed behavior fits the compiler discarding a non-terminating `partial_fixpoint` loop whose value is unused; the responsible compiler pass was not traced. When the returned value depends on the loop, the program was still running at the 20 s bound (D1 `used`).
- **Reach within Velvet:** the published example `spin` in `Loops.lean` runs to `some 0` in the same way. Its contract, `ensures True`, still holds.
- **Selected contracts:** S1–S3 are total-correctness contracts whose proofs include termination, and S4 has no loop.
- **Related public report:** lean4 issue [#16887](https://github.com/leanprover/lean4/issues/16887) describes this behavior for `partial_fixpoint` in `Option`. Only a search summary of it could be read, so its current status and any fix version are to be confirmed.
- **Consequence for RLT-RV:** execution evidence for a partial-correctness contract needs its own termination evidence.

**F2. Contract fidelity needs a check from outside Velvet.** The prover and the tester share the written contract, so both accept a consistent mistake (C05, C12, C14, C20). An independent reference and a count of discarded cases caught every one.

**F3. Exit code 0 is weaker than "proved".** C19 shows that the axiom list has to be part of the evidence.

**F4. The toolchain bundles other checkers.** Lean 4.35.0 ships `nanoda_bin`, `lean4lean` and `leanexport`. They were left unrun, and are relevant to 001C.

F1 is a Lean compiler matter and F2 and F3 follow from how contracts and `sorry` work. None of the four is a defect in Velvet's verifier.

## Limits

- Execution covers the listed finite cases, in the Lean interpreter.
- "Rejected by the prover" means `finish` could not discharge a condition. For seven of the eight a concrete failing input is also recorded; C18 diverges and was left unexecuted.
- The Lean archive came from the official GitHub release, SHA-256 `7289597a44543246c9227b8cae501767e095ce17f6d448b95fc4a8dc97268f6d`. The digest published on the release page could not be read from this environment.
- `CaseStudies/` and Mathlib were excluded.

## Resources

Linux x86_64, 2 CPUs, 7.8 GiB memory. Runs took 236 s and 233 s. Largest single-process memory was 2.2 GiB, the workspace used 0.2 GiB plus a 3.0 GiB toolchain, and 55.8 GiB of disk stayed free. Builds ran as an unprivileged user without network, one at a time.

## Replay

Needs Linux x86_64, git, Python 3.10 or later, network for the clones, and Lean 4.35.0. The `--wrap` option needs root and an ordinary user named `rltv`; leave it out to run as yourself.

```bash
git clone -b rlt-velvet-001a https://github.com/thinkthoughts/velvet velvet-001a   # or clone the delivered bundle
cd velvet-001a
python3 research/rlt-velvet-001a/seal.py verify research/rlt-velvet-001a
git checkout b7ce308a0f6772786369d7ed2d4241872d79d8d1
B=$(dirname "$(elan which lean)")     # or the bin directory of an unpacked Lean 4.35.0
python3 research/rlt-velvet-001a/run.py --repo . --work ../work --out ../out --lean-bin "$B"
git show rlt-velvet-001a:research/rlt-velvet-001a/evidence/run-a/results.json | cmp - ../out/results.json
```

The harness exits 1 because C16 fails; that is the expected replay outcome. `cmp` printing nothing means every verdict matched. Two developer runs from separate clones gave byte-identical `results.json` and execution records.

## Acceptance gate

An independent reviewer, on a separate machine or session, should:

1. Replay and compare as above.
2. Read `lean/Statements.lean` and `reference.py` against the four source contracts.
3. Rule on C16: keep 001A as PARTIAL with F1 recorded, or ask for a corrected registration in a new candidate.

001B, 001C and 001D remain unauthorized, and Veil and CSLib are untouched.
