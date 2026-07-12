const std = @import("std");

pub fn main() !void {
    const has_failing = @hasDecl(std.testing, "FailingAllocator");
    std.debug.print("failing_allocator_exists_marker: has_failing={}\n", .{has_failing});
}
