const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    // 0.14 ArrayList is ArrayList(T) with .init(a)
    var list = std.ArrayList(u8).init(a);
    defer list.deinit();
    try list.append(42);
    std.debug.print("array_list_allocator_context_marker: ok\n", .{});
}
