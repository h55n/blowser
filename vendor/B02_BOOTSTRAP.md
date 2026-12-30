# Candidate toolchain pins (B02)

The upstream source and toolchain identifiers in pins.json are candidate pins, not a claim that the browser works. Obtain the official immutable Blood release archive for the desired platform. Verify its complete SHA-256 against the published release and pins.json; inspect archive paths and file types before extracting to an isolated versioned directory. The compiled program must report Blood 0.0.21. Use a disposable environment with no personal profiles or credentials. Do not execute an unaudited installer or a network-to-shell pipeline.

For source integration, pin the exact engine repository revision, record an actual source archive SHA-256, retain nested dependency and compiler notices, capture complete license inventory and an ordered patch log, and exclude upstream artwork/branding that is not licensed. A null archive digest indicates that the engine archive has not been imported or verified. Do not advance B02 until two clean native builds from pinned inputs and the P0 interactive evidence pass.

The official Blood v0.0.21 UI package documents Clang 19+, Vulkan, wgpu-native v29 and native display/text development packages for the Linux window path. Compiler native linking itself requires Clang 16+. The upstream engine's source-build estimate is about 17 GB working RAM and recommends at least 20 GB combined RAM and swap; allocate a suitable isolated runner before attempting the full build.

Official references:
- https://github.com/anomalyco/blood/releases/tag/v0.0.21
- https://github.com/anomalyco/blood/blob/37743b769c9addf5c6ed0357caede6d6e8979992/pkg/ui/README.md
- https://github.com/context-dot-dev/blood-browser/tree/bca333e2837fb2f19c4e7bbf6fe7551f57bafe73

Blood is pre-alpha. The upstream TLS and cryptography components are unaudited; do not use them for production user traffic. No binaries are bundled in this candidate.

## Offline pin metadata check

Run `python3 -I vendor/validate_pins.py` and `python3 -I tests/cases/B02/test_validate_pins.py -v`. The validator checks only schema 1 metadata. A valid record always reports B02 held; it does not authenticate hashes, read archives, verify extraction or prove builds. Unknown evidence labels require reviewed schema/tool changes. The existing native downstream failure remains recorded; no dependency version or trusted source changed.
