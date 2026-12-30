#!/bin/sh
# Builds the B03 probe (platform/surface/probe.blood) with the pinned Blood v0.0.21 toolchain.
# Usage: sh build_probe.sh BLOOD_V0_0_21_CLONE OUT_BINARY
#   BLOOD_V0_0_21_CLONE: a clone of https://github.com/anomalyco/blood (any checkout; a detached
#   worktree at 37743b769c9addf5c6ed0357caede6d6e8979992 is made in a scratch directory).
# Needs on PATH: blood 0.0.21, clang-19 or newer. Needs wgpu-native v29 in /usr/local and the
# Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig dev packages (pkg/ui/README.md).
#
# Why a scratch workspace: built as an ordinary downstream `.Blood` dependency (platform/package.blood),
# v0.0.21 compiles pkg/ui's C as external code with -fno-gnu-inline-asm, and pkg/ui/linux/shell_linux.c
# uses inline asm (UI_LINUX_DEP_LIB) for its link records, so the native link fails. As a member of
# the pinned Blood workspace (the way upstream builds ui.smoke.main) the same unmodified ui source builds.
# This script does not re-enable inline asm or change any toolchain policy.
set -eu
clone=$1; out=$2
pin=37743b769c9addf5c6ed0357caede6d6e8979992
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
v=$(blood --version)
case "$v" in "blood 0.0.21 "*) ;; *) echo "need blood 0.0.21, got: $v" >&2; exit 1 ;; esac
ws=$(mktemp -d "${TMPDIR:-/tmp}/b03-ws.XXXXXX")
git -C "$clone" worktree add -q --detach "$ws/blood" "$pin"
test "$(git -C "$ws/blood" rev-parse HEAD)" = "$pin"
mkdir "$ws/blood/pkg/blowser_b03"
cp "$repo/platform/surface/probe.blood" "$ws/blood/pkg/blowser_b03/probe.blood"
cat > "$ws/blood/pkg/blowser_b03/package.blood" <<'MANIFEST'
Package {
    name: "blowser.b03"
    caps: [.Stdio]
    entry: "surface_probe.main"
    deps: [Dep { name: "ui", allow_ffi: true }]
}
MANIFEST
cc=$(mktemp "${TMPDIR:-/tmp}/b03-cc.XXXXXX")
cat > "$cc" <<'CC'
#!/bin/sh
exec clang-19 -DUI_LINUX_HAS_WGPU=1 -I/usr/local/include -L/usr/local/lib -Wl,-rpath,/usr/local/lib "$@"
CC
chmod +x "$cc"
(cd "$ws/blood" && BLOOD_CC="$cc" blood build surface_probe.main -o "$out")
echo "built $out from probe.blood sha256 $(sha256sum "$repo/platform/surface/probe.blood" | cut -d' ' -f1) in $ws/blood"
