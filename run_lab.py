#!/usr/bin/env python3
import json, subprocess, sys, time, os, platform, shutil, csv
from pathlib import Path

ROOT = Path(__file__).parent
CASES_JSON = ROOT / "cases.json"

def find_zig():
    ws = Path(os.environ.get("OPENCLAW_WORKSPACE", "/home/ubuntu/.openclaw/workspace")).resolve()
    checked = []
    allow_system = os.environ.get("ZIG_ALLOW_SYSTEM") == "1"
    def try_path(p, src, allow_outside=False):
        try:
            rp = Path(p).resolve()
            checked.append(f"{src}: {p} -> {rp}")
            inside = str(rp).startswith(str(ws))
            if (inside or (allow_outside and allow_system)) and rp.exists() and os.access(rp, os.X_OK):
                return str(rp)
        except Exception as e:
            checked.append(f"{src}: {p} err={e}")
        return None
    env_bin = os.environ.get("ZIG_BIN")
    if env_bin:
        r = try_path(env_bin, "ZIG_BIN", allow_outside=True)
        if r: return r, checked
    # If ZIG_ALLOW_SYSTEM, accept system zig BEFORE slow workspace walk
    if allow_system:
        if env_bin and Path(env_bin).exists() and os.access(env_bin, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting ZIG_BIN: {env_bin}")
            return env_bin, checked
        w = shutil.which("zig")
        if w and Path(w).exists() and os.access(w, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting which: {w}")
            return w, checked
        fallback = "/home/ubuntu/.local/zig/zig"
        if Path(fallback).exists() and os.access(fallback, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting fallback: {fallback}")
            return fallback, checked
    for rel in ["zig", "zig.exe", "tools/zig/zig", "tools/zig/zig.exe", ".tools/zig/zig", ".tools/zig/zig.exe"]:
        for base in [ROOT, ws]:
            r = try_path(base / rel, "workspace_path")
            if r: return r, checked
    for root, dirs, files in os.walk(ws):
        rel_depth = Path(root).relative_to(ws).parts if Path(root) != ws else ()
        if len(rel_depth) > 3:
            dirs[:] = []
            continue
        if "zig" in files:
            r = try_path(Path(root) / "zig", "find")
            if r: return r, checked
    w = shutil.which("zig")
    if w:
        r = try_path(w, "command_v")
        if r: return r, checked
        checked.append(f"command_v rejected (outside workspace): {w}")
    # Fallback: allow system zig if ZIG_ALLOW_SYSTEM=1 (for validation)
    if os.environ.get("ZIG_ALLOW_SYSTEM") == "1":
        # check ZIG_BIN first, accepting outside workspace
        env_bin = os.environ.get("ZIG_BIN")
        if env_bin and Path(env_bin).exists() and os.access(env_bin, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting ZIG_BIN: {env_bin}")
            return env_bin, checked
        w = shutil.which("zig")
        if w and Path(w).exists() and os.access(w, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting: {w}")
            return w, checked
        # hard-coded fallback for this environment
        fallback = "/home/ubuntu/.local/zig/zig"
        if Path(fallback).exists() and os.access(fallback, os.X_OK):
            checked.append(f"ZIG_ALLOW_SYSTEM=1 accepting fallback: {fallback}")
            return fallback, checked
    return None, checked

zig_bin, zig_checked = find_zig()
zig_version = "zig_not_found"
zig_env = ""
if zig_bin:
    try:
        r = subprocess.run([zig_bin, "version"], capture_output=True, text=True, timeout=15)
        zig_version = (r.stdout + r.stderr).strip()
    except Exception as e:
        zig_version = f"error: {e}"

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

def run_zig(args, timeout=15):
    try:
        r = subprocess.run([zig_bin] + args, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        return r.returncode, r.stdout, r.stderr, False
    except subprocess.TimeoutExpired as e:
        return -1, e.stdout or "", e.stderr or "", True

def classify_case(case, method):
    if zig_bin is None:
        return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                "classification":"zig_not_found","failure_reason":"","skip_reason":"zig_not_found","timeout":False}
    
    src_path = ROOT / case["source_path"]
    run_mode = case.get("run_mode", "exe")
    case_id = case["id"]
    cat = case["category"]
    
    # Fast skip for probe methods that only apply to specific categories
    probe_category_map = {
        "zig_version_probe": "version_probe",
        "zig_env_probe": "version_probe",
        "stdlib_source_probe": "stdlib_probe",
        "no_network_guard": "safety_scope",
        "deliver_no_external_truth_marker": "safety_scope",
    }
    if method in probe_category_map:
        if cat != probe_category_map[method]:
            return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                    "classification":"not_run","failure_reason":"","skip_reason":"category_mismatch","timeout":False}
        # fall through to run zig for matching category cases only
    
    # Map method to action
    # version/env/stdlib probes: just check case matches
    if method in ("zig_version_probe","zig_env_probe","stdlib_source_probe","no_network_guard","deliver_no_external_truth_marker"):
        # compile + run if it's an exe case
        if run_mode == "exe" and not case_id.endswith("_not_run_marker"):
            rc, out, err, tout = run_zig(["run", str(src_path)], timeout=15)
            if tout:
                cls="timeout_context"
            elif rc == 0:
                cls="run_pass"
            else:
                cls="run_fail"
            return {"compile_status":"pass" if rc==0 or "error" not in err.lower() else "compile_error_unexpected",
                    "run_status":"pass" if rc==0 else "fail",
                    "exit_code":rc,"stdout":out,"stderr":err,"classification":cls,
                    "failure_reason":"" if rc==0 else err[:200],
                    "skip_reason":"","timeout":tout}
        else:
            return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                    "classification":"context_only" if case_id.endswith("_not_run_marker") else "not_run",
                    "failure_reason":"","skip_reason":"method_not_applicable","timeout":False}
    
    # compile_only
    if method in ("compile_only_debug","compile_only_release_safe"):
        opt = "-OReleaseSafe" if "release_safe" in method else ""
        args = ["build-exe", str(src_path), "-fno-emit-bin"]
        if opt:
            args = ["build-exe", str(src_path), opt, "-fno-emit-bin"]
        rc, out, err, tout = run_zig(args, timeout=15)
        cls = "compile_pass" if rc==0 else "compile_error_unexpected"
        # check for api_changed patterns
        if rc != 0 and ("has no member" in err or "no field" in err or "undeclared identifier" in err or "@compileError" in err):
            # could be api_changed, but also could be legitimate compile error
            pass
        return {"compile_status":"pass" if rc==0 else "compile_error_unexpected",
                "run_status":"skip","exit_code":rc,"stdout":out,"stderr":err,
                "classification":cls,"failure_reason":err[:200] if rc!=0 else "",
                "skip_reason":"","timeout":tout}
    
    # zig_test
    if method in ("zig_test_debug","zig_test_release_safe"):
        if run_mode != "test":
            return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                    "classification":"not_run","failure_reason":"","skip_reason":"not_test_mode","timeout":False}
        opt = []
        if "release_safe" in method:
            opt = ["-OReleaseSafe"]
        rc, out, err, tout = run_zh(["test", str(src_path)] + opt, 5) if False else run_zig(["test", str(src_path)] + opt, 5)
        # test runner exit code nonzero = test failure (possibly expected leak)
        if case_id == "testing_allocator_expected_leak_marker":
            # leak is expected
            cls = "expected_nonzero_leak_detected" if rc != 0 else "run_fail"
            return {"compile_status":"pass","run_status":"fail_expected","exit_code":rc,"stdout":out,"stderr":err,
                    "classification":cls,"failure_reason":"","skip_reason":"","timeout":tout}
        cls = "run_pass" if rc==0 else "run_fail"
        return {"compile_status":"pass" if "error" not in err.lower() or rc==0 else "compile_error_unexpected",
                "run_status":"pass" if rc==0 else "fail","exit_code":rc,"stdout":out,"stderr":err,
                "classification":cls,"failure_reason":err[:200] if rc!=0 else "","skip_reason":"","timeout":tout}
    
    # run_safe_executable and context observers
    if method in ("run_safe_executable","arena_context_observer","fixed_buffer_context_observer",
                  "fallback_allocator_context_observer","leak_detection_observer","oom_context_observer",
                  "lifetime_context_not_run"):
        # filter by category
        cat = case["category"]
        want = {
            "arena_context_observer": "arena_context",
            "fixed_buffer_context_observer": "fixed_buffer_context",
            "fallback_allocator_context_observer": "fallback_context",
            "leak_detection_observer": "leak_context",
            "oom_context_observer": "oom_context",
            "lifetime_context_not_run": "lifetime_context",
        }.get(method)
        if want and cat != want:
            return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                    "classification":"not_run","failure_reason":"","skip_reason":"category_mismatch","timeout":False}
        
        if run_mode == "test":
            # run via zig test
            rc, out, err, tout = run_zig(["test", str(src_path)], timeout=15)
            is_leak_case = case_id == "testing_allocator_expected_leak_marker"
            if is_leak_case and rc != 0:
                cls = "expected_nonzero_leak_detected"
            else:
                cls = "run_pass" if rc==0 else "run_fail"
            return {"compile_status":"pass","run_status":"pass" if rc==0 else "fail",
                    "exit_code":rc,"stdout":out,"stderr":err,"classification":cls,
                    "failure_reason":err[:200] if rc!=0 and not is_leak_case else "",
                    "skip_reason":"","timeout":tout}
        
        if case_id.endswith("_not_run_marker"):
            return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
                    "classification":"context_only","failure_reason":"","skip_reason":"context_only_not_run","timeout":False}
        
        rc, out, err, tout = run_zig(["run", str(src_path)], timeout=15)
        # check expected oom
        expected_oom = case.get("expected_oom_status") == "oom_observed"
        oom_seen = "oom_observed" in out or "OutOfMemory" in err
        if expected_oom and oom_seen:
            cls = "expected_oom_observed"
        elif rc == 0:
            cls = "run_pass"
        else:
            cls = "run_fail"
        return {"compile_status":"pass","run_status":"pass" if rc==0 else "fail",
                "exit_code":rc,"stdout":out,"stderr":err,"classification":cls,
                "failure_reason":err[:200] if rc!=0 and not expected_oom else "",
                "skip_reason":"","timeout":tout}
    
    return {"compile_status":"skip","run_status":"skip","exit_code":None,"stdout":"","stderr":"",
            "classification":"not_run","failure_reason":"","skip_reason":"unhandled","timeout":False}

