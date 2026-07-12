const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const buf = try a.alloc(u8, 32);
    _ = buf;
    std.debug.print("arena_init_deinit_marker: ok\n", .{});
}
