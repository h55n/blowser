# Release gates

P0 requires native demo and written feasibility decision. P1 requires usable navigation. P2 requires persistence and recovery. P3 requires isolated lab coverage. P4 requires optional agents and revocation. P5 requires independent safety clearance before public-site validation, signed packages and a published support matrix. P6 requires every previous gate plus stable sign-off. Implementation may overlap. Do not advance the public release label early.

## Severity

S0 data loss, isolation failure, incorrect external action or compromised distribution. Stop affected runs and publication. S1 crash, inaccessible core flow, migration failure or blocked essential task. Block release. S2 degraded workflow with workaround. Record issue, owner, target and release note. S3 cosmetic. No open S0/S1 for beta or stable. No untested required cases for an advertised OS. Unsupported targets must be explicitly excluded by owner decision.

## Candidate checklist

- Freeze revision, compiler, dependencies and fixture versions. Verify clean source build, SBOM, checksums, GPL text, notices and reproducible instructions. Verify no credentials or user data.
- Build Linux archive and distribution package, Windows signed installer and macOS signed notarized application on approved runners. Hold platforms lacking signing capability. Keep signing outside PR jobs. Verify signatures independently on each device.
- Test fresh install, upgrade from prior supported build, interrupted upgrade, opt-in default handling, protocol links, profile rollback and uninstall with explicit keep-data default. Use disposable fixtures. Never delete owner data or branches without permission.
- Run full QA ladder. Include task grades, accessibility, memory, cold starts, agent denials and 8-hour soak. Attach issue list and known limitations. Confirm private reporting and support channels.
- Shrek records version, SHA, checks, test devices, exceptions and recovery owner. Owner explicitly authorizes first public publication and release actions. Tag immutable v0.x.y-alpha.N, v0.x.y-beta.N or v1.0.0-rc.N as appropriate. Publish only verified artifacts from reviewed source. Any source change starts a new candidate.
- Start with opt-in testers. Review consented reports at 24 hours and seven days. Promote only after two clean candidate cycles and no unresolved blockers. Stable notes include upgrade, supported CPUs, known limitations, source and verification steps.

## Incident rehearsal

Hold distribution immediately on S0/S1. Notify owner. Preserve artifacts and logs. Publish advisory with approval. Use a signed recovery build from last known good code with a newer version number and compatible schema. Restore a checkpoint only with consent. Avoid automatic unsafe downgrades. Repeat affected tests plus smoke. Record timeline, cause, recovery, owner and prevention.
