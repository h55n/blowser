# Local fixture contract (B04 HTTP, media and TLS slices)

Test-only stdlib Python server, not part of Blowser or its runtime. Start `python3 -I tests/fixtures/server.py --port 0` and use the printed `127.0.0.1` URL. Stop with Ctrl+C. Run `python3 -I tests/cases/B04/test_server.py -v` for the HTTP harness. No external traffic, filesystem reads by URL, real data, credentials or user profiles. Only fixed GET bodies; unknown routes return 404 and POST returns 405. The single-request fixture server caps each slow response at 60 chunks with 50 ms pacing, plus socket timeout. Use local disposable profiles only. Date headers and runtime timings are not deterministic fixture data.

| Route | Expected text/state | Focus or geometry | Network |
|---|---|---|---|
| `/article` | Local field notes; 40 ordered sections | `#next` first link, vertical scroll | complete |
| `/table` | 100 body rows; final Sample 100 / 10000 | Natural table layout | complete |
| `/grid` | A, B1, B2, C | Outer 100 px columns with 8 px gap; inner 40 px columns with 4 px gap | complete |
| `/form` | Name, Hindi, Arabic and multilingual note entry; Done sets `#status` to Saved locally | #name, #note, #ok in order | no submission on Done |
| `/rtl` | Arabic heading and text | `dir=rtl`, #rtl-focus reachable | complete |
| `/gallery` | Amber square, Blue circle | two 80×60 images, alt text | two local SVG GETs |
| `/app` | count 0 → 1 → 2 over two clicks | #increment stays active | no network on increment |
| `/frame` | Local iframe contains Local field notes | #child visible, frame link reachable | article GET |
| `/svg` | amber rectangle and blue circle | 100×60 viewport | complete |
| `/redirect` | Local field notes after navigation | #next in destination | 302 location /article, then article GET |
| `/download` | fixture.txt, exact fixed UTF-8 bytes | native SaveFile workflow later | attachment response |
| `/media` | Local video; muted controls | 160×160 video element | fixed local WebM GET |
| `/media/sample.webm` | Four synthetic VP8 frames, red then blue; 550 bytes | no seek index; seeking not promised | 200 full / 206 bounded start-offset ranges / 416 unsupported or invalid ranges |
| `/slow` | fixed repeated lines | navigation abort handled by engine later | started then connection_closed, no complete on tested abort |

HTTP-harness observations do not establish browser DOM, persistent JS, focus, geometry, engine cancellation, isolation, or device acceptance. Local-only TLS and open-codec media transport are implemented as test fixtures; actual browser playback, geometry, certificate handling, and seeking remain unverified. Do not mark B04-1/B04-2 passed until Shrek review and actual engine evidence.

## Supplemental transport tests

Run `python3 -I tests/cases/B04/test_media.py -v` and `python3 -I tests/cases/B04/test_tls.py -v`. The original corpus and index stay byte-identical; open the new media route directly. The WebM fixture is generated from original solid-color pixels, silent, 16×16, 2 fps, four frames, SHA-256 `19ce562746c4cdb99f2a75db2b23a802f0c6f83ef32adf7f3e6863e3410bcc5e`. Its embedded bytes are first-party fixture data. The range parser deliberately supports only bounded single start-offset ranges; it is not a full HTTP implementation. The TLS test uses a fresh one-day self-signed loopback certificate from local OpenSSL, trusts only that fixture certificate, rejects untrusted and mismatched hostnames, and confirms recovery. It never modifies system trust or exports the disposable private key. The test fixture uses Python/OpenSSL, not the Blood browser TLS runtime.

Independent runner evidence: exact previous PR 46 head server returned 404 on both new media tests (redirect passed). Candidate 3/3 media, 2/2 TLS, 3/3 original fixture tests passed. Existing tests and old index are unchanged. No actual browser playback or TLS acceptance claim.

## Reference-browser fixture smoke

Run the local HTTP fixture in an isolated disposable runner, set `FIXTURE_URL` to the printed loopback origin, `PLAYWRIGHT_MODULE` to the installed trusted Playwright entry point, and `CHROME` to a verified local Chromium executable. Run `node tests/cases/B04/reference_browser.mjs`. The harness requires Chromium sandboxing and blocks page requests outside the fixture origin. It does not download browsers, add dependencies, use a user's profile or disable certificate checks. Browser TLS remains untested; the Python TLS test is separate.

Actual reference Chromium 151.0.7922.34: 5/5 groups passed (multilingual text/focus, persistent counter, article scroll/link/table, grid/RTL/frame/gallery, and VP8 media decode). Only the 13 expected loopback requests occurred; no rejected external page requests. This is reference-fixture behavior, not Blood browser acceptance, OS IME evidence, seek support or proof of incremental paint.

## Reference media playback and seek

In the same isolated runner, run `node tests/cases/B04/reference_media.mjs` using the same environment variables. This is a separate reference test. It reads actual decoded video pixels and tests pause stability, resume to ended, replay to red, and an independent seek into blue. A missing finite duration/seekable range fails explicitly; no event or result is simulated.

Three independent fresh sandboxed Chromium 151.0.7922.34 runs of the unchanged 550-byte fixture all passed both cases. Chromium reported duration 1.5 s and seekable range [0, 1.5], even though the container does not store an explicit duration or seek index. Pause position was unchanged after 300 ms; end pixel was [0,0,253], replay pixel [254,0,0]; seeking to 1.25 s produced [0,0,253]. Each run made four expected loopback requests and no denied external page requests. This proves only the reference Chromium behavior on this exact fixture, not Blood playback, audio, general media seeking or B04 acceptance.
