const std = @import("std");

pub fn main() !void {
    if (!@hasDecl(std.testing, "FailingAllocator")) {
        std.debug.print("failing_allocator_oom_marker: no_failing_allocator skip\n", .{});
        return;
    }
    var fa = std.testing.FailingAllocator.init(std.heap.page_allocator, .{ .fail_index = 0 });
    const a = fa.allocator();
    _ = a.alloc(u8, 8) catch |err| {
        if (err == error.OutOfMemory) {
            std.debug.print("failing_allocator_oom_marker: oom_observed\n", .{});
            return;
        }
        return err;
    };
    std.debug.print("failing_allocator_oom_marker: unexpected_success\n", .{});
}
