# Security and privacy controls

Experimental engine and compiler. Until isolation, certificate handling and independent review pass, use disposable OS users, local fixtures, no personal profiles, no secrets and no arbitrary live sites. Restrict test network to approved fixtures. Never infer safety from speed.

| Boundary | Required control | Proof |
|---|---|---|
| Web content / broker | isolated processes, least privileges, validate all IPC, site isolation | platform policy inspection and controlled denial tests |
| Network / profile | audited TLS backend, fail closed, partition cookies and cache, private memory only | fixture certificates, profile matrix, restart observations |
| Page / UI | trusted origin display and browser-owned prompts, visible fullscreen exit | focus and permission walkthrough |
| Agent / user | tab allowlist, time-limited grants, page text never authorizes action, confirmation for sending, uploads, purchases and destructive actions | denied, cancelled and revoked cases |
| Local / cloud | preview outbound selection, explicit opt-in, redact sensitive fields, no automatic provider fallback | fixture endpoint records approved fields only |
| Files / OS | user-chosen handles, no implicit execution or overwrite | cancel, duplicate, interruption and permission tests |
| Build / release | pinned inputs, isolated unprivileged CI, separate signing environment, signed updates | manifests, provenance, invalid-update refusal |

No telemetry or background model by default. Disclose update traffic. Crash reports local by default with preview and explicit sharing consent. Keep agent activity metadata local, exclude page text and tokens, provide retention controls. Never use personal history in debugging.

Enable a private vulnerability reporting channel before public launch. Publish its verified link. Shrek triages privately, contains affected distribution, coordinates a fix and publishes affected versions and recovery steps after validation. No sensitive reports in public issues. Independent specialist assessments are evidence for Shrek, never substitute merge approvals.
