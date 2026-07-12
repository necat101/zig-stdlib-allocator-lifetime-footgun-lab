const std = @import("std");

pub fn main() !void {
    const a = std.testing.allocator;
    const mem = try a.alloc(u8, 16);
    a.free(mem);
    std.debug.print("testing_allocator_no_leak_marker: ok\n", .{});
}
