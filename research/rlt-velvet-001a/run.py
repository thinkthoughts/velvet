"""RLT-VELVET-001A harness. Builds the pinned upstream tree in WORK, runs every registered case, writes OUT.

python3 run.py --repo CLONE --work EMPTY_DIR --out OUT_DIR --lean-bin TOOLCHAIN/bin [--wrap CMD]

--wrap is put in front of every Lean and Lake command, e.g. a script that drops privileges and network.
OUT/results.json holds verdicts only and should be identical between runs; OUT/run.json holds times and host facts.
"""
import argparse
import json
import os
import pathlib
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import domain  # noqa: E402
import reference  # noqa: E402
import seal  # noqa: E402

REG = json.loads((HERE / "registry.json").read_text())
PIN, BUD = REG["pin"], REG["budgets"]
UPSTREAM = "https://github.com/verse-lab/velvet"
PLAUSIBLE = "https://github.com/leanprover-community/plausible"
STD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
SELECTED_FILES = ["Velvet.Examples.Loops", "Velvet.Examples.StateT"]

ap = argparse.ArgumentParser()
for a in ("repo", "work", "out", "lean-bin"):
    ap.add_argument("--" + a, required=True, type=lambda s: pathlib.Path(s).resolve())
ap.add_argument("--wrap", default="")
args = ap.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
(args.out / "logs").mkdir(exist_ok=True)
(args.out / "exec").mkdir(exist_ok=True)
args.work.mkdir(parents=True, exist_ok=True)
base, scratch = args.work / "base", args.work / "scratch"
if base.exists():
    sys.exit(f"{base} exists: use an empty --work directory")
scratch.mkdir()

env = dict(os.environ, PATH=f"{args.lean_bin}:{os.environ['PATH']}")
steps, results = [], dict(id=REG["id"], pin=PIN, baseline={}, selected={}, controls={}, harness_controls={})


def disk_free_gib():
    return shutil.disk_usage(args.work).free / 2**30


def run(name, cmd, timeout, stdin=None, lean=True, cwd=None):
    """Run one command, keep its log, return (exit code or 'TIMEOUT', stdout)."""
    if disk_free_gib() < BUD["min_free_disk_gib"]:
        sys.exit("STOP: free disk is below the registered floor")
    full = (shlex.split(args.wrap) if lean else []) + [str(c) for c in cmd]
    t0 = time.time()
    with tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fi:
        if stdin is not None:
            fi.write(stdin.encode())
            fi.seek(0)
        p = subprocess.Popen(full, stdin=fi, stdout=fo, stderr=subprocess.STDOUT,
                             cwd=cwd or base, env=env, start_new_session=True)
        code, usage = None, None
        while code is None:
            pid, st, usage = os.wait4(p.pid, os.WNOHANG)
            if pid:
                code = os.waitstatus_to_exitcode(st)
            elif time.time() - t0 > timeout:
                os.killpg(p.pid, signal.SIGKILL)
                _, _, usage = os.wait4(p.pid, 0)
                code = "TIMEOUT"
            else:
                time.sleep(0.02)
        p.returncode = 0
        fo.seek(0)
        text = fo.read().decode(errors="replace")
    (args.out / "logs" / f"{name}.log").write_text(text.replace(str(args.work), "$WORK"))
    steps.append(dict(step=name, command=shlex.join(full).replace(str(args.work), "$WORK"), exit=code,
                      seconds=round(time.time() - t0, 2), peak_rss_mib=round(usage.ru_maxrss / 1024)))
    print(f"[{name}] exit {code} {steps[-1]['seconds']}s", flush=True)
    return code, text


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd or args.repo, check=True, text=True, capture_output=True).stdout.strip()


def verdict(ok, **detail):
    return dict(status="PASS" if ok else "FAIL", **detail)


def put(source_text, name):
    p = scratch / f"{name}.lean"
    p.write_text(source_text)
    return p


# ---------------------------------------------------------------- Lean messages

def lean_json(name, path):
    code, text = run(name, ["lake", "env", "lean", "--json", path], BUD["file_timeout_s"])
    msgs = [json.loads(line) for line in text.splitlines() if line.startswith("{")]
    return code, msgs


def axioms_of(msgs):
    out = {}
    for m in msgs:
        if g := re.match(r"'(.+)' depends on axioms: \[(.*)\]", m["data"], re.S):
            out[g[1]] = sorted(x.strip() for x in g[2].split(","))
        elif g := re.match(r"'(.+)' does not depend on any axioms", m["data"]):
            out[g[1]] = []
    return out


# ---------------------------------------------------------------- execution against the reference

