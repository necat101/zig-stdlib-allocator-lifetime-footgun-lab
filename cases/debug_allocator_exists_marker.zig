const std = @import("std");

pub fn main() !void {
    const has_debug = @hasDecl(std.heap, "DebugAllocator") or @hasDecl(std.heap, "debug_allocator") or @hasDecl(std.heap, "GeneralPurposeAllocator");
    if (!has_debug) @compileError("no debug allocator found");
    std.debug.print("debug_allocator_exists_marker: ok\n", .{});
}
