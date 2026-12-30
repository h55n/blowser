# Pinned upstream source audit (B02, 30 Dec 2026)

**Status: source audit verified; distributable source import and native build held.**

Exact public upstream: https://github.com/context-dot-dev/blood-browser/tree/bca333e2837fb2f19c4e7bbf6fe7551f57bafe73

- Git commit: `bca333e2837fb2f19c4e7bbf6fe7551f57bafe73`
- Git tree: `c8bb0a4a06d4b88277ad060484aa56104b203ae6`
- Read-only bare Git fetch at exact commit, `git fsck --full --no-reflogs FETCH_HEAD` passed.
- 3,022 source blobs: 2,943 regular mode 100644 and 79 executable mode 100755; no symlinks or submodules.
- Two locally generated `git archive --format=tar FETCH_HEAD` streams: each 44,564,480 bytes, SHA-256 `8b5c80f83666204bb80fc5738569891ad298f4b0e1ee01f0c331492f1e3531a6`. Every regular archive entry independently matched its Git blob hash and executable mode; exact entry set matched the tree, no traversal paths. No archive extraction, installer or upstream code execution.
- This is a local full-tree **audit archive**, not a publisher-provided immutable artifact, not a licensed distribution subset and not a verified vendor import. It includes restricted branding and held test assets. It was not published or added to Blowser. The product manifest's engine archive digest remains null until the reviewed distribution/import scope is defined.

## Pinned notice objects

| Upstream path | Bytes | SHA-256 |
|---|---:|---|
| LICENSE | 1099 | 6171ba732d535fac659da8ae923e4cc5b3b6e910650ca0525f817f93b59870ad |
| THIRD-PARTY.md | 7144 | b9259000b0297dabc582f23e155a5314dd533df866283f0564fd1e90f2ddab54 |
| UNICODE-LICENSE.txt | 3542 | d52e2e604acfd726a07f023925bf5c60fb000004f01af2354bab37080ae16ce4 |
| pkg/fonts/OFL.txt | 4725 | e0f20018e350e0b1ba1b4d91999a635a5214d329630ef9f9c6af396f6d2788fa |
| pkg/avif/NOTICE | 1119 | 8b9d5a48c7deaf6e3ce828622281df844be2a2a5c26eeb023b1143db4bc23094 |
| pkg/webcrypto/LICENSE | 1064 | b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021 |
| packaging/blood-notices.md | 24586 | c1034ffac4c6c1a9bc11f2fa3f1dde89cc6ab7ffb516014e1257919e4c916266 |

## Required attribution inventory before import/distribution

Derived from the pinned [upstream notice](https://github.com/context-dot-dev/blood-browser/blob/bca333e2837fb2f19c4e7bbf6fe7551f57bafe73/THIRD-PARTY.md) and confirmed object presence. This documents review obligations, not legal clearance.

- Unicode V3 and word-list notices: `pkg/fonts/unidata.blood`, `pkg/unorm/`, `pkg/engine/js/{intl_data,temporal_data,date_names}.blood`, `pkg/layout/{thai_data,sea_words_data}.blood`; retain UNICODE-LICENSE.txt and applicable notices.
- SIL OFL 1.1 fallback font: `pkg/fonts/fallback_data.blood` and `pkg/fonts/OFL.txt`.
- MPL 2.0 Public Suffix List: `pkg/net/suffixes.blood`; retain separate applicable terms.
- Blood MIT and dependency notices: `pkg/webcrypto/LICENSE`, `packaging/blood-notices.md`.
- AV1 tables: `pkg/avif/NOTICE`; fdlibm retained inline in `pkg/engine/js/num_math.blood`; Arm MIT notice for `pkg/engine/js/num_pow.blood` requires complete applicable text before distribution.
- Khronos inline notice `pkg/engine/web/webgl_names.blood`; WHATWG tables `pkg/html/{encoding_tables,entities_table}.blood`; WPT IDL `tools/idl/` and 27 generated `pkg/engine/web/gen_*.blood`: obtain and retain full applicable notices.
- W3C counter-style attribution in `THIRD-PARTY.md` and `pkg/layout/counter_sets.blood`.
- Conditional Windows MinGW runtime/ZPL terms: confirm actual runtime dependency and complete notices if shipped.

Exclude product distribution of upstream website `apps/web/` (173 tracked files, including 39 `apps/web/public/brand/`), `docs/assets/` (2 files, 41 brand/art paths combined), unused website fonts and their artwork. Hold upstream `tests/` (666 paths) and `bench/` (295 paths), including the 29 test corpus asset paths; do not import without separate licensing review. External fetched test suites are not included in the audited tree. Do not use upstream Context branding or photos. Exact source object presence is not evidence that all transitive dependencies, bundled assets or build closure are legally ready. Review complete distribution closure, provenance, notices and GPL/MPL compatibility before any release.

No engine binaries built, no production use, no redistribution, no policy changes and no B02 acceptance. Next gate remains a supported pinned downstream native build twice in a suitable isolated runner, followed by actual interactive and incremental native rendering evidence.
