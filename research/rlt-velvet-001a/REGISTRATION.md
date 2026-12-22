# RLT-VELVET-001A registration

Registered 2026-12-22, before any toolchain install, build or test. Plan: `plans/RLT-VELVET-001.md`. The machine-readable cases, expected outcomes, domains and budgets are in `registry.json`; this page explains how to read them.

## Question

For four published Velvet examples, do these agree: what the program does when run, what an independently written reference says it should do, and what the generated Lean theorem states?

## Four layers, reported separately

1. **Conventions:** Lean 4.35.0 semantics, `Option` failure meaning no result, Velvet's `Triple` over Lean's `Std.WP`.
2. **Written specification:** the `requires`, `signals`, `ensures` and `decreasing` text in the source.
3. **Checked relationship:** the generated `.spec` theorem, its axioms, and a plain statement proved from it.
4. **Execution record:** finite runs against `reference.py`, which is written in Python from the intended predicate and state update.

## Contract map, read from source

| Id | Requires | Failure | Ensures | Decreasing |
|---|---|---|---|---|
| S1 | `a.size > 0` | default, total mode: `False` | `result = true ↔ ∀ i < a.size, a[i]! < n` | `a.size - i` |
| S2 | `True` | default, total mode: `False` | same as S1 | `a.size - i` |
| S3 | `True` for any state | `signals False` | `res = n ∧ s = n` | `n - i` |
| S4 | `s = s₀` (`given s₀`) | none: `StateM` has no failure channel | `s = s₀ + x` | no loop |

An empty array is outside S1's precondition. Its run is recorded as OUTSIDE_PRECONDITION and is never a counterexample.

## Controls

Twenty isolated copies live under `lean/controls/`. Seven of them (C05, C11, C12, C14, C16, C19, C20) are registered to keep a passing proof while the program or contract departs from the intent; the check is that another channel exposes them. A surviving proof there is expected and is not a Velvet defect.

Expected outcomes for C13 and C17 come from reading `Velvet/Core/Named.lean` and `Velvet/Core/Loop/Elaboration.lean`.

## Method limits fixed in advance

- Execution uses the Lean interpreter.
- Finite agreement is evidence for the listed cases only.
- `leanchecker` uses the same kernel as Lean. Independent kernels belong to 001C.
- `CaseStudies/` and Mathlib are excluded.

## Stop line

Developer evidence and a replayable package. Independent acceptance, 001B, Veil and CSLib are all outside this run.
