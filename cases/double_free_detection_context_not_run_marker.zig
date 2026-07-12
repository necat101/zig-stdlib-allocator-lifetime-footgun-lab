const std = @import("std");
// double_free_detection_context_not_run_marker — context only, NOT RUN (no use-after-free / no UB)
// documents lifetime relationship without dereferencing invalid memory
pub fn main() !void {
    std.debug.print("double_free_detection_context_not_run_marker: context_only_not_run
", .{});
}
