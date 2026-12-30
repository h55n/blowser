<div align="center">

# Blowser

**A quiet, native desktop browser built for modest machines.**

Fast local workflows · Deliberate privacy · Optional agents

[Product](PRD.md) · [Design](DESIGN.md) · [Architecture](ARCHITECTURE.md) · [Development](STATUS.md) · [License](LICENSE)

**Status: specification · License: GPL-3.0-only**

![Blowser paper-and-ink concept](docs/assets/blowser-hero.svg)

</div>

> **Development status:** Blowser is an early-stage specification and repository scaffold. No working browser, supported operating system, released build or measured performance claim exists yet. This project is not ready for live browsing or personal data.

## What we are building

Open a document, compare sources, organize a workspace and resume later. Invite an agent only when a task benefits from one. Blowser aims to keep the page central, the interface quiet and the resource budget explicit.

| Native interface | Local continuity | Optional assistance |
| :--- | :--- | :--- |
| Compact controls, accessible keyboard navigation and split views | Profiles, session recovery, bookmarks, downloads and reversible tab hibernation | Selected-tab scope, clear destinations and confirmation before writes |

These are design goals, not implemented feature claims. Read the [product requirements](PRD.md) and [interaction specification](DESIGN.md).

## Intended architecture

<p align="center"><img src="docs/assets/blowser-architecture.svg" alt="Planned Blowser architecture: native window and broker, isolated renderer, network and storage services, optional agent" width="860"></p>

Blowser plans to use the [Blood Browser engine](https://github.com/context-dot-dev/blood-browser) and native desktop components written in [Blood](https://blood-lang.org/), rather than embed Chromium or a web UI runtime. The prototype must demonstrate real interactive documents before the team scales implementation. A browser-owned broker, isolated rendering and partitioned state are explicit design requirements; none are proven in this scaffold.

## Performance targets

Targets apply to the defined Ubuntu x64, 8 GB test device with protections enabled. Results must include all browser processes and exact workload, revision and hardware. No numbers below are benchmark results.

| Metric | Stable target |
| :--- | ---: |
| Installed first-party bundle and required dependencies | ≤ 100 MiB |
| Idle memory | ≤ 150 MiB |
| Cold interactive launch (median) | ≤ 800 ms |
| Ten loaded tabs before hibernation | ≤ 1,024 MiB |
| Idle CPU (one core normalized) | < 1% |
| Scroll frame interval (p95, 60 Hz) | ≤ 16.7 ms |
| Agent disabled | Zero model processes or provider calls |

[Measurement protocol and stretch goals](qa/TESTING.md) · [Device coverage](qa/devices.csv)

## Development roadmap

| Phase | Exit milestone |
| :--- | :--- |
| P0 | Feasibility |
| P1 | Local interactive prototype |
| P2 | Usable local shell |
| P3 | Restricted compatibility lab |
| P4 | Opt-in automation |
| P5 | Public beta candidate only after safety review |
| P6 | Stable on individually qualified platforms |

The initial backlog defines **42 work packages and 84 acceptance scenarios**. The [live status](STATUS.md) must track verified results, not imply completion from a roadmap checkbox. See [work inventory](ops/work.csv), [acceptance cases](qa/cases.csv) and [release gates](ops/RELEASE.md).

## Security and compatibility

The proposed upstream engine is experimental. Its TLS implementation has not been independently audited, cross-origin frame process isolation needs qualification, and media playback is not currently supported by the upstream implementation. Use disposable local fixtures only until the applicable safety gates pass. Never supply personal profiles or secrets to experimental builds. Refer to [Security](SECURITY.md) and [upstream provenance](docs/UPSTREAM.md).

The initial evaluation targets Linux x64, with Windows x64 feasibility and Apple silicon qualification tracked separately. This project makes no Chrome-compatibility or cross-platform release promise.

## Contributing

Read [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [execution rules](ops/EXECUTION.md). Work requires an explicit issue assignment, isolated branch and current scope. Evidence, failure paths and independent review are required. A passing test or worker approval alone is not permission to merge.

The scaffold has no browser install or launch command yet. The first implemented build instructions will be published after toolchain and governance validation.

## License and acknowledgements

First-party Blowser files are licensed under [GPL-3.0-only](LICENSE). Third-party components retain their original terms. See the [provenance requirements](docs/UPSTREAM.md). Design research informs interaction choices; proprietary reference images, marks and artwork are not part of Blowser.
