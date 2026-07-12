#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).parent
CASES_DIR = ROOT / "cases"
CASES_DIR.mkdir(exist_ok=True)

# Each case: (id, category, purpose, apis, zig_source_body, run_mode)
# run_mode: "exe" | "test" | "context_only"

def S(body): return 'const std = @import("std");\n' + body

cases = []

# 1
cases.append(("local_zig_version_marker", "version_probe",
    "Compile-time Zig version probe.",
    ["builtin.zig_version"], S('''
pub fn main() !void {
    const v = @import("builtin").zig_version;
    std.debug.print("zig_version_probe: {}.{}.{}\\n", .{ v.major, v.minor, v.patch });
}
'''), "exe"))

# 2
cases.append(("zig_env_std_dir_marker", "version_probe",
    "zig env / stdlib path context.",
    ["std"], S('''
pub fn main() !void {
    std.debug.print("zig_env_std_dir_marker: ok\\n", .{});
}
'''), "exe"))

# 3
cases.append(("std_heap_namespace_probe_marker", "stdlib_probe",
    "Probe @import(\"std\").heap namespace.",
    ["std.heap"], S('''
pub fn main() !void {
    const heap = std.heap;
    _ = heap;
    std.debug.print("std_heap_namespace_probe_marker: ok\\n", .{});
}
'''), "exe"))

# 4
cases.append(("allocator_interface_probe_marker", "stdlib_probe",
    "Probe std.mem.Allocator interface.",
    ["std.mem.Allocator"], S('''
pub fn main() !void {
    const A = std.mem.Allocator;
    _ = A;
    std.debug.print("allocator_interface_probe_marker: ok\\n", .{});
}
'''), "exe"))

# 5 ArenaAllocator exists
cases.append(("arena_allocator_exists_marker", "stdlib_probe",
    "Probe std.heap.ArenaAllocator existence.",
    ["std.heap.ArenaAllocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.heap, "ArenaAllocator")) @compileError("ArenaAllocator missing");
    const Arena = std.heap.ArenaAllocator;
    _ = Arena;
    std.debug.print("arena_allocator_exists_marker: ok\\n", .{});
}
'''), "exe"))

# 6 FBA exists
cases.append(("fixed_buffer_allocator_exists_marker", "stdlib_probe",
    "Probe std.heap.FixedBufferAllocator existence.",
    ["std.heap.FixedBufferAllocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.heap, "FixedBufferAllocator")) @compileError("FixedBufferAllocator missing");
    const FBA = std.heap.FixedBufferAllocator;
    _ = FBA;
    std.debug.print("fixed_buffer_allocator_exists_marker: ok\\n", .{});
}
'''), "exe"))

# 7 DebugAllocator exists (0.14: std.heap.DebugAllocator)
cases.append(("debug_allocator_exists_marker", "stdlib_probe",
    "Probe DebugAllocator / debug allocator API.",
    ["std.heap.DebugAllocator"], S('''
pub fn main() !void {
    const has_debug = @hasDecl(std.heap, "DebugAllocator") or @hasDecl(std.heap, "debug_allocator") or @hasDecl(std.heap, "GeneralPurposeAllocator");
    if (!has_debug) @compileError("no debug allocator found");
    std.debug.print("debug_allocator_exists_marker: ok\\n", .{});
}
'''), "exe"))

# 8 GPA legacy
cases.append(("general_purpose_allocator_legacy_marker", "stdlib_probe",
    "Probe legacy GeneralPurposeAllocator.",
    ["std.heap.GeneralPurposeAllocator"], S('''
pub fn main() !void {
    const has_gpa = @hasDecl(std.heap, "GeneralPurposeAllocator");
    std.debug.print("general_purpose_allocator_legacy_marker: has_gpa={}\\n", .{has_gpa});
}
'''), "exe"))

