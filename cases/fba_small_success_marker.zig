const std = @import("std");

pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 16);
    _ = mem;
    std.debug.print("fba_small_success_marker: ok\n", .{});
}
