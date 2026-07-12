const std = @import("std");

// dangling_after_reset_not_run_marker — CONTEXT ONLY, NOT RUN
// Demonstrates lifetime relationship without dereferencing invalid memory.
// After ArenaAllocator.reset(), previously allocated slices are invalidated.
// DO NOT read/write through them.
pub fn main() !void {
    std.debug.print("dangling_after_reset_not_run_marker: context_only_not_run no_uaf\n", .{});
}