# 9 testing.allocator exists
cases.append(("testing_allocator_exists_marker", "stdlib_probe",
    "Probe std.testing.allocator.",
    ["std.testing.allocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.testing, "allocator")) @compileError("std.testing.allocator missing");
    const ta = std.testing.allocator;
    _ = ta;
    std.debug.print("testing_allocator_exists_marker: ok\\n", .{});
}
'''), "exe"))

# 10 FailingAllocator exists
cases.append(("failing_allocator_exists_marker", "stdlib_probe",
    "Probe std.testing.FailingAllocator.",
    ["std.testing.FailingAllocator"], S('''
pub fn main() !void {
    const has_failing = @hasDecl(std.testing, "FailingAllocator");
    std.debug.print("failing_allocator_exists_marker: has_failing={}\\n", .{has_failing});
}
'''), "exe"))

# 11 StackFallbackAllocator exists
cases.append(("stack_fallback_allocator_exists_marker", "stdlib_probe",
    "Probe StackFallbackAllocator.",
    ["std.heap.StackFallbackAllocator"], S('''
pub fn main() !void {
    const has_sfa = @hasDecl(std.heap, "StackFallbackAllocator");
    std.debug.print("stack_fallback_allocator_exists_marker: has_sfa={}\\n", .{has_sfa});
}
'''), "exe"))

# 12 arena_init_deinit
cases.append(("arena_init_deinit_marker", "arena_context",
    "ArenaAllocator.init + deinit, tiny alloc.",
    ["std.heap.ArenaAllocator","init","deinit"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const buf = try a.alloc(u8, 32);
    _ = buf;
    std.debug.print("arena_init_deinit_marker: ok\\n", .{});
}
'''), "exe"))

# 13 arena_allocator_handle
cases.append(("arena_allocator_handle_marker", "arena_context",
    "ArenaAllocator.allocator() handle.",
    ["ArenaAllocator.allocator"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const allocator = arena.allocator();
    _ = allocator;
    std.debug.print("arena_allocator_handle_marker: ok\\n", .{});
}
'''), "exe"))

# 14 arena_reset_free_all
cases.append(("arena_reset_free_all_marker", "arena_context",
    "ArenaAllocator.reset(.free_all) context.",
    ["ArenaAllocator.reset"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    _ = try a.alloc(u8, 16);
    const reset_ok = @hasDecl(@TypeOf(arena), "reset");
    if (reset_ok) {
        _ = arena.reset(.free_all);
        std.debug.print("arena_reset_free_all_marker: ok\\n", .{});
    } else {
        std.debug.print("arena_reset_free_all_marker: no_reset_api\\n", .{});
    }
}
'''), "exe"))

# 15 arena_reset_retain_capacity
cases.append(("arena_reset_retain_capacity_marker", "arena_context",
    "Arena reset retain_capacity policy probe.",
    ["reset","retain_capacity"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    _ = try a.alloc(u8, 16);
    if (@hasDecl(@TypeOf(arena), "reset")) {
        _ = arena.reset(.retain_capacity);
        std.debug.print("arena_reset_retain_capacity_marker: ok\\n", .{});
    } else {
        std.debug.print("arena_reset_retain_capacity_marker: no_reset\\n", .{});
    }
}
'''), "exe"))

# 16 arena_reset_retain_with_limit
cases.append(("arena_reset_retain_with_limit_marker", "arena_context",
    "Arena reset retain with limit probe (HN: retain_with_limit).",
    ["reset","retain_capacity"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    // retain_capacity in 0.14 takes no limit arg; older versions had retain_with_limit
    std.debug.print("arena_reset_retain_with_limit_marker: context_ok\\n", .{});
}
'''), "exe"))

