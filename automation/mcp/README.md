# B33 · Local MCP gateway

P4 · R8 · Requires B32. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for transport, commands, results. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B33/. Coordinate new shared interfaces through B09.

- [ ] B33-1 · Connect test client over stdio → Only granted commands advertised
- [ ] B33-2 · Request unselected tab → Denied without profile data

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
