const std = @import("std");
pub fn main() !void {
    if (@hasDecl(std.heap, "ArenaAllocator")) {
        const Arena = std.heap.ArenaAllocator;
        _ = Arena;
        std.debug.print("arena_allocator_exists_marker: ok
", .{});
    } else {
        @compileError("ArenaAllocator missing");
    }
}
