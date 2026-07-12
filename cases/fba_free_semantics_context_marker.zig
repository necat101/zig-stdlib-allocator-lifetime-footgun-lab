const std = @import("std");

pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    const mem = try a.alloc(u8, 16);
    // FBA free is a no-op but must pass correct size/alignment
    a.free(mem);
    std.debug.print("fba_free_semantics_context_marker: ok\n", .{});
}
