# [FORGE] B03 evidence · native surface feasibility

Three runs are recorded, newest first. Run 1 (first head fae9157) is kept unchanged as the
original red receipt in `evidence/results.json` and `evidence/probe.log`. Run 2 (`evidence/run-2/`)
answers the first PR #48 review and run 3 (`evidence/run-3/`) the re-review of 54b1f45, both under
the follow-up lease (#3 comment 8217103378). Every result here is a candidate artifact from this
cloud device, not an independent reproduction.

## Run 3 · second follow-up (rect revalidation, memory identity, reap status, configure-loss repro)

Probe and binary are the same as run 2 (probe sha256 e2a33e12…, binary 801d2538…).

Changes after the re-review:
- `settle()` reads the rect again after its 0.4 s wait and returns `rect_drift` when it no longer
  equals the requested size. `resize_step()` checks again at capture. B03-2 fails if its initial
  640x400 setup doesn't settle, and each scale step fails if the rect changed or isn't 640x400 at capture.
- `pss_tree()` records each process's start time from /proc/PID/stat, visits each pid once, stops
  after 64, and checks the start time again after sampling. `pss_kib` is null unless the sample is
  complete (a partial sum goes to `partial_kib`). Still provisional; B05 owns measurement.
- Probe and compositor teardown report `exited`, `killed`, `terminated` or `not_reaped`; a
  `not_reaped` child makes the run fail. The close case records whether the probe was reaped.
- `test_harness.py`: 11/11 on this head; on 54b1f45, 3 FAIL and 1 ERROR (rect drift twice, null
  total for incomplete memory, process identity) and 7 ok (`run-3/test_harness-*.log`).

Results (`run-3/results.json`), teardown probe `exited`, sway `terminated`:
- **B03-1: FAIL.** Settled resizes 6/6 and rapid starts 5/5 pass; rapid bursts 1/5. Failures:
  `compositor_transaction` 3 (sway stopped at 871x557, 924x588, 871x557), `client_configure` 1
  (sway at 1083x681, client last configured 1030x650). In each compositor failure sway's rect equals
  the probe's last configure.
- **B03-2: pass on this device.** Setup settled; sway reported each requested scale exactly; the
  rect held at 640x400 at every capture; fresh input after every transition; 300/300 presses.
- Memory (provisional): complete, one process, PSS 149,197 KiB.

Fractional scale: sway's fractional output scaling (1.5, 1.25) is verified by its own report and
by the presses. The probe reported a host backing scale change only on 1→2 (2.0) and on the return
to 1 (1.0). So there is no evidence of fractional client buffers; the client's buffer scale stays
an integer and the compositor scales it. Native fractional rendering is unproven and probably absent
(pkg/ui uses integer `wl_surface.set_buffer_scale`; no wp-fractional-scale use found in its source).

### Configure loss · minimal reproducible description
`python3 -I tests/cases/B03/repro_configure_loss.py ./b03-probe OUT 10` (`run-3/repro.json`):
1. Private headless sway, probe window floating.
2. `resize set 700 450`; wait until sway and the probe both report it.
3. Send 12 `resize set` commands back to back: 500x340, 553x371, … 1083x681 (53x31 pt steps).
4. Wait 8 s for sway's rect and a probe configure of exactly 1083x681; if only the configure is
   missing, watch 20 s more.
Observed in 10 runs: 2 ok; 7 `client_configure` (sway at 1083x681, the probe received only 3–4 of
the 12 configures, ending at an intermediate size, and no late configure within 20 s, so it was
lost, not delayed); 1 `compositor_transaction` (sway stopped at 924x588, the probe's last configure).
A later single resize always works. Not root-caused; no upstream issue filed (owner authorization
needed). Reading of the source only: the Wayland host acks every configure
(pkg/ui/linux/wayland_linux.c:739-747) and pushes `EV_RESIZE` through a coalescing inbox
(pkg/ui/linux/shell_linux.c:102-109, 179, 212).

### Untested
D1 hardware, a hardware GPU, real input devices, the X11 path (its host scale is fixed at 1.0),
Windows, macOS, fractional client buffers, sub-point pointer accuracy, production surface/tile
damage/queue (not implemented), downstream `.Blood` build (B02 blocker), wgpu-native provenance
(unverified).

## Run 2 · first follow-up head 54b1f45 (stricter harness)

Probe: platform/surface/probe.blood sha256 e2a33e125e59f745fe289b6f37c801b2fa88b54f56903766f008425b2ed354cf
(adds a `B03 SCALE milli=` line whenever the host-reported backing scale changes; removes the
unused FRAME line). Binary sha256 801d25382f170138842d52627d2820878caee36d3f2e2a9d142ccfaf83eafc6b,
identical across two clean `build_probe.sh` builds. Same device and inputs as run 1.

Commands:
```
python3 -I tests/cases/B03/test_harness.py                 # 9/9 ok   (evidence/run-2/test_harness-head.log)
# same test file against the fae9157 harness:                 5 FAIL, 2 ERROR, 2 ok (…-on-fae9157.log)
sh tests/cases/B03/build_probe.sh <blood clone> ./b03-probe
python3 -I tests/cases/B03/run_b03.py ./b03-probe ./out     # exit 1 (B03-1 fails)
```

Review findings and what changed:
1. `settle()` now uses a monotonic deadline and a probe-log boundary taken before each command. It
   accepts only a compositor rect read after the command that equals the requested size, and only a
   configure line logged after the boundary for exactly that size. Each failing step gets one class:
   `compositor_transaction` (sway never reports the requested rect), `client_configure` (sway does,
   the probe logs no configure of that size) or `client_present` (configured, but the composited
   frame doesn't fill the rect with that size's layout). Burst size, burst count and pass criteria
   are unchanged.
2. B03-2 rejects any step where sway's reported output scale differs from the requested one, and
   requires probe input logged after the transition. The probe's own backing scale is recorded per
   step but is not an acceptance criterion.
3. `pss_tree()` walks only the probe's own descendants through `/proc/PID/task/*/children`, reports
   `complete` or `incomplete` with each problem, and is labelled provisional (B05 owns measurement).
   `ps` is no longer called.
4. `vpointer.py` bounds message size (4096), unread buffer (1 MiB), framing, EOF and timeouts with
   a monotonic deadline. Compositor, probe and pointer are closed and reaped on every exit path,
   including a failed start. The host session's DISPLAY, WAYLAND_DISPLAY and SWAYSOCK are removed.
5. Build and dependency status restated below, unchanged in substance.

Regression tests (`test_harness.py`, fakes only): a stale configure line before the boundary, a
stale compositor rect, a client that configures but keeps the old frame, a compositor that ignores
a scale request, and unreadable memory samples. On the fae9157 harness 5 fail and 2 error (the
present-failure class didn't exist); the 2 control tests pass on both.

Results (evidence/run-2/results.json):
- open, close: pass.
- **B03-1: FAIL.** Settled resizes 6/6 pass; each rapid run's start resize 5/5 passes. Rapid bursts
  1/5 pass. All 4 failures are `client_configure`: sway reports the final 1083x681 rect, but the
  probe's last configure is an intermediate size (1030x650 three times, 924x588 once) and no later
  configure arrives within 8 s. No `compositor_transaction` failure in this run (run 1 had two).
  Not root-caused. The Wayland path acks every configure (pkg/ui/linux/wayland_linux.c:739-747) and
  pushes `EV_RESIZE` through a coalescing inbox (pkg/ui/linux/shell_linux.c:102-109, 179, 212);
  the inbox is the first place to look. This is a reading of the source, not a proven cause.
- **B03-2: pass on this device.** For requested scales 1, 2, 1.5, 1.25, 1, sway reported exactly
  that scale each time, fresh input was logged after every transition, and 60/60 presses passed at
  each scale (300/300). The probe logged backing scale 2.0 after 1→2 and 1.0 after the return to 1,
  and no change for 1.5 and 1.25. So at fractional scales the client draws at an integer backing
  scale and the compositor scales it, as expected from pkg/ui's integer `wl_surface.set_buffer_scale`.
  Pointer mapping held; rendering at fractional scales is not native resolution.
- Memory (provisional): status complete, one process, PSS 149,163 KiB at 60.8 s. Includes
  llvmpipe's GPU memory.

Unchanged blockers and limits:
- **B02 blocker:** building `platform/` as an ordinary downstream `.Blood` dependency still fails
  (inline asm disabled for fetched C, pkg/ui/linux/shell_linux.c:12-19). The pinned-workspace build is
  feasibility evidence only. The compiler policy is not changed or bypassed.
- **wgpu-native provenance unverified:** sha256 cf614af8…5264636b4 recorded, but no publisher
  digest could be read (the release page lists assets only by script; its asset endpoint answered
  403). Not a trusted dependency until checked.
- The probe is not the production surface: no tiles, damage tracking, present sequencing or bounded
  queue.

## Run 1 · first head fae9157 (original red receipt)

Lease: #3 comment 8216219568 (worker Forge, base b57702d5a688f2cf5f6b4d5b5c5b433a6d9c8acb, paths
`platform/` and `tests/cases/B03/`, expiry 2026-12-30 11:20 UTC). Device: cloud container, Ubuntu
24.04.5 x86_64, 4 vCPU, no GPU; Vulkan = Mesa llvmpipe (software); compositor = sway 1.9 headless
backend, pixman renderer. Not D1 hardware.

## Inputs
| Item | Identity |
|---|---|
| Blood toolchain | v0.0.21 `blood-0.0.21-linux-x86_64.tar.gz` sha256 d04da5052614a835d88a8b8f8e6a49d1a0351bdb8d20b0428f71d397247ab53c (matches release SHA256SUMS.txt and #3 preflight); `blood 0.0.21 (#ecd70744)`; installer sha256 56f2d69efbca86a911f67daf073b426152a68a7cae29757f5aa83f20b8008a10 |
| Blood source | anomalyco/blood 37743b769c9addf5c6ed0357caede6d6e8979992 (tag v0.0.21); `blood pkg lock` hashes: ui blake3:96a58ec2…297d7d, abi blake3:822d120d…2209 |
| wgpu-native | v29.0.0.0 `wgpu-linux-x86_64-release.zip` sha256 cf614af80f23c6364a13f6569e7ae4ca7367ebf6062e3d3d6e80e205264636b4. Not independently checked against a publisher digest (the release page could not be read from this session) |
| System | clang 19.1.1, Ubuntu packages libwayland-dev, libxcb1-dev, libxcb-randr0-dev, libxkbcommon-dev, libfreetype-dev, libharfbuzz-dev, libfontconfig-dev, mesa-vulkan-drivers, sway, grim |
| Probe | platform/surface/probe.blood sha256 3f40ca3f20db391b4cc3a6f1706c92d42496d80f080d42823d47b0712a06b5f5; binary sha256 51d29f2947f0fc282aa4da79bfa9f6f9c0d71033b91e67d986fef7f7d4c5c236, identical across two clean builds |

## 1. Compiler and headless (not native-window proof)
- `blood check` in platform/ (downstream form, package.blood): ok.
- `blood build` in platform/ as a downstream `.Blood` dependency: **fails**. v0.0.21 compiles fetched C with `-fno-gnu-inline-asm`, and pkg/ui/linux/shell_linux.c lines 12–19 use inline asm (`UI_LINUX_DEP_LIB` link records): `error: GNU-style inline assembly is disabled` (4 errors), `native link failed`. Not worked around: inline asm stays disabled.
- `tests/cases/B03/build_probe.sh`: same unmodified probe built as a member of a scratch worktree of the pinned Blood workspace (how upstream builds `ui.smoke.main`): ok, about 25 s.
- Upstream `ui.smoke.main --headless-render out.png --frames 2`: PNG 1280x800 written, rc 0. Headless only.

## 2. Native window (real xdg-shell toplevel)
`python3 -I tests/cases/B03/run_b03.py PROBE OUT` starts a private sway, a persistent zwlr virtual pointer (vpointer.py, stdlib raw Wayland wire protocol) and the probe, then drives sway IPC and reads composited frames with grim.
- open: pass. sway maps app_id `blowser-b03-surface-probe` as an xdg_shell toplevel; pixels read back from the compositor, not from the client.
- close: pass. Killing the toplevel ends the loop, `B03 CLOSED frames=…`, exit 0.

## 3. B03-1 Resize → damage updates without clipping: **FAIL (rapid resize)**
- Settled resizes 700x450, 1000x700, 480x320, 1200x780, 481x333, 777x555: 6/6 pass. After each, sway's rect equals the probe's last resize event, the magenta frame is present at 20 sample points on all four edges, and all 12 cell centres have the colour laid out for the new size.
- Rapid burst (12 resizes without waiting, 500x340 → 1083x681): 1/5 pass in evidence/results.json; 3/8 in a separate repeat. Two failure shapes, each in several runs:
  - sway reports the final 1083x681 rect but the client never logs the final configure within 8 s and keeps presenting an older size (871x557, for example) with correct, unclipped content: 13 edge or cell samples fail because the window area beyond the old frame shows the compositor background (capture b03-1-rapid-2, regenerated by the harness; not committed because binary files hold scope review).
  - sway itself stays at an intermediate rect (818x526 or 871x557); the client's frame for that size is correct.
- A later resize recovers in every run. Root cause not established: candidates are configure coalescing in pkg/ui/linux/shell_linux.c (its event inbox coalesces) or sway transaction timing. No retries are hidden: every run counts.

## 4. B03-2 Move between scales → pointer matches rendered target: **PASS on this device**
Real output scale transitions 1 → 2 → 1.5 → 1.25 → 1 (`swaymsg output HEADLESS-1 scale S`), window 640x400 pt. At each scale, for all 12 cells, presses at the centre and 3 pt inside each edge (60 presses per scale, 300 total): the probe's hit index equals the cell, and the composited physical pixel under the press point is that cell's colour. 300/300. Fractional 1.5 and 1.25 included. Pointer mapping is only as precise as sway's logical integer cursor; sub-point accuracy is untested.

## 5. Negative paths
- No display (WAYLAND_DISPLAY and DISPLAY unset): `ui linux: no Wayland (WAYLAND_DISPLAY) or X11 (DISPLAY) display…`, `B03 OPEN failed`, exit 2, no crash.
- No Vulkan driver (VK_ICD_FILENAMES pointing nowhere) under sway: wgpu reports no adapter, then pkg/ui falls back and prints the same misleading "no Wayland or X11 display" line; `B03 OPEN failed`, exit 2, no crash.

## 6. Memory
Linux PSS of the probe process tree 60 s after open, after both cases: 149,791 KiB (one process). With llvmpipe, GPU memory is ordinary process memory, so this figure includes the renderer's allocations; it is not comparable to a hardware-GPU build and is far above the 75 MiB stretch target.

## Limits
- Software Vulkan and a headless compositor stand in for D1; no physical display, no hardware GPU, no real input device, no X11 path tested (the X11 host has a fixed scale of 1.0).
- The probe draws ui rects, not engine pixels; tile damage, present sequence numbers and the bounded event queue from the plan are not implemented yet.
- package.lock not committed (lockfiles need a separate assignment); regenerate with `blood pkg lock`.
- Windows and macOS not attempted.