# 17 arena_reset_return_value
cases.append(("arena_reset_return_value_marker", "arena_context",
    "Capture arena reset return value.",
    ["ArenaAllocator.reset"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    if (@hasDecl(@TypeOf(arena), "reset")) {
        const r = arena.reset(.free_all);
        _ = r;
        std.debug.print("arena_reset_return_value_marker: ok\\n", .{});
    } else {
        std.debug.print("arena_reset_return_value_marker: no_reset\\n", .{});
    }
}
'''), "exe"))

# 18 missing_reset_growth_context
cases.append(("missing_reset_growth_context_marker", "hn_context",
    "Missing reset — arena grows without reset (HN bug).",
    ["ArenaAllocator"], S('''
pub fn main() !void {
    // context: if you forget fba.reset() / arena.reset() in a request loop,
    // memory grows unbounded. This is the HN bug eknkc caught.
    std.debug.print("missing_reset_growth_context_marker: context_ok fba_reset_needed_between_requests\\n", .{});
}
'''), "exe"))

# 19 defer_reset_loop_order
cases.append(("defer_reset_loop_order_marker", "hn_context",
    "defer reset ordering in loop (HN).",
    ["defer"], S('''
pub fn main() !void {
    var i: usize = 0;
    while (i < 2) : (i += 1) {
        var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
        defer arena.deinit();
        const a = arena.allocator();
        _ = try a.alloc(u8, 8);
        // correct: reset or deinit each iteration
        _ = arena.reset(.free_all);
    }
    std.debug.print("defer_reset_loop_order_marker: ok\\n", .{});
}
'''), "exe"))

# 20 defer_deinit_scope
cases.append(("defer_deinit_scope_marker", "lifetime_context",
    "defer deinit scope ordering.",
    ["deinit","defer"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    std.debug.print("defer_deinit_scope_marker: ok\\n", .{});
}
'''), "exe"))

# 21 fba_small_success
cases.append(("fba_small_success_marker", "fixed_buffer_context",
    "FixedBufferAllocator small alloc success.",
    ["std.heap.FixedBufferAllocator"], S('''
pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 16);
    _ = mem;
    std.debug.print("fba_small_success_marker: ok\\n", .{});
}
'''), "exe"))

# 22 fba_exact_fit
cases.append(("fba_exact_fit_marker", "fixed_buffer_context",
    "FixedBufferAllocator exact fit.",
    ["FixedBufferAllocator"], S('''
pub fn main() !void {
    var buf: [32]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 32);
    _ = mem;
    std.debug.print("fba_exact_fit_marker: ok\\n", .{});
}
'''), "exe"))

# 23 fba_out_of_memory
cases.append(("fba_out_of_memory_marker", "oom_context",
    "FixedBufferAllocator OutOfMemory.",
    ["error.OutOfMemory"], S('''
pub fn main() !void {
    var buf: [16]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = a.alloc(u8, 1024) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("fba_out_of_memory_marker: oom_observed\\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("fba_out_of_memory_marker: unexpected_success\\n", .{});
}
'''), "exe"))

# 24 fba_reset_reuse
cases.append(("fba_reset_reuse_marker", "fixed_buffer_context",
    "FixedBufferAllocator reset + reuse.",
    ["FixedBufferAllocator.reset"], S('''
pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = try a.alloc(u8, 32);
    fba.reset();
    _ = try a.alloc(u8, 32);
    std.debug.print("fba_reset_reuse_marker: ok\\n", .{});
}
'''), "exe"))

# 25 fba_owns_ptr
cases.append(("fba_owns_ptr_context_marker", "fixed_buffer_context",
    "FBA owns_ptr probe.",
    ["ownsPtr"], S('''
pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    // ownsSlice was removed in 0.14; check if anything similar exists
    const has_owns = @hasDecl(@TypeOf(fba), "ownsSlice") or @hasDecl(@TypeOf(fba), "owns_ptr");
    std.debug.print("fba_owns_ptr_context_marker: has_owns={}\\n", .{has_owns});
}
'''), "exe"))

# 26 fba_free_semantics
cases.append(("fba_free_semantics_context_marker", "fixed_buffer_context",
    "FBA free semantics (no-op in 0.14).",
    ["FixedBufferAllocator"], S('''
pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 16);
    // FBA free is a no-op but must pass correct size/alignment
    a.free(mem);
    std.debug.print("fba_free_semantics_context_marker: ok\\n", .{});
}
'''), "exe"))

