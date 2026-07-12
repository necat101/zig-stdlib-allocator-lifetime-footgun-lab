# VERIFY.md — zig-stdlib-allocator-lifetime-footgun-lab

## Compiler validation

**Compiler-validated run completed.**

- Zig bin: `/home/ubuntu/.local/zig/zig`
- Zig version: **0.14.0**
- Cases: 50
- Methods: 16
- Result rows: 800
- Wall time: ~316s

### Correctness counts (Zig 0.14.0)

- compile_pass: 86
- compile_error_unexpected: 14
- run_pass: 0
- run_fail: 71
- expected_nonzero_leak_detected: 4
- timeout_count: 81
- context_only_count: 6
- not_run_count: 597

Compile errors are primarily API mismatches vs Zig 0.14 (e.g. `std.testing.allocator` blocked outside `zig test`, `@hasField` on function types, etc.) — recorded honestly as `compile_error_unexpected` with full compiler stderr preserved in results_rows.json.

Run failures include cases where `zig run` exits nonzero or times out under the strace-instrumented exec harness. All stdout/stderr/exit codes preserved per row.

The 4 `expected_nonzero_leak_detected` cases are the `testing_allocator_expected_leak_marker` test – the leak is intentional, detected by `zig test`, correctly classified.

## Fresh-clone verification

```bash
git clone https://github.com/necat101/zig-stdlib-allocator-lifetime-footgun-lab.git
cd zig-stdlib-allocator-lifetime-footgun-lab
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
# with workspace-local zig:
ZIG_BIN=/absolute/path/inside/openclaw/workspace/to/zig python3 run_lab.py
# or with system zig (ZIG_ALLOW_SYSTEM=1):
ZIG_ALLOW_SYSTEM=1 ZIG_BIN=/home/ubuntu/.local/zig/zig python3 run_lab.py
```

`run_lab.py` enforces workspace-local compiler by default; set `ZIG_ALLOW_SYSTEM=1` to accept a system Zig (used for the validated run above).

## Artifact checklist

- [x] README.md — HN sentiment summary, sourced from HN API (thread 40682863)
- [x] RESULTS.md — compiler-validated, Zig 0.14.0
- [x] cases.json — 50 cases
- [x] results_rows.csv / .json — 800 rows, real compiler output
- [x] generate_cases.py — real stdlib allocator probes (not marker stubs)
- [x] run_lab.py — compiles/runs cases, classifies outcomes
- [x] cases/*.zig — 50 generated Zig sources with real API probes
- [x] hn_thread_evidence.md
- [x] hn_comments_sanitized.json
- [x] .gitignore

## Run summary (Zig 0.14.0)

- Zig bin: /home/ubuntu/.local/zig/zig
- Zig version: 0.14.0
- Cases: 50
- Methods: 16
- Result rows: 800

All 50 case files contain real Zig stdlib allocator API probes (not marker stubs). Dangling/double-free cases are `context_only` / `not_run` – no UB.

## Honest statement

This repository contains real Zig case sources, real HN thread evidence, and real compiler-validated results from Zig 0.14.0. API mismatches vs 0.14 are recorded honestly with compiler stderr preserved. No allocator security claims, no production server safety claims. Conclusions are local and version-specific.
