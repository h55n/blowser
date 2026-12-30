# Architecture · proposed, pending P0 evidence

## Decisions

1. Pin Blood Browser source and its compatible Blood compiler by revision. Track upstream as a read-only dependency snapshot under vendor/blood with an ordered patch log. Keep the owner repository canonical. Avoid a Chromium fork. Validate that interactive layout, input and incremental paint are possible before scaling the UI team.
2. Build native desktop chrome in Blood. Test Linux first with a small native window binding. Validate Windows x64 during P0 and macOS arm64 before promising parity. Each platform adapter owns surfaces, event delivery, IME, text shaping, accessibility, clipboard and dialogs. Allow minimal reviewed open-source bindings. Record non-Blood code and reason. No bundled web UI runtime.
3. Keep UI and privileged policy in a broker. A supervised, isolated renderer owns one site context and cannot read profiles, access arbitrary files or open network sockets. Separate cross-site frames before public exposure. Reuse within a compatible site and profile only after isolation tests. Bound live renderers through tab lifecycle, never by disabling isolation.
4. Network service owns audited TLS, certificates, redirects, caching, cookies and proxy policy. Partition by profile, top-level site and private session. Route engine fetches through this boundary. Block public browsing until direct privileged paths are removed or disabled and independently verified.
5. Browser-owned compositor validates surface dimensions and damage before presentation. Use double buffering with a cap on pixel allocation. Prefer dirty rectangles and native text. Software fallback retains input and a visible error if GPU process fails. Measure CPU, frame latency and shared surface memory before adding more layers.
6. Local storage broker serializes writes. Prototype a maintained SQLite binding, migration journal and atomic session checkpoints. Store only opaque credential references in profile data. Use OS secret services with explicit consent. Private state remains memory-only. Start extensions, agent and media workers only when requested.
7. Reuse open-source media decoders only after licensing, maintenance and isolation review. Camera, microphone, capture and audio require separate lifecycle tests. Do not fake codec support. Report unavailable capabilities honestly.

## P0 go or hold

Build pinned source twice from clean inputs. Locate the real event, layout, paint, timer and network seams. Log actual source symbols, compiler constraints and build resources. Display two local pages, click a link, type multilingual text, scroll, resize and navigate back in a persistent document. Measure input-to-frame time and resident memory. A repeated PNG screenshot loop fails. Prove stale events cannot reach a different tab. If input requires full reload, native bindings fail or the engine cannot be isolated, pause dependent lanes. Present a patch estimate and minimal reproducer to Shrek. Changing engine or language needs owner approval.

## Suggested repository boundaries

| Root | Owns | Must not own |
|---|---|---|
| platform | OS adapters and presentation | browsing policy |
| engine | Blood adapter and patch interfaces | privileged settings |
| ui | design components and view state | direct network or disk |
| core | commands, tabs, history cursor, lifecycle | vendor internals |
| services | network, storage, files, media | UI prompts |
| policy | isolation, grants, origin rules | page-controlled decisions |
| automation | MCP and provider translation | reusable profile access |
| tests and bench | fixtures, integration, metrics | production exceptions |
| packaging | platform bundles and update metadata | signing material in source |

## Flow and failure

Address submission resolves search or URL locally. Core allocates a navigation generation. Policy validates destination, network streams bytes with backpressure, the renderer lays out and sends damage. The broker presents only matching generations. Commit history after a committed document. Redirects re-enter policy. Abort on tab close. Renderer death preserves the shell and unaffected tabs. Storage failure shows a persistent warning and offers export without overwriting the last good checkpoint.