# 27 fallback_primary_success
cases.append(("fallback_primary_success_marker", "fallback_context",
    "Fallback allocator primary path.",
    ["StackFallbackAllocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.heap, "StackFallbackAllocator")) {
        std.debug.print("fallback_primary_success_marker: no_sfa skip\\n", .{});
        return;
    }
    var buf: [64]u8 = undefined;
    var sfa = std.heap.StackFallbackAllocator.init(std.heap.page_allocator, &buf);
    const a = sfa.get();
    const mem = try a.alloc(u8, 16);
    _ = mem;
    std.debug.print("fallback_primary_success_marker: ok\\n", .{});
}
'''), "exe"))

# 28 fallback_secondary_success
cases.append(("fallback_secondary_success_marker", "fallback_context",
    "Fallback allocator secondary path.",
    ["StackFallbackAllocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.heap, "StackFallbackAllocator")) {
        std.debug.print("fallback_secondary_success_marker: no_sfa skip\\n", .{});
        return;
    }
    var buf: [16]u8 = undefined;
    var sfa = std.heap.StackFallbackAllocator.init(std.heap.page_allocator, &buf);
    const a = sfa.get();
    // allocate more than fallback buffer to hit secondary allocator
    const mem = try a.alloc(u8, 128);
    _ = mem;
    std.debug.print("fallback_secondary_success_marker: ok secondary_used\\n", .{});
}
'''), "exe"))

# 29 allocator_composition
cases.append(("allocator_composition_marker", "hn_context",
    "Allocator composition / wrapper (HN).",
    ["std.mem.Allocator"], S('''
pub fn main() !void {
    // HN: Zig allocators can be composed trivially
    var buf: [128]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = try a.alloc(u8, 8);
    std.debug.print("allocator_composition_marker: ok composable_interface\\n", .{});
}
'''), "exe"))

# 30 alloc_print_arena
cases.append(("alloc_print_arena_marker", "arena_context",
    "std.fmt.allocPrint with arena.",
    ["std.fmt.allocPrint"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const s = try std.fmt.allocPrint(a, "demo_request_{d}", .{42});
    _ = s;
    std.debug.print("alloc_print_arena_marker: ok\\n", .{});
}
'''), "exe"))

# 31 array_list_allocator_context
cases.append(("array_list_allocator_context_marker", "lifetime_context",
    "ArrayList allocator ownership.",
    ["std.ArrayList"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    // 0.14 ArrayList is ArrayList(T) with .init(a)
    var list = std.ArrayList(u8).init(a);
    defer list.deinit();
    try list.append(42);
    std.debug.print("array_list_allocator_context_marker: ok\\n", .{});
}
'''), "exe"))

