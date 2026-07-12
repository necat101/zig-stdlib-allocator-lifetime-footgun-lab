const std = @import("std");

pub fn main() !void {
    if (@hasDecl(std.heap, "DebugAllocator")) {
        var dbg = std.heap.DebugAllocator(.{}){};
        defer _ = dbg.deinit();
        const a = dbg.allocator();
        const mem = try a.alloc(u8, 8);
        a.free(mem);
        std.debug.print("debug_allocator_deinit_status_marker: ok\n", .{});
    } else if (@hasDecl(std.heap, "GeneralPurposeAllocator")) {
        var gpa = std.heap.GeneralPurposeAllocator(.{}){};
        defer _ = gpa.deinit();
        const a = gpa.allocator();
        const mem = try a.alloc(u8, 8);
        a.free(mem);
        std.debug.print("debug_allocator_deinit_status_marker: ok gpa\n", .{});
    } else {
        std.debug.print("debug_allocator_deinit_status_marker: no_debug_allocator skip\n", .{});
    }
}
