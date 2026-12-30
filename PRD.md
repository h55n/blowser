# Product requirements · desktop 1.0

## User promise

On an 8 GB laptop, a student opens a paper, compares two sources, switches among twenty tabs and resumes tomorrow without losing context. A developer can ask a local agent to compare two selected pages without exposing the rest of the workspace. Both can use every normal browser command offline on local content.

## Priority and acceptance

| ID | Deliverable | Acceptance boundary |
|---|---|---|
| R1 | Native, quiet interface | Keyboard-only first run to two tabs, focus visible, readable at 200%, no sign-in or setup wall |
| R2 | Everyday navigation | Address/search, back, forward, reload, stop, find, zoom, copy link, external links and recoverable errors |
| R3 | Tab management | Pin, move, group, reopen, split, mute, vertical mode and reversible hibernation. No silent loss of edits |
| R4 | Local continuity | Profiles, history, bookmarks, imports, settings, downloads, print/PDF, restore after crash. Private windows keep no persistent browsing record |
| R5 | Trust | Permission prompts, isolation, HTTPS, local blocking controls, clear site data with confirmation, no analytics or default cloud account |
| R6 | Web coverage | Text, forms, JS apps, fonts, international input, accessibility, files, media, GPU and calls graded by task per OS |
| R7 | Performance | Publish full process measurements, workload, build and failures. Meet baseline in qa/TESTING.md |
| R8 | Optional agents | Select tabs, see scope and destination, preview actions, stop and revoke. Normal browsing unaffected if provider fails |
| R9 | Distribution | Install, update, rollback, uninstall with profile choice and documented limitations on each supported target |
| R10 | Extensibility | Versioned permissioned add-on API preview and MCP adapter. Disabled extensions lose access immediately |

## Milestones

P0 establishes feasibility. P1 is a local interactive prototype. P2 is a usable local shell. P3 is a restricted compatibility lab. P4 adds opt-in automation. P5 is a public beta candidate only after safety review. P6 is stable on individually qualified platforms. P0–P4 builds use disposable profiles and controlled fixtures.

## Non-goals for 1.0

No mobile client, hosted sync, mandatory model, bundled inference weights, proprietary DRM, extension-store parity, password vault or blanket Chrome compatibility promise. Defer cloud sync and full extension ecosystem until separate privacy and maintenance reviews. Offer bookmark export and password-manager interoperability research. No default-browser takeover. Do not market speed leadership without reproducible comparative results.

## User-visible success

At a consented usability session, at least 4 of 5 first-time participants must open a link in split view, recover a tab, find a download and identify which pages an agent may read without coaching. Record failures without collecting browsing histories. Fix critical confusion and repeat before stable.
