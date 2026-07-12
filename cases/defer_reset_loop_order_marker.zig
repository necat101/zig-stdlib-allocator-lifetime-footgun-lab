const std = @import("std");

pub fn main() !void {
    var i: usize = 0;
    while (i < 2) : (i += 1) {
        var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
        defer arena.deinit();
        const a = arena.allocator();
        _ = try a.alloc(u8, 8);
        // correct: reset or deinit each iteration
        _ = arena.reset(.free_all);
    }
    std.debug.print("defer_reset_loop_order_marker: ok\n", .{});
}
