# Metal on iOS: the back end is there but ends the program

*Sent: https://github.com/Joseluk/bgpu/issues/39*

**Found with bgpu 0.1.4, Blood 0.0.26, iOS 27.3 simulator (arm64), Xcode 27.3 beta. With the patch below a game draws in the simulator and on an iPhone. The patch applies unchanged to 0.1.5, which was not run on iOS.**

This is a request with a patch: would you take Metal on iOS?

Blood builds `bgpu` for `ios-arm64` and `ios-sim-arm64` (`std.os.target()` is `.MacOs` there), and nearly all of `bgpu-metal` and `bgpu-hal/metal` works as it is. What stands
in the way, in the order in which it is met:

1. `bgpu-metal/support.blood`, `Objc.load`: AppKit is one of the frameworks that must open, and iOS has none, so it fails with `LoadError`.
2. `MTLDevice` on iOS does not know `isLowPower`, `isHeadless` and `isDepth24Stencil8PixelFormatSupported` (`API_UNAVAILABLE(ios)` in `MTLDevice.h`): an unrecognized selector ends the program in
   `Instance.enumerate_adapters` and in `Query.ask`.
3. `Instance.create_surface` takes `.AppKit` alone. `.UiKit { ui_view }` is in `bgpu_types` and could be taken when the view's own layer is a `CAMetalLayer` (`+layerClass`): then no message is needed that only
   `NSView` has.
4. `CAMetalLayer` on iOS does not know `setDisplaySyncEnabled:`.
5. `Surface.window` finds a `UIWindow` through the layer's delegate, and `occlusionState` is `NSWindow`'s alone.

6. The simulator says `supportsFamily:` 2 at most and no to `iOS_GPUFamily3_v1`, so the downlevel flags `BASE_VERTEX`, `INDIRECT_EXECUTION` and `COMPARISON_SAMPLERS` are missing and a draw with a base vertex is
   refused. It draws with the Mac's GPU, and draws it right. Comparison samplers work there from the fragment stage; from the vertex stage they always answer 0.

The patch below asks with `respondsToSelector:` before each of these, takes `.UiKit`, lets AppKit be missing, and counts a device with `simulator` in its name as one that has 6. About 30 lines; nothing changes on macOS.

Seen while reading and not patched:

- `supportsFeatureSet:` is deprecated since iOS 16 (macOS 13) for `supportsFamily:`; `Query.ask` still goes by it for most limits.
- `MTLCopyAllDevices` is on iOS since 18.0. Before that `Runtime` finds no such symbol and there is no adapter; `MTLCreateSystemDefaultDevice` would give the one there is.
- `FormatCaps.of` calls `Depth32Float` `SAMPLED_LINEAR` everywhere ("from Apple's table of features"), and `FLOAT32_FILTERABLE` is always set. Apple's table (October 2026) has Filter for `Depth32Float` and
  `R32Float` from Apple9 on; an A14 or A15 has it not, which `MTLDevice.supports32BitFloatFiltering` says. `TEXTURE_COMPRESSION_BC` is always set too, and iPhones before Apple9 lack it (`supportsBCTextureCompression`).
