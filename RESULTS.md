# RESULTS.md — zig-stdlib-allocator-lifetime-footgun-lab

## Run summary

- Python: 3.12.3
- Platform: Linux-6.17.0-1009-aws-x86_64-with-glibc2.39
- Zig bin: /home/ubuntu/.local/zig/zig
- Zig version: 0.14.0
- Cases: 50
- Methods: 16
- Result rows: 800
- Wall time: 316.078s

## Correctness counts

- compile pass: 86
- compile error expected: 0
- compile error unexpected: 14
- run pass: 0
- run fail: 71
- expected nonzero leak detected: 4
- expected oom observed: 0
- timeout count: 81
- api changed count: 0
- context only count: 6
- not run count: 597
- zig not found count: 0

## Scorecard (by category)

Categories present: arena_context, fallback_context, fixed_buffer_context, hn_context, leak_context, lifetime_context, oom_context, safety_scope, stdlib_probe, version_probe

## Commands

```
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
ZIG_ALLOW_SYSTEM=1 python3 run_lab.py  # zig at /home/ubuntu/.local/zig/zig (outside workspace, allowed via ZIG_ALLOW_SYSTEM)
```
