const std = @import("std");

pub fn main() !void {
    if (!@hasDecl(std.heap, "StackFallbackAllocator")) {
        std.debug.print("fallback_secondary_success_marker: no_sfa skip\n", .{});
        return;
    }
    var buf: [16]u8 = undefined;
    var sfa = std.heap.StackFallbackAllocator.init(std.heap.page_allocator, &buf);
    const a = sfa.get();
    // allocate more than fallback buffer to hit secondary allocator
    const mem = try a.alloc(u8, 128);
    _ = mem;
    std.debug.print("fallback_secondary_success_marker: ok secondary_used\n", .{});
}
