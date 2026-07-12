const std = @import("std");

pub fn main() !void {
    std.debug.print("no_global_allocator_safety_claim_marker: ok\n", .{});
}
