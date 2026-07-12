const std = @import("std");

pub fn main() !void {
    var buf: [64]u8 = undefined;
    var fba = std.heap.FixedBufferAllocator.init(&buf);
    // ownsSlice was removed in 0.14; check if anything similar exists
    const has_owns = @hasDecl(@TypeOf(fba), "ownsSlice") or @hasDecl(@TypeOf(fba), "owns_ptr");
    std.debug.print("fba_owns_ptr_context_marker: has_owns={}\n", .{has_owns});
}
