const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    _ = try a.alloc(u8, 16);
    if (@hasDecl(@TypeOf(arena), "reset")) {
        _ = arena.reset(.retain_capacity);
        std.debug.print("arena_reset_retain_capacity_marker: ok\n", .{});
    } else {
        std.debug.print("arena_reset_retain_capacity_marker: no_reset\n", .{});
    }
}
