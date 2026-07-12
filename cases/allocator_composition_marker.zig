const std = @import("std");

pub fn main() !void {
    // HN: Zig allocators can be composed trivially
    var buf: [128]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = try a.alloc(u8, 8);
    std.debug.print("allocator_composition_marker: ok composable_interface\n", .{});
}
