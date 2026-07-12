# zig-stdlib-allocator-lifetime-footgun-lab

A small local correctness and compiler-validation lab about Zig stdlib allocator footguns: `std.mem.Allocator`, `std.heap.ArenaAllocator`, `std.heap.FixedBufferAllocator`, `std.heap.DebugAllocator` (or version-equivalent), legacy `GeneralPurposeAllocator`, `std.testing.allocator`, `std.testing.FailingAllocator`, arena reset policies, FBA exhaustion/reuse, allocator composition, OOM propagation, leak reporting, retained-value lifetimes, and reset/deinit ordering.

**This is NOT a proof of Zig allocator safety.** It is a tiny reproducible lab turning an HN discussion into concrete compiler probes.

---

## Hacker News thread access

The Hacker News API (via the bundled `hackernews` CLI) was used to read thread **40682863** ("Leveraging Zig's Allocators", https://news.ycombinator.com/item?id=40682863) **before writing this README**. 

Sentiment summary below reflects the actual HN discussion, not just the linked article. See `hn_thread_evidence.md` and `hn_comments_sanitized.json` for auditable evidence.

---

## What Hacker News users were actually debating

The linked article (https://www.openmymind.net/Leveraging-Zigs-Allocators/) shows how an HTTP-style request loop can use an `ArenaAllocator`, reuse memory through arena reset policies, or combine a `FixedBufferAllocator` with an arena fallback.

The HN thread broadened significantly beyond the article:

**The missing `fba.reset()` correction.** Comment #40690367 (eknkc) pointed out that the final sample in the article needed an `fba.reset()` call between requests. The author (#40690715, latch) confirmed and fixed it. This exact "forgot to reset" footgun is why reset/deinit discipline is a lab case here.

**Explicit allocator injection was praised.** Multiple commenters liked that Zig makes allocators explicit parameters (`std.mem.Allocator`), rather than hiding them behind global state. eknkc (#40690367) called the opaque allocator system "great" and noted you can create "weird wrappers" — e.g. the stdlib JSON parser creates an arena for deserialization, returns a wrapper with a `deinit`, and accepts any upstream allocator (stack FBA, another arena, jemalloc wrapper, test allocator, etc.). lionkor (#40689856) contrasted this favorably with Rust's allocation-failure panics.

**Arenas simplify bulk cleanup, O(1) deinit came up.** keybored (#40690532) noted "Deinit in O(1) seems to be a big attraction of arenas." foota (#40690976) added that avoiding walking data structures to free individual nodes is maybe most important. The tradeoff: no per-object destructors, one bulk free.

**Retained values still require lifetime reasoning / cloning.** hinkley (#40690968) asked about JSON parsing: "When I read json I always end up holding onto values from some of the keys… I assume the receiver then has to know it has to clone all of those values, yes? That seems a little tricky." forrestthewoods (#40691961) replied: yes, the receiver needs to understand lifetimes — "If you parse a large JSON blob and wish to retain arbitrary key/values you have to understand how long they're valid for." An anonymous commenter (#40691005) noted you can pass the deserializer an allocator matching the desired object lifetime to avoid copying. saagarjha (#40700626) pushed back: "you're going to have to keep the allocator alive for the entire lifetime you use any data whatsoever from the JSON. Or clone it manually. Both seem like they largely negate any benefit you get from using it?"

**RAII / automatic destructors debate.** CyberDildonics (#40691004) asked "Why wouldn't this be better done with a class that takes care of its memory when it goes out of scope?" The reply (#40691010): "There are no automatically-invoked destructors in Zig." anonymoushn (#40692838): "I've stopped considering this sort of thing as a potential addition to the language because the BDFL doesn't like it. So realistically we must remember to write reset, or defer deinit, etc. This sort of case hurts a little, but people who are used to RAII will experience more pain in cases where they want to return the value or store it somewhere and some other code gains responsibility for deinitializing it eventually." pharrington (#40693655): "One of Zig's design goals is to have as little implicit behavior as possible." OskarS (#40697059) missed RAII value semantics for collections: "whenever you deal with collections where either the keys or values manages a resource… you have to consider lifetimes of the HashMap and the keys/values separately. A function like HashMap.put is sort of terrifying… very easy to create a memory leak."

**Reset/deinit placement matters – the article's bug is the proof.** The `fba.reset()` omission that eknkc caught is exactly the kind of lifetime bookkeeping error that RAII would prevent automatically. The lab includes `defer_reset_loop_order_marker` and `defer_deinit_scope_marker` cases because of this thread.

**Zeroing reclaimed memory: performance vs security argument.** gizmo (#40690220) raised: "arena memory is getting re-used without zeroing… With slight memory corruption freed memory from a previous request can end up leaking." KerrAvon (#40690471): "local heap allocators generally don't zero deallocated memory — that's a significant, unnecessary performance hit." jedisct1 (#40690601): "Zig allocators can be composed, so adding zeroization would be trivial." samatman (#40690890): "if you want to avoid that risk in Zig, you just write a ZeroOnFreeAllocator, which zeros out your memory when you free it. It's a drop in replacement." 10000truths (#40691479) benchmarked: zeroing 8KB is ~128 cycles / <70ns on a modern Xeon. celrod (#40691918) countered about cache pollution. toast0 (#40692825): "Zeroing memory is very cheap, but not zeroing it is even cheaper. Zeroing memory on deallocation can be important for sensitive data. Otherwise, it makes more sense to zero on allocation." alexchamberlain (#40691960): "Generally, you 0 on free in secure environments to avoid leaking secrets from 1 section of knowledge to the next." hansvm (#40692997, claiming to run Zig servers with arena reset): "The current alloc implementation memsets under the hood. There are ongoing discussions about the right way to remove that performance overhead, but safety comes first."

**Zero-on-free vs zero-on-alloc are different policies.** tapirl (#40691824): "If needed, you should zero memory on allocation succeeds, instead of zeroing it after it is freed." adgjlsfhk1 (#40693704): "Zeroing on allocation is much more sensible … that way you preload the memory into your caches … also if you do the zero on allocation, the compiler can delete it if it can prove that you write to the memory before reading." The lab records both as policy/context markers, not as tested behavior.

**Allocator composition / wrapper allocators.** Multiple commenters described composable allocator wrappers: eknkc's zeroing wrapper idea (#40690287), samatman's `ZeroOnFreeAllocator` drop-in (#40690890), and the general theme that Zig's explicit `std.mem.Allocator` interface makes wrapping trivial compared to languages with global allocators.

**Short-lived request data vs long-lived cache data need different allocators.** ctxcode (#40690770): "In real world http servers you'll retain memory across requests (caches) … web devs dont want to deal with memory themselfs." samatman (#40690840) replied: "Retained memory would be handled with its own allocator: for a large data structure like an LRU cache, one would initialize it with a pointer to the allocator, and use that internally." anonymoushn (#40692871): "I think this comment assumes that you're using one allocator, but it's probably normal in Zig to use one allocator for your caches, and another allocator for your per-request state… So you can just have both." The article author latch (#40690763) confirmed this pattern in httpz: "The fixed buffer is a thread local. But the arena allocators belong to connections, of which there could be thousands. You might have 1 fixed buffer, for N (500+) ArenaAllocators."

**"My tiny allocator example passed locally" ≠ "this memory-management policy is production-safe."** ctxcode's skepticism about toy examples scaling to real servers was a recurring theme. The lab makes no production safety claims — see Scope Guards below.

---

## Scope — what this lab is NOT

- NOT proving Zig's allocator model is safe or unsafe
- NOT running a real HTTP server
- NOT allocating huge amounts of memory
- NOT dereferencing dangling pointers
- NOT performing uncontrolled double free
- NOT reading freed memory
- NOT exposing real secrets
- NOT benchmarking every allocator
- NOT building a production allocator
- NOT claiming one allocator policy is universally correct

The point is to turn the HN discussion into a tiny reproducible lab showing that allocator lifetime, reset timing, ownership, OOM handling, leak detection, and API-version details matter.

---

## Cases (50)

1. `local_zig_version_marker` — version_probe
2. `zig_env_std_dir_marker` — version_probe
3. `std_heap_namespace_probe_marker` — stdlib_probe
4. `allocator_interface_probe_marker` — stdlib_probe
5. `arena_allocator_exists_marker` — stdlib_probe
6. `fixed_buffer_allocator_exists_marker` — stdlib_probe
7. `debug_allocator_exists_marker` — stdlib_probe
8. `general_purpose_allocator_legacy_marker` — stdlib_probe
9. `testing_allocator_exists_marker` — stdlib_probe
10. `failing_allocator_exists_marker` — stdlib_probe
11. `stack_fallback_allocator_exists_marker` — stdlib_probe
12. `arena_init_deinit_marker` — arena_context
13. `arena_allocator_handle_marker` — arena_context
14. `arena_reset_free_all_marker` — arena_context
15. `arena_reset_retain_capacity_marker` — arena_context
16. `arena_reset_retain_with_limit_marker` — arena_context
17. `arena_reset_return_value_marker` — arena_context
18. `missing_reset_growth_context_marker` — hn_context
19. `defer_reset_loop_order_marker` — hn_context
20. `defer_deinit_scope_marker` — lifetime_context
21. `fba_small_success_marker` — fixed_buffer_context
22. `fba_exact_fit_marker` — fixed_buffer_context
23. `fba_out_of_memory_marker` — oom_context
24. `fba_reset_reuse_marker` — fixed_buffer_context
25. `fba_owns_ptr_context_marker` — fixed_buffer_context
26. `fba_free_semantics_context_marker` — fixed_buffer_context
27. `fallback_primary_success_marker` — fallback_context
28. `fallback_secondary_success_marker` — fallback_context
29. `allocator_composition_marker` — hn_context
30. `alloc_print_arena_marker` — arena_context
31. `array_list_allocator_context_marker` — lifetime_context
32. `json_parse_lifetime_context_marker` — lifetime_context
33. `retained_slice_requires_owner_lifetime_marker` — lifetime_context
34. `clone_before_arena_reset_marker` — lifetime_context
35. `dangling_after_reset_not_run_marker` — lifetime_context — **NOT RUN** (no use-after-free)
36. `dangling_after_deinit_not_run_marker` — lifetime_context — **NOT RUN** (no use-after-free)
37. `testing_allocator_no_leak_marker` — leak_context
38. `testing_allocator_expected_leak_marker` — leak_context
39. `debug_allocator_deinit_status_marker` — leak_context
40. `double_free_detection_context_not_run_marker` — lifetime_context — **NOT RUN**
41. `failing_allocator_oom_marker` — oom_context
42. `oom_propagation_marker` — oom_context
43. `zero_on_free_context_marker` — hn_context
44. `zero_on_alloc_context_marker` — hn_context
45. `sensitive_data_zeroing_context_marker` — hn_context
46. `no_network_marker` — safety_scope
47. `no_package_manager_marker` — safety_scope
48. `no_global_allocator_safety_claim_marker` — safety_scope
49. `no_real_server_marker` — safety_scope
50. `production_allocator_policy_not_tested_marker` — safety_scope

All cases generate real Zig source files in `cases/`. Dangling/double-free cases are `context_only` / `not_run` — they document lifetime relationships without reading invalid memory.

## Methods (16)

`zig_version_probe`, `zig_env_probe`, `stdlib_source_probe`, `compile_only_debug`, `compile_only_release_safe`, `zig_test_debug`, `zig_test_release_safe`, `run_safe_executable`, `arena_context_observer`, `fixed_buffer_context_observer`, `fallback_allocator_context_observer`, `leak_detection_observer`, `oom_context_observer`, `lifetime_context_not_run`, `no_network_guard`, `deliver_no_external_truth_marker`

## Results

See `RESULTS.md`. **Compiler-not-found run:** no workspace-local portable Zig compiler was found after a bounded search inside `/home/ubuntu/.openclaw/workspace`. All 800 result rows (50 cases × 16 methods) are marked `zig_not_found` with honest skip reasons.

The generated Zig case sources are real and version-sensitive (using `@hasDecl`, compile-time branching where appropriate). They have not been compiler-validated in this environment due to missing Zig binary.

## Running locally

```bash
python3 -m py_compile generate_cases.py run_lab.py
python3 generate_cases.py
ZIG_BIN=/absolute/path/inside/openclaw/workspace/to/zig python3 run_lab.py
```

`run_lab.py` rejects a `ZIG_BIN` path outside the OpenClaw workspace.

## Verify

See `VERIFY.md` for fresh-clone verification instructions and artifact checklist.

---

*No allocator security claims. No production server safety claims. Local version-specific conclusions only.*
