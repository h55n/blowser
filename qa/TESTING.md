# Quality gates

## Test ladder

1. P0 tooling owner discovers actual supported compiler commands. Commit a documented clean build, format, static check, unit, fixture, UI, benchmark and package interface with pinned versions. Do not invent passing commands or silently skip unsupported tooling.
2. Each PR runs static and formatting checks first, dependency/license diff, clean compile, unit tests, contract tests, local deterministic smoke and relevant cases. UI changes require screenshots and keyboard assertions. Engine changes run DOM, layout, JS and recovery suites. No secrets in PR jobs. Always attach raw evidence including failure logs.
3. Nightly run supported OS matrix, pinned relevant Web Platform Tests and Test262 subsets, rendering comparisons, restart and storage migration, task suite and 8-hour soak. Record revision, shard, selected, passed, failed, timed out, skipped and reasons. Upstream passes never substitute for Blowser results.
4. Candidate release runs all cases on each claimed platform plus manual accessibility, installation, update and rollback on real hardware. CI VMs supplement physical devices. Reproduce on a second clean builder. Investigate artifact differences. No hidden retries. A flaky required test blocks until explained and fixed.

## Fixture set and compatibility

Host deterministic local fixtures with fixed seeds, a virtual clock where useful and test-only certificate trust scoped to the fixture. Include long article, 100-row table, nested grid, SVG, multilingual form, RTL page, image gallery, JS app, redirected link, slow stream, tiny open-codec video, iframe and downloads. Pair each with expected text, focus target, geometry and network events. Reference screenshots are advisory where engine differences are valid.

After security clearance run consented test profiles only. Grade tasks A complete, B minor cosmetic issue, C workaround, D blocked, U untested. Record site, date, OS, version and steps. Test Wikipedia search and navigation, GitHub public repository browsing, MDN code samples, a test webmail draft, document editor save/reopen, map pan, open video seek, call loopback with test devices, PDF download and file upload to a controlled endpoint. Never make purchases or send real messages. Require A on critical reads, input, saves and permission tasks, A/B for other advertised tasks. Publish exceptions. DRM excluded.

## Measurement protocol

Release build, exact device and OS, clean profile, consistent power and display settings. Compare Helium, Chrome and Firefox identified by version with default settings and the same fixtures. Run protections enabled. Record content blocking differences. Alternate order. Use 10 cold boots with first launch and 30 warm launches. Time process start to first editable address and presented frame. Report median and p95, raw samples and failures.

Measure all processes including GPU helpers. Linux sum PSS, Windows private working set plus commit separately, macOS physical footprint with shared-memory caveats. Compare only within one OS and metric. Separate download bytes, installed files and optional models. Idle after 60 seconds. Open first ten distinct fixtures above, wait 60 seconds, sample active and peak, freeze, restore, close and repeat 20 cycles. Investigate persistent growth over 10% after warm-up. Record CPU time, frame intervals and missed frames on scrolling. 120 Hz requires a capable display.

| Metric on D1 | Stable baseline | Stretch |
|---|---|---|
| Installed first-party bundle plus required bundled dependencies | ≤100 MiB | ≤50 MiB |
| Idle memory | ≤150 MiB | ≤75 MiB |
| Cold interactive median | ≤800 ms | ≤300 ms |
| Ten loaded tabs before hibernation | ≤1024 MiB | ≤500 MiB |
| Idle CPU, one core normalized | <1% | <0.3% |
| Scroll frame interval p95 | ≤16.7 ms at 60 Hz | ≤8.34 ms at 120 Hz |
| Agent disabled | zero model processes or provider calls | same |

For regressions over 5% against main repeat three paired runs and block repeatable losses pending diagnosis. Never trade correctness or isolation for speed. No speed claims based on a failed workload. Publish negative results. Cross-platform targets need independent baselines before release.

## Evidence

Case IDs map to work.csv. Execute every listed scenario including failure paths. Use one results.csv row per case, device, build and run. Only pass, fail, blocked or untested. A pass requires expected result, no new crash, no unexpected persistence or traffic and attached evidence. Redact personal information. Retain failed baselines for comparison.
