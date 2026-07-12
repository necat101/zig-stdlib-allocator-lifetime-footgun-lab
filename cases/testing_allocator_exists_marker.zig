const std = @import("std");

pub fn main() !void {
    if (!@hasDecl(std.testing, "allocator")) @compileError("std.testing.allocator missing");
    const ta = std.testing.allocator;
    _ = ta;
    std.debug.print("testing_allocator_exists_marker: ok\n", .{});
}
