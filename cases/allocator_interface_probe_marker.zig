const std = @import("std");

pub fn main() !void {
    const A = std.mem.Allocator;
    _ = A;
    std.debug.print("allocator_interface_probe_marker: ok\n", .{});
}
