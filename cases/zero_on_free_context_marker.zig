const std = @import("std");

pub fn main() !void {
    // HN debate: zeroing freed memory — security vs performance
    // Zig allocators can be composed to add zero-on-free
    std.debug.print("zero_on_free_context_marker: policy_context\n", .{});
}
