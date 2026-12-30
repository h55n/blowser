# Local fixture contract (B04 HTTP slice)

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
| `/slow` | fixed repeated lines | navigation abort handled by engine later | started then connection_closed, no complete on tested abort |

HTTP-harness observations do not establish browser DOM, persistent JS, focus, geometry, engine cancellation, isolation, or device acceptance. Local-only TLS fixture with scoped trust and tiny open-codec video are pending. Do not mark B04-1/B04-2 passed until Shrek review and actual engine evidence.
