const std = @import("std");

// double_free_detection_context_not_run_marker — CONTEXT ONLY
// Uncontrolled double free is UB. Do not perform.
// Debug allocators may detect double free in test mode.
pub fn main() !void {
    std.debug.print("double_free_detection_context_not_run_marker: context_only_not_run no_ub\n", .{});
}
