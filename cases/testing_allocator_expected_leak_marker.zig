const std = @import("std");

const std = @import("std");
test "expected_leak" {
    const a = std.testing.allocator;
    const mem = try a.alloc(u8, 16);
    _ = mem;
    // intentionally NOT freed — test runner should detect leak
    // this is expected_nonzero_leak_detected, not a lab failure
}
