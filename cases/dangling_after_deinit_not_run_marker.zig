const std = @import("std");
// dangling_after_deinit_not_run_marker — context only, NOT RUN (no use-after-free / no UB)
// documents lifetime relationship without dereferencing invalid memory
pub fn main() !void {
    std.debug.print("dangling_after_deinit_not_run_marker: context_only_not_run
", .{});
}
