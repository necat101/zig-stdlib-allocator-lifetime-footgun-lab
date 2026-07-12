const std = @import("std");

fn may_alloc(a: std.mem.Allocator) ![]u8 {
    return try a.alloc(u8, 8);
}
pub fn main() !void {
    var buf: [4]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = may_alloc(a) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("oom_propagation_marker: oom_observed\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("oom_propagation_marker: ok\n", .{});
}