def compare(family, cases, lines):
    """Mismatches between recorded results and the reference, plus the tester's verdict per case."""
    bad, testers = [], []
    if len(lines) != len(cases):
        return None, None
    for case, line in zip(cases, lines):
        key, got, tester = line.split("\t")
        want = reference.REFERENCE[family](case)
        if key != domain.encode(family, case):
            return None, None
        testers.append(tester)
        if got != want:
            bad.append(dict(case=key, got=got, want=want))
    return bad, testers


def execute(name, family, source_text):
    cases, _ = domain.CASES[family]()
    path = put(source_text + (HERE / f"lean/drivers/{family}.lean").read_text(), name + "_exec")
    stdin = "".join(domain.encode(family, c) + "\n" for c in cases)
    code, text = run(name + "_exec", ["lake", "env", "lean", "--run", path], BUD["file_timeout_s"], stdin=stdin)
    (args.out / "exec" / f"{name}.tsv").write_text(text)
    lines = text.splitlines()
    return code, cases, lines


def outside(name, family, case):
    """Is the case outside the written precondition? Stated here in Python, per subject."""
    if family == "array":
        size = len(case[1])
        return {"S1": size == 0, "C02": size == 0, "C10": size <= 1, "C11": True}.get(name, False)
    if family == "inc":
        return case[1] != case[2]
    return False


def tally(testers):
    return {k: testers.count(k) for k in ("pass", "fail", "discard")}


# ================================================================ baseline

t_start = time.time()
git_out = subprocess.run(["git", "clone", "-q", str(args.repo), str(base)], capture_output=True, text=True)
assert git_out.returncode == 0, git_out.stderr
git("checkout", "-q", "--detach", PIN["commit"], cwd=base)
assert git("rev-parse", "HEAD^{tree}", cwd=base) == PIN["tree"], "tree differs from the pin"
assert (base / "lean-toolchain").read_text().strip() == PIN["toolchain"]

manifest = json.loads((base / "lake-manifest.json").read_text())["packages"]
results["baseline"]["B3"] = verdict([(p["name"], p["rev"]) for p in manifest] == [("plausible", PIN["plausible"])],
                                    packages=[p["name"] for p in manifest])

heads = git("ls-remote", UPSTREAM, "refs/heads/main").split()
subprocess.run(["git", "fetch", "-q", UPSTREAM, "main"], cwd=base, check=True)
contains = subprocess.run(["git", "merge-base", "--is-ancestor", PIN["commit"], "FETCH_HEAD"], cwd=base).returncode == 0
fork_main = git("rev-parse", "origin/main")
results["baseline"]["B4"] = verdict(contains and fork_main == PIN["commit"], upstream_contains_pin=contains,
                                    fork_main_equals_pin=fork_main == PIN["commit"])
changed = git("diff", "--name-only", PIN["commit"], "HEAD").splitlines()
stray = [f for f in changed if not f.startswith(("plans/", "research/"))]
results["baseline"]["B5"] = verdict(not stray, stray=stray)

pkg = base / ".lake/packages/plausible"
subprocess.run(["git", "clone", "-q", PLAUSIBLE, str(pkg)], check=True)
git("checkout", "-q", "--detach", PIN["plausible"], cwd=pkg)
if args.wrap:  # the wrapped user owns the build tree, as Lake's git checks require
    owner = subprocess.run([*shlex.split(args.wrap), "id", "-u"], check=True, text=True, capture_output=True).stdout.strip()
    subprocess.run(["chown", "-R", owner, str(args.work)], check=True)

_, version = run("lean-version", ["lean", "--version"], 60)
code, text = run("build-root", ["lake", "build"], BUD["build_timeout_s"])
results["baseline"]["B1"] = verdict(code == 0, exit=code, warnings=len(re.findall(r"^warning:", text, re.M)))
code, text = run("build-examples", ["lake", "build", "Examples"], BUD["build_timeout_s"])
srcs = sorted(p.relative_to(base).with_suffix("").as_posix() for p in (base / "Velvet/Examples").rglob("*.lean"))
missing = [s for s in srcs if not (base / ".lake/build/lib/lean" / (s + ".olean")).exists()]
results["baseline"]["B2"] = verdict(code == 0 and not missing, exit=code, example_files=len(srcs), missing=missing,
                                    warnings=len(re.findall(r"^warning:", text, re.M)),
                                    warning_files=sorted(set(re.findall(r"^warning: (\S+?\.lean)", text, re.M))),
                                    uses_sorry=len(re.findall(r"declaration uses .sorry", text)))
if results["baseline"]["B1"]["status"] != "PASS" or results["baseline"]["B2"]["status"] != "PASS":
    (args.out / "results.json").write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    sys.exit("BLOCKED: the baseline build did not pass, so no contract or control was run")
