const std = @import("std");

// dangling_after_deinit_not_run_marker — CONTEXT ONLY, NOT RUN
// After ArenaAllocator.deinit(), all arena memory is freed.
// DO NOT access pointers/slices from the arena after deinit.
pub fn main() !void {
    std.debug.print("dangling_after_deinit_not_run_marker: context_only_not_run no_uaf\n", .{});
}
