# RESULTS.md — zig-stdlib-allocator-lifetime-footgun-lab

## Run summary

- Python: 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- Zig bin: zig_not_found
- Zig version: zig_not_found
- Zig search checked:
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/zig -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig -> /home/ubuntu/.openclaw/workspace/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/zig.exe -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/zig.exe
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig.exe -> /home/ubuntu/.openclaw/workspace/zig.exe
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/tools/zig/zig -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/tools/zig/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/tools/zig/zig -> /home/ubuntu/.openclaw/workspace/tools/zig/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/tools/zig/zig.exe -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/tools/zig/zig.exe
  - workspace_path: /home/ubuntu/.openclaw/workspace/tools/zig/zig.exe -> /home/ubuntu/.openclaw/workspace/tools/zig/zig.exe
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/.tools/zig/zig -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/.tools/zig/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/.tools/zig/zig -> /home/ubuntu/.openclaw/workspace/.tools/zig/zig
  - workspace_path: /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/.tools/zig/zig.exe -> /home/ubuntu/.openclaw/workspace/zig-stdlib-allocator-lifetime-footgun-lab/.tools/zig/zig.exe
  - workspace_path: /home/ubuntu/.openclaw/workspace/.tools/zig/zig.exe -> /home/ubuntu/.openclaw/workspace/.tools/zig/zig.exe
- Cases: 50
- Methods: 16
- Result rows: 800
- Wall time: 0.003s
- Subprocesses: 0

## Correctness counts

- compile pass: 0
- compile fail: 0
- run pass: 0
- run fail: 0
- expected nonzero leak detected: 0
- expected oom observed: 0
- timeout count: 0
- api changed count: 0
- skipped not tested: 800
- zig not found count: 800

## Scorecard (by category)

Categories present: arena_context, fallback_context, fixed_buffer_context, hn_context, leak_context, lifetime_context, oom_context, safety_scope, stdlib_probe, version_probe

## Commands

```
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
python3 run_lab.py  # zig_not_found — honest skip artifacts
```

> **Note:** No workspace-local portable Zig compiler was found after a bounded search. All 800 rows are marked `zig_not_found` with honest skip reasons. The repository is an auditable scaffold with real case sources and HN thread evidence, not a compiler-validated run.
