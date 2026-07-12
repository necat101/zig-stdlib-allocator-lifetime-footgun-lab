const std = @import("std");

pub fn main() !void {
    var buf: [32]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 32);
    _ = mem;
    std.debug.print("fba_exact_fit_marker: ok\n", .{});
}
