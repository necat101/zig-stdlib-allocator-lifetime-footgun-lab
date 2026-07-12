const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    if (@hasDecl(@TypeOf(arena), "reset")) {
        const r = arena.reset(.free_all);
        _ = r;
        std.debug.print("arena_reset_return_value_marker: ok\n", .{});
    } else {
        std.debug.print("arena_reset_return_value_marker: no_reset\n", .{});
    }
}
