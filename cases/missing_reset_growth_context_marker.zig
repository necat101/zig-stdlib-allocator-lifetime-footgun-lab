const std = @import("std");

pub fn main() !void {
    // context: if you forget fba.reset() / arena.reset() in a request loop,
    // memory grows unbounded. This is the HN bug eknkc caught.
    std.debug.print("missing_reset_growth_context_marker: context_ok fba_reset_needed_between_requests\n", .{});
}
