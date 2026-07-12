const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    _ = try a.alloc(u8, 16);
    const reset_ok = @hasDecl(@TypeOf(arena), "reset");
    if (reset_ok) {
        _ = arena.reset(.free_all);
        std.debug.print("arena_reset_free_all_marker: ok\n", .{});
    } else {
        std.debug.print("arena_reset_free_all_marker: no_reset_api\n", .{});
    }
}
