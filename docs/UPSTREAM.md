# Dependency decisions and provenance

- https://github.com/context-dot-dev/blood-browser — proposed MIT engine. Review docs/SUPPORT.md and docs/CONFORMANCE.md at the pinned commit. Verify media, worker, Windows, JS and network gaps anew. Retain MIT and nested notices including Unicode as applicable. Published crawler memory numbers are not desktop targets.
- https://blood-lang.org/ — pin compiler and runtime separately. Check license, target support, reproducibility and security notices. Do not use unaudited TLS for user traffic.
- https://github.com/imputnet/helium — original code GPL-3.0, imported components retain their terms. Prefer independent Blood implementations of gestures and layout. Audit each patch before porting. Chromium-dependent patches are not a drop-in UI.
- https://helium.computer/ and https://www.diabrowser.com/ — design references only. No copied logos, proprietary assets or branding.
- https://github.com/rsms/inter and https://github.com/notofonts — candidates only. Verify actual font file license, attribution and reserved names before distribution.
- https://github.com/BrowserOS-ai/BrowserOS and https://github.com/lightpanda-io/browser — comparison targets only. No code imported.

Proposed first-party license GPL-3.0-only, full text in LICENSE. Preserve third-party terms. No upstream product source or fonts bundled here. Before importing record component, URL, revision, checksum, exact paths, purpose, license ID and text, modifications, maintainer, update schedule, removal alternative and compatibility decision. Hold uncertain combinations for qualified review. For distribution include corresponding source, build instructions, patches and all notices. Noncommercial status does not waive terms.

Weekly, check upstream changes against the pin. Stage updates on a separate branch, rerun compatibility, isolation, performance and licensing gates. Record patch conflicts. Escalate critical fixes immediately. Never follow a floating branch in a release.