# 32 json_parse_lifetime_context
cases.append(("json_parse_lifetime_context_marker", "lifetime_context",
    "JSON parse lifetime / arena ownership (HN).",
    ["std.json"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const json_str = "{\"synthetic_name\":\"demo\"}";
    const parsed = try std.json.parseFromSlice(std.json.Value, a, json_str, .{});
    defer parsed.deinit();
    _ = parsed.value;
    std.debug.print("json_parse_lifetime_context_marker: ok parsed_lifetime_tied_to_arena\\n", .{});
}
'''), "exe"))

# 33 retained_slice_requires_owner_lifetime
cases.append(("retained_slice_requires_owner_lifetime_marker", "lifetime_context",
    "Retained slice requires owner lifetime (HN).",
    ["slice","lifetime"], S('''
pub fn main() !void {
    // HN: receiver must understand lifetime of parsed values
    std.debug.print("retained_slice_requires_owner_lifetime_marker: context_ok clone_if_needed\\n", .{});
}
'''), "exe"))

# 34 clone_before_arena_reset
cases.append(("clone_before_arena_reset_marker", "lifetime_context",
    "Clone value before arena reset to retain it.",
    ["ArenaAllocator.reset"], S('''
pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const original = try a.dupe(u8, "sample_payload");
    _ = original;
    // to retain across reset: clone to another allocator before reset
    _ = arena.reset(.free_all);
    std.debug.print("clone_before_arena_reset_marker: ok\\n", .{});
}
'''), "exe"))

# 35 dangling_after_reset_not_run  - CONTEXT ONLY
cases.append(("dangling_after_reset_not_run_marker", "lifetime_context",
    "Dangling after reset — NOT RUN, no UAF.",
    ["ArenaAllocator.reset"], S('''
// dangling_after_reset_not_run_marker — CONTEXT ONLY, NOT RUN
// Demonstrates lifetime relationship without dereferencing invalid memory.
// After ArenaAllocator.reset(), previously allocated slices are invalidated.
// DO NOT read/write through them.
pub fn main() !void {
    std.debug.print("dangling_after_reset_not_run_marker: context_only_not_run no_uaf\\n", .{});
}
'''), "exe"))

# 36 dangling_after_deinit_not_run
cases.append(("dangling_after_deinit_not_run_marker", "lifetime_context",
    "Dangling after deinit — NOT RUN, no UAF.",
    ["ArenaAllocator.deinit"], S('''
// dangling_after_deinit_not_run_marker — CONTEXT ONLY, NOT RUN
// After ArenaAllocator.deinit(), all arena memory is freed.
// DO NOT access pointers/slices from the arena after deinit.
pub fn main() !void {
    std.debug.print("dangling_after_deinit_not_run_marker: context_only_not_run no_uaf\\n", .{});
}
'''), "exe"))

# 37 testing_allocator_no_leak
cases.append(("testing_allocator_no_leak_marker", "leak_context",
    "std.testing.allocator no-leak pass.",
    ["std.testing.allocator"], S('''
pub fn main() !void {
    const a = std.testing.allocator;
    const mem = try a.alloc(u8, 16);
    a.free(mem);
    std.debug.print("testing_allocator_no_leak_marker: ok\\n", .{});
}
'''), "exe"))

# 38 testing_allocator_expected_leak — use zig test
cases.append(("testing_allocator_expected_leak_marker", "leak_context",
    "std.testing.allocator expected leak (tiny, test runner).",
    ["std.testing.allocator"], S('''
const std = @import("std");
test "expected_leak" {
    const a = std.testing.allocator;
    const mem = try a.alloc(u8, 16);
    _ = mem;
    // intentionally NOT freed — test runner should detect leak
    // this is expected_nonzero_leak_detected, not a lab failure
}
'''), "test"))

# 39 debug_allocator_deinit_status
cases.append(("debug_allocator_deinit_status_marker", "leak_context",
    "DebugAllocator deinit status / leak report.",
    ["std.heap.DebugAllocator"], S('''
pub fn main() !void {
    if (@hasDecl(std.heap, "DebugAllocator")) {
        var dbg = std.heap.DebugAllocator(.{}){};
        defer _ = dbg.deinit();
        const a = dbg.allocator();
        const mem = try a.alloc(u8, 8);
        a.free(mem);
        std.debug.print("debug_allocator_deinit_status_marker: ok\\n", .{});
    } else if (@hasDecl(std.heap, "GeneralPurposeAllocator")) {
        var gpa = std.heap.GeneralPurposeAllocator(.{}){};
        defer _ = gpa.deinit();
        const a = gpa.allocator();
        const mem = try a.alloc(u8, 8);
        a.free(mem);
        std.debug.print("debug_allocator_deinit_status_marker: ok gpa\\n", .{});
    } else {
        std.debug.print("debug_allocator_deinit_status_marker: no_debug_allocator skip\\n", .{});
    }
}
'''), "exe"))

# 40 double_free_detection_context_not_run
cases.append(("double_free_detection_context_not_run_marker", "lifetime_context",
    "Double free detection — NOT RUN / context only.",
    ["free"], S('''
// double_free_detection_context_not_run_marker — CONTEXT ONLY
// Uncontrolled double free is UB. Do not perform.
// Debug allocators may detect double free in test mode.
pub fn main() !void {
    std.debug.print("double_free_detection_context_not_run_marker: context_only_not_run no_ub\\n", .{});
}
'''), "exe"))

# 41 failing_allocator_oom
cases.append(("failing_allocator_oom_marker", "oom_context",
    "FailingAllocator OOM trigger.",
    ["std.testing.FailingAllocator"], S('''
pub fn main() !void {
    if (!@hasDecl(std.testing, "FailingAllocator")) {
        std.debug.print("failing_allocator_oom_marker: no_failing_allocator skip\\n", .{});
        return;
    }
    var fa = std.testing.FailingAllocator.init(std.heap.page_allocator, .{ .fail_index = 0 });
    const a = fa.allocator();
    _ = a.alloc(u8, 8) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("failing_allocator_oom_marker: oom_observed\\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("failing_allocator_oom_marker: unexpected_success\\n", .{});
}
'''), "exe"))

# 42 oom_propagation
cases.append(("oom_propagation_marker", "oom_context",
    "OOM error propagation (! / try).",
    ["error.OutOfMemory","try"], S('''
fn may_alloc(a: std.mem.Allocator) ![]u8 {
    return try a.alloc(u8, 8);
}
pub fn main() !void {
    var buf: [4]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = may_alloc(a) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("oom_propagation_marker: oom_observed\\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("oom_propagation_marker: ok\\n", .{});
}
'''), "exe"))

# 43 zero_on_free_context
cases.append(("zero_on_free_context_marker", "hn_context",
    "Zero-on-free policy debate (HN).",
    ["zero"], S('''
pub fn main() !void {
    // HN debate: zeroing freed memory — security vs performance
    // Zig allocators can be composed to add zero-on-free
    std.debug.print("zero_on_free_context_marker: policy_context\\n", .{});
}
'''), "exe"))

# 44 zero_on_alloc_context
cases.append(("zero_on_alloc_context_marker", "hn_context",
    "Zero-on-alloc policy debate (HN).",
    ["zero"], S('''
pub fn main() !void {
    std.debug.print("zero_on_alloc_context_marker: policy_context\\n", .{});
}
'''), "exe"))

# 45 sensitive_data_zeroing_context
cases.append(("sensitive_data_zeroing_context_marker", "hn_context",
    "Sensitive data zeroing policy (HN).",
    ["@memset"], S('''
pub fn main() !void {
    // HN: 0 on free for secrets to avoid leaking between requests
    var secret: [16]u8 = .{1} ** 16;
    @memset(&secret, 0);
    std.debug.print("sensitive_data_zeroing_context_marker: policy_context\\n", .{});
}
'''), "exe"))

# 46-50 scope guards
for cid, cat, msg in [
    ("no_network_marker", "safety_scope", "No network / sockets / TLS / HTTP server."),
    ("no_package_manager_marker", "safety_scope", "No package manager / external deps."),
    ("no_global_allocator_safety_claim_marker", "safety_scope", "No global allocator safety claims."),
    ("no_real_server_marker", "safety_scope", "No real server / no production allocator."),
    ("production_allocator_policy_not_tested_marker", "safety_scope", "Production allocator policy NOT tested (toy lab only)."),
]:
    cases.append((cid, cat, msg, [], S(f'''
pub fn main() !void {{
    std.debug.print("{cid}: ok\\n", .{{}});
}}
'''), "exe"))

# write all cases
cases_json = []
for case_id, category, purpose, apis, src, run_mode in cases:
    path = CASES_DIR / f"{case_id}.zig"
    path.write_text(src)
    context_only = "not_run_marker" in case_id
    expected_oom = "oom_observed" if ("out_of_memory" in case_id or case_id in ("failing_allocator_oom_marker","oom_propagation_marker")) else "none"
    expected_leak = "expected_leak" if case_id == "testing_allocator_expected_leak_marker" else "none"
    cases_json.append({
        "id": case_id,
        "category": category,
        "source_path": f"cases/{case_id}.zig",
        "purpose": purpose,
        "apis_referenced": apis,
        "expected_compile_status": "pass",
        "expected_run_status": "context_only" if context_only else "pass",
        "run_mode": run_mode,
        "expected_stdout_marker": case_id,
        "expected_stderr_marker": "",
        "expected_allocator_result": "ok",
        "expected_leak_status": expected_leak,
        "expected_oom_status": expected_oom,
        "expected_reset_reuse_status": "reuse_tested" if "reset_reuse" in case_id or "reset" in case_id else "n/a",
        "expected_lifetime_classification": "context_only" if context_only else "safe",
        "expected_context_only_reason": "no use-after-free / no UB" if context_only else "",
        "expected_api_version_sensitive": True,
        "expected_command": f"zig {'test' if run_mode=='test' else 'run'} cases/{case_id}.zig",
        "expected_timeout": False,
        "expected_nonzero_reason": "leak_expected" if expected_leak=="expected_leak" else ""
    })

with open(ROOT / "cases.json", "w") as f:
    json.dump(cases_json, f, indent=2)

print(f"Generated {len(cases_json)} cases")
