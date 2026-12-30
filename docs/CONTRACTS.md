# Interface freeze v0 · conceptual, not existing APIs

Shrek assigns one contract editor. Freeze v1 before parallel consumers. Every envelope carries version, request ID, profile context, tab ID, document generation and cancellation ID. Broker derives identity from its channel. Reject mismatches, unknown versions, stale generations and out-of-bounds payloads. Cap control messages at 64 KiB initially. Stream content separately. Queue at most 64 outstanding requests per tab. Coalesce pointer movement and damage, never drop key releases. Return busy on saturation.

| Input | Output and invariant |
|---|---|
| Navigate(url, disposition) | Started, zero or more Redirected, Committed then Ready, or terminal Failed or Cancelled. One terminal result |
| Input(kind, position, modifiers, composition) | Accepted or Rejected. Coordinates in logical pixels, convert once at adapter edge |
| Present(surface, clip, scale, sequence) | Presented or Dropped. Discard old sequences and release acknowledged buffers |
| Snapshot(tab, revision) | Scroll, safe URL, title and zoom. Never form secrets or private data |
| Permission(origin, capability, duration) | Denied, Once or Session. Recheck on origin change or revoke |
| SaveFile(handle, expectedSize) | Progress, Complete, Cancelled or Failed. Destination chosen by user. No silent overwrite |
| AgentRead(selection, fields, grant) | Bounded structured text plus tab references. No hidden fields, credentials or background profile access |
| AgentAct(intent, target, grant) | Preview then explicit approval for writes, followed by result. No automatic replay after timeout |

Storage entities use stable IDs. Profile contains preferences, bookmark tree, visit index, pinned tabs and workspace order. Downloads persist metadata separately from bytes. Schema changes require a copy of test data, interrupted migration recovery and rollback proof. A newer unsupported schema opens read-only.

Agent transport begins with local standard I/O MCP. Disable remote listeners by default. Provider adapters advertise capabilities and show local or remote destination, selected text scope and estimated cost where known. Begin with one local provider and one optional compatible endpoint. Certify clients individually. No subscription assumptions. Add-ons start with commands and theme colors. Version manifests, show permissions and re-prompt on expansion. No arbitrary privileged API.
