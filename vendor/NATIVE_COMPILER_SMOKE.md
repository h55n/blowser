# Native compiler feasibility in a disposable Linux workspace

Evidence date: 2026-12-30. This is B02 prerequisite evidence, not an engine build or public product release.

The prior official Blood 0.0.21 compiler smoke passed type checking and VM testing but failed native linking because Clang was absent. A compatible, publisher-verified compiler is now available in an isolated prefix. No host package installation, trust changes, privilege changes or compiler-policy changes were made.

## Provenance

Debian 13.8 stable (trixie) official HTTPS InRelease dated 21 November 2026, verified by the preinstalled sqv against the existing Debian archive keyring. Signed amd64 main Packages.xz size 9,679,304 bytes and SHA-256 `be3d7d96a040eda0505c1808cccc67f183bbc05dff0842c50f88e6c396557412` verified before parsing; all seven package records from that exact index are AMD64, version `1:19.1.7-3+b1`. All downloaded sizes and hashes match the signed records.

| Package | Bytes | SHA-256 |
|---|---:|---|
| clang-19 | 116584 | bbb74458d782b7792b61b0eed92746df5e6d033778c045cf8c2b3835b7c4efc4 |
| lld-19 | 1374952 | 756a805e8811d527dd2b5417f016c9342b8631fa9c1ddcd56265c13ae33bf3a4 |
| libllvm19 | 25978316 | db0d614d61345ca710fb73e75105f1ec6e38898fa7b3aa99fa7eb7d8b0a11d57 |
| libclang-cpp19 | 13191148 | a7d2b6df51050834f6ea5c0d5e34869c2298b0bcdaa91eff17ba3db2cd545c47 |
| libclang1-19 | 7623496 | 4e7e2a5fe236e280d32fb529350b3c1cfd9410a964629a57ea079a314c45d7a3 |
| libclang-common-19-dev | 739932 | 4018e40e2d4144fe38c45822e68cca63c1bf6c7872c3073ebb262ad4b2f9b8bc |
| llvm-19-linker-tools | 1263460 | 874a0a5cde797cda3e94e9310a0a9958608f526f177637414a8ce9620c804818 |

Source: https://deb.debian.org/debian/dists/trixie/ and the Debian archive package metadata. Each .deb was inspected for archive members/types/link destinations; none escaped the intended prefix. Extracted package data only with dpkg-deb -x; no maintainer scripts. Prefix 252 MiB. These are not a complete redistributable dependency closure: the disposable Debian runner's existing C library, GCC headers and system libraries were used.

## Actual tests

- ELF64 x86-64; native Debian clang 19.1.7 (3+b1) and LLD 19.1.7.
- Native C stdio fixture compiled and linked using Clang/LLD with warnings treated as errors. Executed and printed `native clang smoke`.
- Two fresh copies of the earlier official Blood hello-world test project, each with separate local HOME and process-only compiler PATH/library path: `blood check` passed, `blood test` picked/executed/passed 1/1, `blood run` printed `hello from hello`. Both runs exited 0.
- Previous Clang-missing failure is retained in prior history; the test environment changed, not the fixture or compiler safety policy.

## Hold

Full Blood Browser engine build, source/license/dependency closure, downstream GNU-style inline assembly compatibility, native window resize reliability and B02 product acceptance remain unverified. The small smoke does not establish full browser support or distribution rights. Do not commit LLVM binaries, private logs or publisher archives into this repository. No main merge.