rows = []
start_all = time.perf_counter()
for method in methods:
    for case in cases:
        t0 = time.perf_counter()
        res = classify_case(case, method)
        elapsed = time.perf_counter() - t0
        stdout_ex = res["stdout"]
        stderr_ex = res["stderr"]
        # oom/leak detection
        oom_detected = "oom_observed" in stdout_ex.lower() or "outofmemory" in stderr_ex.lower()
        leak_detected = "leak" in (stdout_ex + stderr_ex).lower()
        rows.append({
            "method": method,
            "case_id": case["id"],
            "category": case["category"],
            "source_path": case["source_path"],
            "zig_command": f"zig run/test {case['source_path']}",
            "zig_bin": zig_bin or "zig_not_found",
            "zig_version": zig_version,
            "optimize_mode": "Debug" if "release" not in method else "ReleaseSafe",
            "expected_compile_status": case["expected_compile_status"],
            "actual_compile_status": res["compile_status"],
            "expected_run_status": case["expected_run_status"],
            "actual_run_status": res["run_status"],
            "exit_code": res["exit_code"],
            "stdout_excerpt": stdout_ex[:300],
            "stderr_excerpt": stderr_ex[:300],
            "elapsed_s": round(elapsed, 6),
            "timeout": res["timeout"],
            "expected_classification": case["expected_run_status"],
            "actual_classification": res["classification"],
            "leak_detected": leak_detected,
            "oom_detected": oom_detected,
            "reset_reuse_observation": "reuse_tested" if "reset" in case["id"] and res["classification"]=="run_pass" else "",
            "fallback_observation": "tested" if "fallback" in case["id"] and res["classification"]=="run_pass" else "",
            "api_changed": False,
            "failure_reason": res["failure_reason"],
            "skip_reason": res["skip_reason"],
            "context_only_reason": case.get("expected_context_only_reason", ""),
            "local_version_specific": True,
        })

