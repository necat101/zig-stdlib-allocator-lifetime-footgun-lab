const std = @import("std");

pub fn main() !void {
    const has_sfa = @hasDecl(std.heap, "StackFallbackAllocator");
    std.debug.print("stack_fallback_allocator_exists_marker: has_sfa={}\n", .{has_sfa});
}
