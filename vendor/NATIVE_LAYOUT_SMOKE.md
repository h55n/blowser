# Pinned native layout and raster subsystem feasibility

Evidence date: 30 December 2026. Real upstream source target, not a complete browser.

- Engine exact source commit: `bca333e2837fb2f19c4e7bbf6fe7551f57bafe73`, source archive SHA-256 `8b5c80f83666204bb80fc5738569891ad298f4b0e1ee01f0c331492f1e3531a6`, retained privately for evaluation only.
- Official Blood 0.0.21 and verified Debian Clang/LLD 19.1.7 from the native compiler smoke.
- Original lock SHA-256 `24ddf626f25bc8444e7ff890880573911f246c56dbaa4d0a6abc3341ef6ff960` unchanged throughout. All 11 dependencies pinned to official Blood commit `37743b769c9addf5c6ed0357caede6d6e8979992`.
- The default cache was read-only. Using documented `BLOOD_PKG_CACHE` for a fresh private workspace, ordinary `blood pkg fetch` verified all 11 dependencies (exit 0), followed by `blood pkg fetch --frozen --offline` verifying all 11 (exit 0). Cache 45 MiB. No host ACL, trust or compiler policy changes.

Upstream target is documented in `tests/layout/README.md`. Initial frozen build refused an unaccepted head. Following the compiler's normal guidance, executed `blood check layout.probe.main`: exit 0, 36.278 seconds, max child RSS 1,334,440 KiB, min system available memory 7,270,636 KiB. Then executed `blood build layout.probe.main --frozen -o <private output>`: exit 0, 127.786 seconds, max child RSS 1,617,764 KiB, min available memory 7,097,944 KiB. A 240-second and 2 GiB available-memory guard did not trigger. RSS is a child process maximum, not aggregate process-tree PSS. This is a disposable 9.7 GiB Linux runner, not a supported-device benchmark.

The native binary is 7,905,168 bytes, SHA-256 `e285ead462d61d5fdcc5e80d0e33261019752715af9f22b0c66dd26b6c869796`. No binary imported into Blowser.

## Actual native validation

Original synthetic HTML contains two explicitly sized 120x60 CSS-pixel colored boxes with 20 px left and 12 px top margin. Native HTML/CSS/layout geometry reports boxes at (20,12,120,60) and (20,84,120,60). Repeated native run stdout is identical. Altered box width 160 produces exactly 160x60 bounds. 1280 CSS-pixel viewport reports width 1280 and preserves explicit box width. Original native `LAYOUT_PAIRS=1` raster comparison reports `match` for two identical sources, `differ` for altered width. Missing local fixture is correctly refused (exit 1, NotFound). All other cases exit 0. Exact validation receipt SHA-256 `0b07154d348587a77085d87f5ed09b3a3eb0f1116902c662019097a0d0c8cd0f`.

No web requests or native device input used in these six validation runs. This is a real pinned native static layout/raster subsystem proof; not JS execution, native window, network/TLS, ongoing damage export, conformance, actual browsing, full engine build, distribution clearance or B02/B06/B08 acceptance. Original source, lock, previous refusal evidence and private build remain preserved; no upstream modifications or main merge.
