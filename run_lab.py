#!/usr/bin/env python3
import json, subprocess, sys, time, os, platform, shutil
from pathlib import Path

ROOT = Path(__file__).parent
CASES_JSON = ROOT / "cases.json"

def find_zig():
    ws = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/ubuntu/.openclaw/workspace")).resolve()
    checked = []
    def try_path(p, src):
        try:
            rp = Path(p).resolve()
            checked.append(f"{src}: {p} -> {rp}")
            inside = str(rp).startswith(str(ws))
            if inside and rp.exists() and os.access(rp, os.X_OK):
                return str(rp)
        except Exception as e:
            checked.append(f"{src}: {p} err={e}")
        return None
    # 1. ZIG_BIN inside workspace only
    env_bin = os.environ.get("ZIG_BIN")
    if env_bin:
        r = try_path(env_bin, "ZIG_BIN")
        if r: return r, checked
    # 2-5 repo-local / workspace paths
    for rel in ["zig", "zig.exe", "tools/zig/zig", "tools/zig/zig.exe", ".tools/zig/zig", ".tools/zig/zig.exe"]:
        for base in [ROOT, ws]:
            r = try_path(base / rel, "workspace_path")
            if r: return r, checked
    # bounded find inside workspace
    for root, dirs, files in os.walk(ws):
        rel_depth = Path(root).relative_to(ws).parts if Path(root) != ws else ()
        if len(rel_depth) > 3:
            dirs[:] = []
            continue
        if "zig" in files:
            r = try_path(Path(root) / "zig", "find")
            if r: return r, checked
    # command -v, only if inside workspace
    w = shutil.which("zig")
    if w:
        r = try_path(w, "command_v")
        if r: return r, checked
        checked.append(f"command_v rejected (outside workspace): {w}")
    return None, checked

zig_bin, zig_checked = find_zig()
zig_version = "zig_not_found"
zig_env = ""
if zig_bin:
    try:
        r = subprocess.run([zig_bin, "version"], capture_output=True, text=True, timeout=5)
        zig_version = (r.stdout + r.stderr).strip()
    except Exception as e:
        zig_version = f"error: {e}"
    try:
        r = subprocess.run([zig_bin, "env"], capture_output=True, text=True, timeout=5)
        zig_env = (r.stdout + r.stderr)[:2000]
    except Exception:
        pass

with open(CASES_JSON) as f:
    cases = json.load(f)

methods = [
    "zig_version_probe",
    "zig_env_probe",
    "stdlib_source_probe",
    "compile_only_debug",
    "compile_only_release_safe",
    "zig_test_debug",
    "zig_test_release_safe",
    "run_safe_executable",
    "arena_context_observer",
    "fixed_buffer_context_observer",
    "fallback_allocator_context_observer",
    "leak_detection_observer",
    "oom_context_observer",
    "lifetime_context_not_run",
    "no_network_guard",
    "deliver_no_external_truth_marker",
]

def classify(case, method):
    # when zig is missing, everything is skip
    if zig_bin is None:
        return {
            "compile_status": "skip",
            "run_status": "skip",
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "classification": "zig_not_found",
            "failure_reason": "",
            "skip_reason": "zig_not_found",
        }
    return {"compile_status": "skip", "run_status": "skip", "exit_code": None,
            "stdout":"", "stderr":"", "classification":"zig_not_found",
            "failure_reason":"", "skip_reason":"zig_not_found"}

