# B39 · Updates and rollback

- [ ] B39-1 · Upgrade old test profile → Bookmarks and settings retained
- [ ] B39-2 · Reject invalid update → Known good version remains usable

Start with a deterministic fixture. Add regression coverage for interrupted or unavailable dependencies. Record the exact command, expected and observed outcome, device, log and candidate SHA in qa/results.csv. Do not commit personal data or mark an unavailable target passed.
