const std = @import("std");

pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = try a.alloc(u8, 32);
    fba.reset();
    _ = try a.alloc(u8, 32);
    std.debug.print("fba_reset_reuse_marker: ok\n", .{});
}
