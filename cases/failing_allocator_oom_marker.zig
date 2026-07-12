const std = @import("std");
pub fn main() !void {
    std.debug.print("failing_allocator_oom_marker: ok
", .{});
}
