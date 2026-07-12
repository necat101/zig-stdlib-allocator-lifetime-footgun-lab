const std = @import("std");

pub fn main() !void {
    // HN: receiver must understand lifetime of parsed values
    std.debug.print("retained_slice_requires_owner_lifetime_marker: context_ok clone_if_needed\n", .{});
}
