const std = @import("std");

pub fn main() !void {
    const testing = std.testing;
    _ = testing;
    std.debug.print("testing_allocator_exists_marker: ok
", .{});
}
