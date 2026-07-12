const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const s = try std.fmt.allocPrint(a, "demo_request_{d}", .{42});
    _ = s;
    std.debug.print("alloc_print_arena_marker: ok\n", .{});
}
