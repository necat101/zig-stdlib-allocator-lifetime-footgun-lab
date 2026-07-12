const std = @import("std");

pub fn main() !void {
    std.debug.print("zero_on_alloc_context_marker: policy_context\n", .{});
}
