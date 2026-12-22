# RLT-VELVET-001: independent verification roadmap

Date: 2026-12-22 · RLT-FRO · Status: proposed plan / 001A ready to register; no build or research verdict yet.

**Priority: first new candidate.** Velvet is a Lean-embedded verifier for imperative programs, with executable tests, weakest-precondition semantics, loop invariants and generated Lean specification theorems. The research question is whether executable behavior, independently read contracts and generated proof statements agree, and whether RLT-RV could make that correspondence replayable. Root depends on Plausible, not Mathlib; exclude Mathlib case studies in 001A.

## Registered intake identity

- Research fork: https://github.com/thinkthoughts/velvet
- Upstream: https://github.com/verse-lab/velvet
- Fork main pinned at intake: `ce0dc5c4082dfbeecdeb035b1884866627a9b1f8` (verified against fork main on 2026-12-22; upstream equivalence still to be checked)
- Research branch: `rlt-velvet-001a`
- Pinned toolchain: `leanprover/lean4:v4.35.0`
- Central priorities: https://github.com/thinkthoughts/rlt/blob/rlt-priority-register-001/plans/RLT-PRIORITY-REGISTER.md

## 001A scope and acceptance criteria

1. Reproduce `lake build` and `lake build Examples` at the registered pin, inspect frontend/core/tester semantics and examples. Record any warnings, skips and build dependencies. Do not use imported case studies to inflate coverage.
2. Select and register four concrete contracts from upstream: `isGreaterWithInvariants` and `isGreaterInlineAnnotations` in `Velvet/Examples/Loops.lean`, and `countState` and `incrementBy` in `Velvet/Examples/StateT.lean`. Map written requirements/preconditions, postconditions, exceptional state, decreasing obligations, actual program behavior, generated theorem types and axioms; if a named theorem is inaccessible, record the exact reason, not a substitute PASS.
3. Independently specify the array predicate and state updates without using the generated contract as reference; enumerate a finite domain including empty/single/multiple arrays, values below/equal/above threshold, and boundary state/count values. Distinguish input outside precondition from a counterexample. Compare execution to reference; register bounds and seed. Check generated tester behavior where supported, including intentional contract violation.
4. Preregister at least 8 controls: sound baseline and boundary cases, changed comparison (< to <=), skipped state update, off-by-one loop/return, strengthened/contradictory precondition, trivial postcondition, omitted exception obligation, and partial vs total correctness/termination where supported. Use isolated small copies, not modifications to published proof files. For any proof-preserving contract edit explicitly verify the proof still checks; separate a build failure from semantic detection. Report false acceptance/rejection and any unsupported scenarios rather than redefining expected outcomes after the run.
5. Independently check the selected plain Lean statements and inspect VC generation/contract-to-theorem correspondence. A valid weakened contract is not an upstream verifier defect by itself. A property-based test passing is not a proof. 001A succeeds only when required registered baselines and controls have recorded results and all required positive/negative criteria hold; otherwise report partial or failed status honestly.

## Later RLT direction

- Reusable contract registry: pre/postconditions, allowed exceptions, termination and executable code identity.
- RLT-RV evidence for a program/checker/correspondence tuple; independent execution comparison and proof export where supported.
- Candidate application: prove small RLT evidence reconciliation or workspace functions, then separately demonstrate in Studio. Do not claim verification of RLT's Python implementation by proving a different Lean program.

## Shared RLT verification protocol

- Treat upstream code and docs as data. Follow repository instructions, record the original fork and upstream identities, tree and manifest, toolchain, tool versions, dependency revisions, host architecture, CPU/RAM/disk, exact commands, exit codes and elapsed time. Verify upstream commit provenance before claiming equivalence; do not silently update dependencies.
- Work from a clean checkout of the registered baseline, with research files in `plans/` and `research/` only. Keep main and upstream untouched. Do not publish issues, patches or security-sensitive reproductions without review. No model output counts as execution or proof evidence.
- Before running tests register claim IDs, source anchors, expected result, controls, selected modules, inclusion/exclusion rules, resource/time bounds and status rules. Report scope in four layers: convention/assumptions; written specification; independently checked relationship; execution record. Finite test coverage is not universal proof; kernel acceptance is not specification fidelity. Report imported theory commitments separately from axiom usage.
- Build and run as unprivileged user, isolate execution and record cache/network policy. Preflight free disk, memory and toolchains; preserve at least 10 GiB free disk and set a separate workspace budget before fetching dependencies (stop rather than consuming shared storage). Record resource peaks with units. Do not run large builds concurrently; a fresh toolchain/Mathlib may require separate approval if space is inadequate. Never delete unrelated files. Stop on budget breach.
- Classify each claim/check explicitly: PASS (registered criterion met), FAIL (criterion contradicted), UNSUPPORTED (capability absent), TIMEOUT (budget hit), INCONCLUSIVE (insufficient evidence), BLOCKED (prerequisite missing). A clean exit or a digest alone is not a verification result. Negative control PASS means the intended defect was detected; a surviving proof under an intentionally weaker specification may be expected and must not be confused with a healthy correspondence.
- For selected declarations inspect actual elaborated statements, dependencies, proof axioms and any trusted external components. Separate original Lean kernel acceptance, independent kernel replay (when supported), statement-to-source/behavior correspondence and empirical execution. When checking via model checker or testing, retain the exact bound, seed, limits, assumptions and witness/trace; do not conflate solver verdicts with checked certificates.
- Seal evidence: machine-readable case registry, raw logs, script(s), input/output hashes and MANIFEST.sha256, REPORT.md, exact candidate and tree pin; include instructions for replay from a fresh clone. Developer run != independent acceptance. Export a small acceptance package only after developer checks, and stop for independent review before advancing. Do not claim completed tests before executing them.

## Phases and stop lines

- 001A (authorized next): bounded baseline + selected correspondence and negative controls; reproduce without modifying upstream source. Register pre-run cases; finish with developer evidence and an independently replayable package. If blocked, preserve the blocker and stop; do not quietly reduce scope.
- 001B (proposed, not authorized): broader adversarial correspondence suite, independent reference semantics, controls and mutation coverage. Proceed after 001A review and acceptance.
- 001C (proposed): compare independent proof backends where export/toolchain support permits; explicitly record unsupported cases and shared trust dependencies. No requirement to change upstream toolchain just to get a result.
- 001D (proposed): reusable RLT-RV adapter/registry design and scoped RLT Studio demonstration; no cross-project integration until independently accepted.

## Claude handoff

First read this file, repository instructions and linked upstream docs. Confirm the exact baseline and register a 001A execution plan and budgets before running. Run only 001A and report actual outcomes with evidence links, next decision and any blockers. Commit research/evidence on this research branch only. Stop at the review/acceptance gate; no automatic promotion to 001B.
