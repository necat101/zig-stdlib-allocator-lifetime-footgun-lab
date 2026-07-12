const std = @import("std");

pub fn main() !void {
    if (!@hasDecl(std.heap, "StackFallbackAllocator")) {
        std.debug.print("fallback_primary_success_marker: no_sfa skip\n", .{});
        return;
    }
    var buf: [64]u8 = undefined;
    var sfa = std.heap.StackFallbackAllocator.init(std.heap.page_allocator, &buf);
    const a = sfa.get();
    const mem = try a.alloc(u8, 16);
    _ = mem;
    std.debug.print("fallback_primary_success_marker: ok\n", .{});
}
