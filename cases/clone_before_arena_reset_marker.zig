const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const original = try a.dupe(u8, "sample_payload");
    _ = original;
    // to retain across reset: clone to another allocator before reset
    _ = arena.reset(.free_all);
    std.debug.print("clone_before_arena_reset_marker: ok\n", .{});
}
