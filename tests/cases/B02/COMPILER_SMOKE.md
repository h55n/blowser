# Compiler-only smoke evidence, 30 Dec 2026

Review-controlled Linux x86_64 cloud environment, approximately 9.7 GiB RAM and no swap. No compiler packages were installed on the host. No user PC or credentials used.

Official immutable asset: blood-0.0.21-linux-x86_64.tar.gz, 131,614,177 bytes, SHA-256 d04da5052614a835d88a8b8f8e6a49d1a0351bdb8d20b0428f71d397247ab53c, matched the published release digest. Safe archive inspection: 86 members, 67 regular files and 19 directories, no links or path escapes. Extracted under dedicated temporary directory. Compiler invoked with a fresh HOME and no credential environment variables.

Observed:
- blood --version: blood 0.0.21 (#ecd70744, store vintage #84dcf744).
- Initial new command with --frozen: refused; the new command does not use a frozen store. Retained this negative outcome, then used documented blood new hello.
- blood new hello: exit 0, produced standard generated smoke package.
- blood check: exit 0, 'ok: check'.
- blood test: exit 2, native linking refused because clang was not found.
- blood run: exit 1, native linking could not start clang.
- blood test --engine vm: exit 0, one test selected/executed/passed, zero failed/skipped/refused.

The VM test and compiler typecheck are actual compiler evidence, not native window, renderer, performance, browser build or compatibility evidence. B02 full native build and two clean repetitions remain blocked. Do not mark B02 accepted.