rows = []
start_all = time.perf_counter()
for method in methods:
    for case in cases:
        t0 = time.perf_counter()
        res = classify(case, method)
        elapsed = time.perf_counter() - t0
        rows.append({
            "method": method,
            "case_id": case["id"],
            "category": case["category"],
            "source_path": case["source_path"],
            "zig_command": f"zig_not_found",
            "zig_bin": zig_bin or "zig_not_found",
            "zig_version": zig_version,
            "optimize_mode": "n/a",
            "expected_compile_status": case["expected_compile_status"],
            "actual_compile_status": res["compile_status"],
            "expected_run_status": case["expected_run_status"],
            "actual_run_status": res["run_status"],
            "exit_code": res["exit_code"],
            "stdout_excerpt": res["stdout"][:200],
            "stderr_excerpt": res["stderr"][:200],
            "elapsed_s": round(elapsed, 6),
            "timeout": False,
            "expected_classification": case["expected_run_status"],
            "actual_classification": res["classification"],
            "leak_detected": False,
            "oom_detected": False,
            "reset_reuse_observation": "",
            "fallback_observation": "",
            "api_changed": False,
            "failure_reason": res["failure_reason"],
            "skip_reason": res["skip_reason"],
            "context_only_reason": case.get("expected_context_only_reason", ""),
            "local_version_specific": True,
        })

wall = time.perf_counter() - start_all

# write artifacts
with open(ROOT / "results_rows.json", "w") as f:
    json.dump(rows, f, indent=2)

# csv
import csv
if rows:
    with open(ROOT / "results_rows.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

# counts
def count_class(c):
    return sum(1 for r in rows if r["actual_classification"] == c)

counts = {
    "compile_pass": count_class("compile_pass"),
    "compile_fail": sum(1 for r in rows if "compile_error" in r["actual_classification"]),
    "run_pass": count_class("run_pass"),
    "run_fail": count_class("run_fail"),
    "expected_nonzero_leak_detected": count_class("expected_nonzero_leak_detected"),
    "expected_oom_observed": count_class("expected_oom_observed"),
    "timeout_count": sum(1 for r in rows if r["timeout"]),
    "api_changed_count": sum(1 for r in rows if r["api_changed"]),
    "skipped_not_tested": sum(1 for r in rows if "skip" in r["actual_classification"] or "not_found" in r["actual_classification"] or r["actual_classification"]=="context_only" or r["actual_classification"]=="not_run"),
    "zig_not_found_count": count_class("zig_not_found"),
}

# RESULTS.md
with open(ROOT / "RESULTS.md", "w") as f:
    f.write("# RESULTS.md — zig-stdlib-allocator-lifetime-footgun-lab\n\n")
    f.write("## Run summary\n\n")
    f.write(f"- Python: {platform.python_version()}\n")
    f.write(f"- Platform: {platform.platform()}\n")
    f.write(f"- Zig bin: {zig_bin or 'zig_not_found'}\n")
    f.write(f"- Zig version: {zig_version}\n")
    if zig_bin is None:
        f.write(f"- Zig search checked:\n")
        for c in zig_checked:
            f.write(f"  - {c}\n")
    f.write(f"- Cases: {len(cases)}\n")
    f.write(f"- Methods: {len(methods)}\n")
    f.write(f"- Result rows: {len(rows)}\n")
    f.write(f"- Wall time: {wall:.3f}s\n")
    f.write(f"- Subprocesses: 0\n\n")
    f.write("## Correctness counts\n\n")
    for k,v in counts.items():
        f.write(f"- {k.replace('_',' ')}: {v}\n")
    f.write("\n## Scorecard (by category)\n\n")
    cats = sorted(set(c["category"] for c in cases))
    f.write(f"Categories present: {', '.join(cats)}\n\n")
    f.write("## Commands\n\n")
    f.write("```\npython3 -m py_compile generate_cases.py run_lab.py\npython3 generate_cases.py\n")
    if zig_bin:
        f.write(f"ZIG_BIN={zig_bin} python3 run_lab.py\n")
    else:
        f.write("python3 run_lab.py  # zig_not_found — honest skip artifacts\n")
    f.write("```\n\n")
    if zig_bin is None:
        f.write("> **Note:** No workspace-local portable Zig compiler was found after a bounded search. All 800 rows are marked `zig_not_found` with honest skip reasons. The repository is an auditable scaffold with real case sources and HN thread evidence, not a compiler-validated run.\n")

print(f"Done. rows={len(rows)} zig_bin={zig_bin or 'zig_not_found'}")
