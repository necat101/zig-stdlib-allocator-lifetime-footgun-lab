const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    // retain_capacity in 0.14 takes no limit arg; older versions had retain_with_limit
    std.debug.print("arena_reset_retain_with_limit_marker: context_ok\n", .{});
}
