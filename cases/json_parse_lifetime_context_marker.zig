const std = @import("std");

pub fn main() !void {
    var arena = std.heap.ArenaAllocator.init(std.heap.page_allocator);
    defer arena.deinit();
    const a = arena.allocator();
    const json_str = "{\"synthetic_name\":\"demo\"}";
    const parsed = try std.json.parseFromSlice(std.json.Value, a, json_str, .{});
    defer parsed.deinit();
    _ = parsed.value;
    std.debug.print("json_parse_lifetime_context_marker: ok parsed_lifetime_tied_to_arena\n", .{});
}
