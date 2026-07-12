const std = @import("std");

pub fn main() !void {
    var buf: [16]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    const a = fba.allocator();
    _ = a.alloc(u8, 1024) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("fba_out_of_memory_marker: oom_observed\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("fba_out_of_memory_marker: unexpected_success\n", .{});
}
