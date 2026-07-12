const std = @import("std");

pub fn main() !void {
    // HN: 0 on free for secrets to avoid leaking between requests
    var secret: [16]u8 = .{1} ** 16;
    @memset(&secret, 0);
    std.debug.print("sensitive_data_zeroing_context_marker: policy_context\n", .{});
}
