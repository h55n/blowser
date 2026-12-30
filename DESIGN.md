# Design system · Paper and ink

Dia informs the quiet page hierarchy and contextual assistant. Helium informs the compact controls, tab hibernation and split layout. Arc and Zen inform sidebar organization. These are original values. Do not copy brand marks, fonts, screenshots or proprietary artwork.

## First impression

Open directly into a usable window. One line of tabs above a narrow control row. Back, forward and reload at left. A centered address field grows into remaining space. Bookmark, downloads, agent and menu at right. Hide the agent button when disabled. No welcome carousel, news, sponsored tiles or permanent side panels. Start page has a small wordmark, focused search and up to eight explicitly pinned shortcuts. Empty state stays quiet.

## Type and shape

Use the OS UI family by default for native metrics and small packages. Compare Inter Variable in the P1 design review. Ship it only if legibility improves within the size budget and the font license is included. Prefer Noto Sans Devanagari when installed, then system script fallback. Never fetch fonts on launch. Use tabular digits for performance and download counts. No simulated weights or clipped combining marks.

| Element | Size / line / weight | Geometry in logical px |
|---|---|---|
| Tab label | 13 / 18 / 500 | 36 high, 12 inset, 8 gap, 96–232 wide |
| Address | 14 / 20 / 400 | 34 high, 12 inset, radius 10 |
| Tool button | 16 icon, 1.6 stroke | 32 hit area, radius 8, 44 touch |
| Menu | 13 / 20 / 450 | 32 row, 8 outer padding |
| Settings | 15 / 22 / 400 | 720 maximum content, 24 section gap |
| Page title | 24 / 32 / 600 | 16 bottom gap |
| Agent panel | 14 / 21 / 400 | 360 default, 300 minimum, 16 inset |

Use design/tokens.json for color and rhythm. Body text contrast ≥4.5:1, prominent icons and focus ≥3:1 against adjacent surfaces. Focus ring 2 px with 2 px gap. Pair status with text and shape. Use one accent per surface. Reserve shadows for transient overlays. Keep page content colors untouched.

## Components and states

- Every action has default, hover, pressed, keyboard focus, unavailable and busy appearances. Accessible name and shortcut tooltip on icon-only controls. Show why unavailable. Keep disabled content legible.
- Active tab meets the page surface. Inactive tabs stay on the frame. Show loading progress as a 2 px line. Distinguish audio, capture, frozen and private states with labels. Keep close targets stable as tabs collapse.
- Address editing selects the URL. Display full origin before path truncation. Suggestions group open tabs, bookmarks and history. Use arrows, Enter and Escape. Keep security prompts visually anchored to trusted chrome.
- Agent opens alongside the page. Header shows provider, selected pages and persistent Stop. Before a write show destination, fields and consequence. Revoking scope updates immediately. No fake streaming.
- Empty library offers import. Offline offers retry. Crash offers reload. Disk full preserves the destination choice. Error copy names the failed action and recovery. Avoid transient-only messages for data loss.
- At ≥1200 px allow side rail and panel if page retains 640 px. At 840–1199 collapse the rail when the panel opens. Below 840 use overlays and overflow low priority actions. Minimum test width 480. Keep address, back and menu reachable at 200% scaling. Mirror directional controls for RTL.
- Ctrl/Cmd+L address, T new tab, W close, Shift+T reopen, F find, K command palette, Tab and Shift+Tab traverse, F6 cycles regions, Escape dismisses top layer and returns focus. Respect platform-reserved keys.
- Hover 90 ms, panel 160 ms, easing ease-out. Reduced motion uses immediate transitions. No idle animation. Touch targets expand independently of icon size.

## Design sign-off

Capture new tab, crowded tabs, settings, split, private, stalled load, permission, download failure, agent approval and renderer crash. For each include dark/light, keyboard focus, narrow and wide, English and Hindi, high contrast and reduced motion. Pin font and OS per baseline. Compare layout bounds before pixels. Mask timestamps only. Explain all changed regions. Shrek signs the before/after pair on the reviewed SHA.
