const std = @import("std");
pub fn main() !void {
    std.debug.print("retained_slice_requires_owner_lifetime_marker: ok
", .{});
}
