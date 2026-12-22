# Amendments after registration

The registered cases, expectations, domains and budgets in `registry.json` are unchanged since commit `577625b`.

1. **First harness run was discarded.** Git refused the build tree because its owner was a different user, so every Lake command failed before reaching Lean. The harness now gives the build user its tree, and stops as BLOCKED when a baseline build fails.
2. **C16 did not meet its expectation in the first complete run.** It was registered as "does not return within 20 s" and it returned `some 0`. The expectation stands and C16 is reported as FAIL.
3. **Diagnostics D1 and D2 were added to explain C16.** They are exploratory, are reported under `diagnostics_not_counted`, and have no effect on the developer verdict.
