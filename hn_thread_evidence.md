# HN Thread Evidence — Leveraging Zig's Allocators

Thread: https://news.ycombinator.com/item?id=40682863
Title: Leveraging Zig's Allocators
URL: https://www.openmymind.net/Leveraging-Zigs-Allocators/
Comments fetched: 119

Full sanitized comment dump: `hn_comments_sanitized.json`

## Key comment IDs referenced in README

### 40690367 — @eknkc

I think the last sample needs a `fba.reset()` call in between requests.

BTW, I used zig a lot recently and the opaque allocator system is great. You can create weird wrappers and stuff.

For example, the standard library json parser will parse json, deserialize a type that you requested (say, a struct). But it needs to allocate stuff. So it creates an arena for that specific operation and returns a wrapper that has a `deinit` method. Calling it deinits the arena so you essentially free everythi

### 40690220 — @gizmo

I'm not 100% sure how Zig allocators work but it looks like the arena memory is getting re-used without zeroing the memory? With slight memory corruption freed memory from a previous request can end up leaking. That's not great.

Even if you don't have process isolation between workers (which is generally what you want) then you can still put memory arenas far apart in virtual memory, make use of inaccessible guard pages, and take other precautions to prevent catastrophic memory corruption.

### 40690968 — @hinkley

When I read json I always end up holding onto values from some of the keys. Sometimes the keys too if the node is abstract enough.

I assume the receiver then has to know it has to clone all of those values, yes?

That seems a little tricky for general code and moreso for unit tests.

### 40691004 — @CyberDildonics

Why wouldn't this be better done with a class that takes care of its memory when it goes out of scope?

### 40691010 — @anonymoushn

There are no automatically-invoked destructors in Zig.

### 40690532 — @keybored

Deinit in O(1) seems to be a big attraction of arenas.

### 40692838 — @anonymoushn

It would prevent you from writing the bug at the top of the thread.

I have stopped considering this sort of thing as a potential addition to the language because the BDFL doesn't like it. So realistically we must remember to write reset, or defer deinit, etc. This sort of case hurts a little, but people who are used to RAII will experience more pain in cases where they want to return the value or store it somewhere and some other code gains responsibility for deinitializing it eventually.

### 40691479 — @10000truths

memset is the golden example of an easily pipelined, parallelized, predictable CPU operation - any semi-modern CPU couldn't ask for easier work to do. Zeroing 8 KB of memory is very cheap.

If we use a modern Xeon chip as an example, an AVX2 store has a throughput of 2 instructions / cycle. Doing that 256 times for 8 KB totals 128 cycles, plus a few extra cycles to account for the latency of issuing the first instruction and the last store to the L1 cache. With a 2 GHz clock frequency, it still 

### 40692825 — @toast0

Zeroing memory is very cheap, but not zeroing it is even cheaper.

Zeroing memory on deallocation can be important for sensitive data. Otherwise, it makes more sense to zero on allocation if you know that it's needed because the allocated structure will be used without initilazation and the memory isn't zero by guarantee (most OSes guarantee newly allocated memory will be zero, and have a process to zero pages in the background when possible)

### 40690770 — @ctxcode

These kind of tactics work for simple examples. In real world http servers you'll retain memory across requests (caches) and you'll need a way to handle blocking io. That's why most commonly we use GC'd/ownership languages for this + things like goroutines/tokio/etc.. web devs dont want to deal with memory themselfs.

### 40690840 — @samatman

It scales to complex examples as well. Retained memory would be handled with its own allocator: for a large data structure like an LRU cache, one would initialize it with a pointer to the allocator, and use that internally to manage the memory.

Blocking (or rather, non-blocking, which is clearly what you meant) IO is a different story. Zig had an async system, but it had problems and got removed a couple point releases ago.  There's libxev[0] for evented programs, from Mitchell Hashimoto. It's 

### 40690797 — @sph

Off the top of my head, I was wondering... for software like web services, isn't it easier and faster to use a bump allocator per request, and release the whole block at the end of it? Assuming the number of concurrent requests/memory usage is known and you don't expect any massive spike.

I am working on an actor language kernel, and was thinking of adopting the same strategy, i.e. using a very naive bump allocator per actor, with the idea that many actors die pretty quickly so you don't have t

