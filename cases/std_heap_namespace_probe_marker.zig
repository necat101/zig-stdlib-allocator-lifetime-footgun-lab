const std = @import("std");

pub fn main() !void {
    const heap = std.heap;
    _ = heap;
    std.debug.print("std_heap_namespace_probe_marker: ok\n", .{});
}
