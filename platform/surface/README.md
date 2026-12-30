# platform/surface · B03 native surface probe

`probe.blood` opens one native window through Blood's own `ui` package (Blood v0.0.21, MIT) and fills
it edge to edge with a 4 pt magenta frame around a 4 x 3 grid of click targets. It logs resize
(`B03 RESIZE w16 h16`, logical points x 16), the host-reported backing scale on each change
(`B03 SCALE milli`), pointer down, hit (`B03 HIT ix`) and close events to stderr. It is a feasibility probe for tests/cases/B03, not product chrome: no engine pixels, no
tiles, no damage tracking of its own yet.

Native code: pkg/ui's Linux host (C: Wayland xdg-shell with X11/XCB fallback, wgpu-native v29 over
Vulkan, HarfBuzz/FreeType/Fontconfig). Blowser adds no C. Failure path: if no window can be opened
(no display, no Vulkan adapter) it prints `B03 OPEN failed` and exits 2 without crashing.

Build and run: `sh tests/cases/B03/build_probe.sh` then `python3 -I tests/cases/B03/run_b03.py`. See
tests/cases/B03/EVIDENCE.md for why the build uses a scratch copy of the pinned Blood workspace.
