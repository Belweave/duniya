# A copy, to be deleted

These six `.blood` files are `vendor/bgpu/pkg/bgpu-window` at tag `bgpu-native-v0.1.3` (commit `1602855`),
MIT, copyright José García (see `LICENSE` beside this file). Four things differ from the vendored files:

1. The namespace line: `namespace bgpu_window` is `namespace host.bgpu_window`, because two packages in one
   workspace may not declare the same name.
2. One line of `wayland.blood`, in `describe_shell`:
   `for list in [i.requests, i.events] {` is `for list in [i.requests.clone(), i.events.clone()] {`.
   Blood 0.0.24 refuses the first (`view_escapes`), and so refuses to build any program that opens a window
   through the vendored package, on every system. Blood 0.0.23 accepts the line; 0.0.24 looks to have closed a
   gap, so this was reported to bgpu and not to Blood:
   [bgpu#8](https://github.com/Joseluk/bgpu/issues/8), filed on 27 December 2026 (the reproduction is
   `tools/repros/bgpu-window-refused/run.sh`).
3. `appkit.blood`: the body of the loop in `sort_events` is a function of its own, `sort_event`, and has one step more: a key that
   goes down with Command goes to the program's menu (`performKeyEquivalent:`) and not to the window. The vendored one gives every
   key of a window to the program alone, so a menu's keys never work and Command-Q arrives as Q. `heard_of` beside it is for
   `src/menu_tests.blood`. The menu itself is not here: `src/app_menu.blood`.

4. `lib.blood`, `appkit.blood`, `web.blood`: an event more, `Typed`, for what a key wrote, and `Window.last_was`, how long ago an event was (from AppKit's own time of the
   event for keys, mouse buttons, motion and scrolling). The page tells both by its numbers 7 and the fourth of each event. The other systems say neither.

Nothing else was changed. `package.blood` is not copied (its `ffi`
symbols are in `pkg/host/package.blood`), nor is `web.js`: on a page `pkg/page/web/page.js` answers in its
place, by the same names and numbers. See the whole difference with:

    diff -r vendor/bgpu/pkg/bgpu-window pkg/host/src/bgpu_window

When bgpu#8 is closed, the vendored package builds on the pinned Blood, and it gives keys with Command to the menu (not asked
of bgpu yet; without it Command-Q is Q again): delete this folder, add
`Dep { name: "bgpu_window", allow_ffi: true, caps: [.Env] }` to `pkg/host/package.blood`, set its `ffi` back to
`Ffi {}`, drop the `bgpu_core` and `bgpu_types` deps, and write `bgpu_window` for `host.bgpu_window` in
`src/window.blood` and `src/host_tests.blood`. Then run `pkg/host/tools/window.sh --seconds 3`.

The macOS part has been run (on an Apple M3), and the browser part (`pkg/page/tools/page_check.py`). The Windows, X11 and Wayland parts are carried and compiled but have never been run from here.
