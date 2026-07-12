const std = @import("std");
pub fn main() !void {
    if (@hasDecl(std.heap, "FixedBufferAllocator")) {
        const FBA = std.heap.FixedBufferAllocator;
        _ = FBA;
        std.debug.print("fixed_buffer_allocator_exists_marker: ok
", .{});
    } else {
        @compileError("FixedBufferAllocator missing");
    }
}