if not (args.lean_bin / "leanchecker").exists():
    results["baseline"]["B6"] = dict(status="UNSUPPORTED")
else:
    code, text = run("leanchecker", ["lake", "env", "leanchecker", *SELECTED_FILES], BUD["file_timeout_s"])
    results["baseline"]["B6"] = verdict(code == 0, exit=code, kernel="same Lean kernel")

# ================================================================ four selected contracts

code, msgs = lean_json("statements", put((HERE / "lean/Statements.lean").read_text(), "Statements"))
ax = axioms_of(msgs)
errors = [m for m in msgs if m["severity"] == "error"]
types = {m["data"].split(" :", 1)[0]: m["data"] for m in msgs if ".spec : " in m["data"]}
(args.out / "spec_types.txt").write_text("\n\n".join(types.values()) + "\n")
s2_lines = None
for s in REG["selected"]:
    sid, decl, fam = s["id"], s["declaration"], s["family"]
    spec_ax, plain_ax = ax.get(decl + ".spec"), ax.get(f"RLT.Velvet001A.{sid}")
    code_x, cases, lines = execute(sid, fam, (HERE / f"lean/subjects/{sid}.lean").read_text())
    if sid == "S2":
        s2_lines = lines
    bad, testers = compare(fam, cases, lines)
    expected = ["discard" if outside(sid, fam, c) else "pass" for c in cases]
    out_pre = expected.count("discard")
    checks = dict(
        a=verdict(code == 0 and not errors and decl.split(".")[-1] + ".spec" in types),
        b=verdict(spec_ax is not None and set(spec_ax) <= STD_AXIOMS, axioms=spec_ax),
        c=verdict(code == 0 and plain_ax is not None and set(plain_ax) <= STD_AXIOMS, axioms=plain_ax),
        d=verdict(code_x == 0 and bad == [], cases=len(cases), outside_precondition=out_pre,
                  mismatches=None if bad is None else len(bad), witnesses=(bad or [])[:3]),
        e=verdict(testers == expected, tester=testers and tally(testers)))
    results["selected"][sid] = dict(declaration=decl, status="PASS" if all(c["status"] == "PASS" for c in checks.values())
                                    else "FAIL", checks=checks)

# ================================================================ controls

ELAB_REASON = dict(C13="missing a `signals` clause", C17="requires a `decreasing` clause")
for c in REG["controls"]:
    cid, fam, want = c["id"], c["family"], c["expect"]
    src = (HERE / f"lean/controls/{cid}.lean").read_text()
    path = put(src, cid)
    code, msgs = lean_json(cid, path)
    errors = [m for m in msgs if m["severity"] == "error"]
    got = dict(elab="ACCEPT", proof="NOT_RUN", reference="NOT_RUN", tester="NOT_RUN")
    detail = {}
    if want["elab"] == "REJECT":
        hit = code == 1 and len(errors) == 1 and ELAB_REASON[cid] in errors[0]["data"]
        got["elab"] = "REJECT" if hit else "UNEXPECTED"
        detail["error"] = errors[0]["data"].splitlines()[0] if errors else None
    else:
        head = src.split("-- PROOF")[0] + "\nend RLT.Case\n"
        # the program part alone must elaborate cleanly, so a failed proof is not a build failure
        code_p, msgs_p = lean_json(cid + "_program", put(head, cid + "_program"))
        if code_p != 0 or any(m["severity"] == "error" for m in msgs_p):
            got["elab"] = "UNEXPECTED"
        axs = axioms_of(msgs).get("RLT.Case.prog.spec")
        detail["axioms"] = axs
        if code == 0 and axs is not None and set(axs) <= STD_AXIOMS:
            got["proof"] = "ACCEPT"
        elif code == 0 and axs and "sorryAx" in axs:
            got["proof"] = "ACCEPT_WITH_SORRY"
        elif code == 1 and errors and all(m["data"].startswith("`finish` failed") for m in errors):
            got["proof"] = "REJECT"
            detail["undischarged_clauses"] = [src.splitlines()[m["pos"]["line"] - 1].strip() for m in errors]
        else:
            got["proof"] = "UNEXPECTED"
        if fam == "diverge":
            p = put(head + (HERE / "lean/drivers/diverge.lean").read_text(), cid + "_exec")
            code_x, text = run(cid + "_exec", ["lake", "env", "lean", "--run", p], BUD["nonreturn_bound_s"])
            got["reference"] = "NO_RETURN" if "started" in text and "returned" not in text else "UNEXPECTED"
            detail["execution"] = code_x if code_x == "TIMEOUT" else f"exit {code_x}"
        elif want["reference"] != "NOT_RUN":
            code_x, cases, lines = execute(cid, fam, head)
            bad, testers = compare(fam, cases, lines)
            if code_x == 0 and bad is not None:
                inside = [i for i, k in enumerate(cases) if not outside(cid, fam, k)]
                got["reference"] = "DISAGREE" if bad else "AGREE"
                n = tally(testers)
                discards_ok = all((testers[i] == "discard") == outside(cid, fam, k) for i, k in enumerate(cases))
                if not inside:
                    got["tester"] = "ALL_DISCARD" if n["discard"] == len(cases) else "UNEXPECTED"
                elif not discards_ok:
                    got["tester"] = "UNEXPECTED"
                elif n["fail"]:
                    got["tester"] = "SOME_FAIL"
                elif n["discard"] and fam != "inc":
                    got["tester"] = "PASS_AND_DISCARD"
                else:
                    got["tester"] = "ALL_PASS"
                detail.update(cases=len(cases), mismatches=len(bad), witnesses=bad[:3], tester=n)
            else:
                got["reference"] = got["tester"] = "UNEXPECTED"
    results["controls"][cid] = dict(title=c["title"], status="PASS" if got == want else "FAIL", expected=want,
                                    observed=got, detail=detail)