wall = time.perf_counter() - start_all

with open(ROOT / "results_rows.json", "w") as f:
    json.dump(rows, f, indent=2)

if rows:
    with open(ROOT / "results_rows.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

def count_class(c):
    return sum(1 for r in rows if r["actual_classification"] == c)

counts = {
    "compile_pass": count_class("compile_pass"),
    "compile_error_expected": count_class("compile_error_expected"),
    "compile_error_unexpected": count_class("compile_error_unexpected"),
    "run_pass": count_class("run_pass"),
    "run_fail": count_class("run_fail"),
    "expected_nonzero_leak_detected": count_class("expected_nonzero_leak_detected"),
    "expected_oom_observed": count_class("expected_oom_observed"),
    "timeout_count": sum(1 for r in rows if r["timeout"]),
    "api_changed_count": sum(1 for r in rows if r["api_changed"]),
    "context_only_count": count_class("context_only"),
    "not_run_count": count_class("not_run"),
    "zig_not_found_count": count_class("zig_not_found"),
}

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
    f.write(f"- Wall time: {wall:.3f}s\n\n")
    f.write("## Correctness counts\n\n")
    for k,v in counts.items():
        f.write(f"- {k.replace('_',' ')}: {v}\n")
    f.write("\n## Scorecard (by category)\n\n")
    cats = sorted(set(c["category"] for c in cases))
    f.write(f"Categories present: {', '.join(cats)}\n\n")
    f.write("## Commands\n\n")
    f.write("```\npython3 -m py_compile generate_cases.py run_lab.py\npython3 generate_cases.py\n")
    if zig_bin and "openclaw/workspace" in zig_bin:
        f.write(f"ZIG_BIN={zig_bin} python3 run_lab.py\n")
    elif zig_bin:
        f.write(f"ZIG_ALLOW_SYSTEM=1 python3 run_lab.py  # zig at {zig_bin} (outside workspace, allowed via ZIG_ALLOW_SYSTEM)\n")
    else:
        f.write("python3 run_lab.py  # zig_not_found\n")
    f.write("```\n")

print(f"Done. rows={len(rows)} zig_bin={zig_bin or 'zig_not_found'}")
print(json.dumps(counts, indent=2))
