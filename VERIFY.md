# VERIFY.md — zig-stdlib-allocator-lifetime-footgun-lab

## Fresh-clone verification

A workspace-local portable Zig compiler was **NOT found** after a bounded search, so fresh-clone compiler validation was not performed.

The repository contains:
- Real generated Zig case sources (50 files in `cases/`)
- `cases.json` with expected observations
- `generate_cases.py` + `run_lab.py` with workspace-local compiler enforcement
- `RESULTS.md`, `results_rows.csv`, `results_rows.json` with honest `zig_not_found` skip artifacts
- `hn_thread_evidence.md` + `hn_comments_sanitized.json` (HN thread 40682863)
- `README.md` with HN sentiment summary

To verify with a real Zig compiler once one is available inside the OpenClaw workspace:

```bash
git clone https://github.com/necat101/zig-stdlib-allocator-lifetime-footgun-lab.git
cd zig-stdlib-allocator-lifetime-footgun-lab
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
ZIG_BIN=/absolute/path/inside/openclaw/workspace/to/zig python3 run_lab.py
```

`run_lab.py` rejects a `ZIG_BIN` outside the OpenClaw workspace.

## Artifact checklist

- [x] README.md — with HN sentiment summary, sourced from HN API
- [x] RESULTS.md — honest zig_not_found skip counts
- [x] cases.json — 50 cases
- [x] results_rows.csv / .json — 800 rows, all zig_not_found
- [x] generate_cases.py
- [x] run_lab.py — workspace-local compiler enforcement
- [x] cases/*.zig — 50 generated Zig sources
- [x] hn_thread_evidence.md
- [x] hn_comments_sanitized.json
- [x] .gitignore

## Run counts (zig_not_found scaffold)

- Zig bin: zig_not_found
- Zig version: zig_not_found
- Cases: 50
- Methods: 16
- Result rows: 800
- compile_pass: 0
- run_pass: 0
- zig_not_found_count: 800
- expected_nonzero_leak_detected: 0
- expected_oom_observed: 0
- api_changed_count: 0

All rows honestly marked `zig_not_found`. No fake compiler output.

## Zig compiler search (recorded by run_lab.py)

Searched inside `/home/ubuntu/.openclaw/workspace` only:

- ZIG_BIN env: (not set)
- workspace_path: ./zig/zig — not found
- workspace_path: ./zig.exe — not found
- workspace_path: ./tools/zig/zig — not found
- workspace_path: ./tools/zig/zig.exe — not found
- workspace_path: ./.tools/zig/zig — not found
- workspace_path: ./.tools/zig/zig.exe — not found
- bounded find (depth ≤3): no zig binary found
- command -v zig: (none inside workspace)

A system Zig exists at `/home/ubuntu/.local/zig/zig` (outside the OpenClaw workspace) — rejected per lab rules.

## Honest statement

This repository is an auditable scaffold with real case sources and real HN thread evidence. It is **NOT** compiler-validated. No allocator security claims, no production server safety claims, no leak-free claims. Conclusions are local and version-specific only, once a workspace-local compiler is available.