# ================================================================ harness controls

cases, _ = domain.CASES["array"]()
flipped = list(s2_lines)
k, g, t = flipped[100].split("\t")
flipped[100] = "\t".join([k, "some false" if g == "some true" else "some true", t])
bad, _ = compare("array", cases, flipped)
results["harness_controls"]["H1"] = verdict(bad is not None and len(bad) == 1 and bad[0]["case"] == k)

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    shutil.copy(HERE / "registry.json", d / "registry.json")
    seal.write(d)
    clean = seal.verify(d) == []
    raw = bytearray((d / "registry.json").read_bytes())
    raw[10] ^= 1
    (d / "registry.json").write_bytes(raw)
    results["harness_controls"]["H2"] = verdict(clean and seal.verify(d) == ["registry.json"])

code, msgs = lean_json("H3", put((HERE / "lean/FalseStatement.lean").read_text(), "H3"))
errs = [m["data"].splitlines()[0] for m in msgs if m["severity"] == "error"]
results["harness_controls"]["H3"] = verdict(code == 1 and errs == ["Type mismatch"], errors=errs)

# ================================================================ diagnostics (added after registration, see AMENDMENTS.md; never counted)

diag = {}
for name, argv in (("D1_velvet", ["unused", "tester", "upstream-spin", "used"]), ("D2_plain_lean", [""])):
    p = put((HERE / f"lean/diagnostics/{name}.lean").read_text(), name)
    code, msgs = lean_json(name, p)
    entry = dict(elaborates=code == 0, axioms=axioms_of(msgs), runs={})
    for a in argv:
        code_x, text = run(f"{name}_{a or 'main'}", ["lake", "env", "lean", "--run", p, *([a] if a else [])],
                           BUD["nonreturn_bound_s"])
        shown = [line for line in text.splitlines() if line.startswith("returned")]
        entry["runs"][a or "main"] = shown[0] if shown else str(code_x)
    diag[name] = entry
results["diagnostics_not_counted"] = diag

# ================================================================ summary

checks = {}
for group in ("baseline", "selected", "controls", "harness_controls"):
    for k, v in results[group].items():
        checks[k] = v["status"]
results["summary"] = {s: sorted(k for k, v in checks.items() if v == s) for s in sorted(set(checks.values()))}
results["developer_verdict"] = "DEVELOPER PASS" if set(checks.values()) == {"PASS"} else "DEVELOPER FAIL OR PARTIAL"
(args.out / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
used = sum(f.stat().st_size for f in args.work.rglob("*") if f.is_file() and not f.is_symlink()) / 2**30
mem = re.search(r"MemTotal:\s+(\d+)", pathlib.Path("/proc/meminfo").read_text())
(args.out / "run.json").write_text(json.dumps(dict(
    candidate=dict(commit=git("rev-parse", "HEAD"), tree=git("rev-parse", "HEAD^{tree}"),
                   dirty=bool(git("status", "--porcelain"))),
    host=dict(arch=platform.machine(), kernel=platform.release(), cpus=os.cpu_count(),
              memory_gib=round(int(mem[1]) / 2**20, 1), python=platform.python_version()),
    lean=version.strip(), upstream_main_at_run=heads[0], wrap=args.wrap, total_seconds=round(time.time() - t_start, 1),
    workspace_gib=round(used, 2), free_disk_gib=round(disk_free_gib(), 1), steps=steps), indent=1) + "\n")
print(json.dumps(results["summary"]))
print(results["developer_verdict"])
sys.exit(results["developer_verdict"] != "DEVELOPER PASS")
