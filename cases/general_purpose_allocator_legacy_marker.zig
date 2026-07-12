const std = @import("std");

pub fn main() !void {
    const has_gpa = @hasDecl(std.heap, "GeneralPurposeAllocator");
    std.debug.print("general_purpose_allocator_legacy_marker: has_gpa={}\n", .{has_gpa});
}
