# State and recovery catalogue

For each row test entry, normal exit, cancel, retry, unavailable dependency and restart where applicable. Preserve focus and announce status changes to assistive technology. Never silently convert failure into success.

| Object | Normal path | Exceptions and completion |
|---|---|---|
| App | cold → profile check → ready → checkpoint → exit | Corrupt profile opens recovery. Second launch forwards to correct profile. Upgrade interruption resumes last good state |
| Window | normal ↔ maximized ↔ fullscreen → closed | Restore on available monitor. Last private window releases ephemeral state |
| Address | display → focused → composing → suggestions → submitted | Escape restores URL. Empty input stays local. Never send partial queries by default |
| Document | new → loading → committed → interactive → settled | Redirect repeats policy. Offline, DNS, TLS, HTTP and crash have distinct views. Stop cancels only active generation |
| Tab | active ↔ background → frozen → hibernated → restoring → active | Pinned, audible, capturing, editing, uploading, downloading or user-exempt tabs stay protected. If budget exhausted show warning |
| Tab close | open → dirty check → closed → optional reopen | Cancel preserves edits. Private close never enters persistent reopen history |
| Split | single → choose second → split → resize → single | Closing one promotes survivor. Narrow window stacks panes or exits split without losing tabs |
| Workspace | empty → populated → inactive → resumed | Separate profiles never share storage. No stale content flash on switch |
| Bookmark | unsaved → editing → saved → updated | Duplicate offers edit. Invalid import previews rejected rows. Cancel leaves store unchanged |
| History | empty → indexed → filtered → clear confirmation | No matches shows reset. Removing records requires explicit user confirmation |
| Download | requested → destination → running ↔ paused → complete | Denied, cancelled, interrupted, disk full and conflict have explicit recovery. Resume only with valid server support |
| Permission | unknown → asking → allowed or denied → expired | Dismiss denies. Navigation cancels pending request. Revocation stops active use |
| Media | idle → buffering → playing ↔ paused → ended | Unsupported codec, stalled connection or device loss explains recovery. Stop capture on revoke |
| Agent | disabled → connected → scoped → preview → executing → finished | Denied, stopped, expired, timed out or failed revoke outstanding grants. Report partial effects and never replay writes |
| Extension | absent → permission review → enabled ↔ disabled | Incompatible update stays inactive. Crash isolates worker. Removal requires confirmation |
| Update | idle → available → verified → staged → restart → healthy | Invalid signature stops install. Failed health check returns to known good build |
| Settings | defaults → changed → persisted | Invalid values explain range. Write failure retains old value. Confirm destructive reset |
| Work item | proposed → ready → leased → active → draft → review → accepted → merged → verified | Blocked preserves work. Changes requested returns active. Failed post-merge proof reopens issue. Deferred needs owner and reason |
