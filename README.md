# Mưa Tới! — Saigon Umbrella Rush

**Ten neighborhood shifts and a separate 60-second arcade game.** You run a little umbrella counter in a rainy Saigon alley. Match the front customer's requested umbrella before their patience runs out. Keep the line moving as the weather goes from drizzle to downpour.

## Play

1. Press **Mở hàng / Open shop** to open the full-screen Alley 17 campaign. Choose an unlocked stop, then press **Vào ca / Start shift**. **Săn kỷ lục / High score** opens the separate 60-second arcade mode.
2. Read all three numbered requests. Match the umbrella on the green front ticket. Tap the matching umbrella, or use **1–4**. Each color also has its own shape.
3. Three correct deliveries unlock ×2 and six unlock ×3. A correct follow-up within 1.4 seconds earns 25 extra points. A mistake costs 15 points, patience and the current streak. Lilac tickets arrive after 18 seconds. From second 39, every three deliveries fill a bus and pay 300 extra points. A missed customer or wrong umbrella preserves filled seats.
4. Pause with **P**, **Esc** or the pause button. The game pauses when you switch tabs. The receipt gives the distance to the target. Replay uses the same opening seed and targets the next hundred above the best score, with an initial goal of 1,700. Your browser keeps your best score and language setting.

This is a **web-first prototype**, not a Unity build. It requires no login, permissions or backend to run locally; the private preview is only for the owner's review and is not a judge-accessible link.

## The ten shifts

| Shift | Time | Pass condition |
| --- | ---: | --- |
| Mưa lất phất | 40 s | Help 12 people using two colors |
| Tan tầm | 50 s | Help 22 people as the wait shortens |
| Hẹn dưới mái hiên | 40 s | Build a streak of nine through a shower and a quieter spell |
| Phiếu chợ sớm | 48 s | Serve four marked specials, one per five tickets |
| Tay quen quầy ô | 42 s | Earn eight quick tips |
| Trạm đầu hẻm | 46 s | Fill three buses after boarding opens at 15 s |
| Hẻm hoa mơ | 50 s | Deliver five lilac umbrellas after the mix changes |
| Phiên chợ mưa | 48 s | Reach 4,300 points with a recovery window |
| Hai hồi còi | 54 s | Fill a bus in each of two separate boarding windows |
| Chuyến cuối | 60 s | Serve at least 24 people and fill four buses in the final 21 seconds |

Completing a shift unlocks the next one. Campaign progress and the arcade high score are stored separately in your browser. Each campaign retry uses the same seed. The test suite checks all ten win conditions and timed failures.

[Campaign on a portrait screen](docs/screenshots/campaign-portrait.webp) · [Campaign in landscape](docs/screenshots/campaign-landscape.webp)

## Actual gameplay

[Current menu](docs/screenshots/buttons-menu.webp) · [Playing a shift](docs/screenshots/buttons-play.webp) · [Current result and replay](docs/screenshots/buttons-receipt.webp)

<img src="docs/screenshots/last-bus-payout.webp" alt="Three tickets on the alley counter as the third rider fills the bus" width="260"> <img src="docs/screenshots/last-bus-receipt.webp" alt="End-of-shift receipt showing score, deliveries, best streak, full buses and the replay target" width="260">

These are captures of the running game at 390 × 844. [Desktop gameplay](docs/screenshots/last-bus-desktop.webp) uses the same rules with keyboard controls and reduced motion.

The offline build was also played through twice in Chromium at 390 × 844 with real-time touch automation. The Vietnamese shift served 38 customers, filled five buses and scored 13,220. Retrying in English set a 13,300 target. That shift served 44 customers, filled six buses and scored 16,910. Timing and scores are specific to those runs. A separate input check held a touch through an expired ticket and confirmed the next customer remained at the counter. No physical-device or human retention study was performed.

## Run locally

With Node.js 22+ and Python 3:

```sh
npm test
npm run check
python3 -m http.server 8080 --directory dist
```

Open <http://localhost:8080/>. There is no install or build step. For a single file that runs without a server, run `python3 tools/package-offline.py Mua-Toi.html` and open the result in your browser. For static hosting, set the publish directory to `dist/`.

## Art direction: Tiệm Ô Hẻm 17

This is a real-time matching game inside a tiny modeled Saigon neighborhood, not a set of website cards. The score and clock live in the sky; the shelves in front of the player are the controls. All three patrons carry numbered requests. The first ticket is marked GIAO or SERVE. Only the front patron loses patience. After a delivery or departure the two waiting patrons advance and a new one joins the tail. Four canopy colors each have a different mark, so color is not the only cue.

The street has a separate portrait and landscape camera composition. The shopfronts and tropical trees are modeled in original Blender scenes. Painted materials, cerulean sky, warm key light and cool bounce give the alley vivid daytime colors without a saturation filter. The title mascot is a frog in a yellow rain cape, actually holding a red umbrella. The seven playable neighbors are a frog, postal duck, baker cat, lop rabbit in a woven nón lá, parcel-carrying dog, scooter otter and spectacled sparrow. No one brings an open umbrella before their turn. After delivery the patron leaves with their umbrella, the next moves up, and the score responds. Reduced-motion mode preserves the underlying gameplay.

Design references, **not** asset sources:
- [Royal Match: world and match-item design, Dream Games](https://www.dreamgames.com/games/royal-match) informed our rounded silhouettes, consistent highlights and instantly recognizable matching objects. The game does not reproduce any of their characters, UI assets or themes.
- [Good Coffee, Great Coffee: official press kit, TapBlaze](https://tapblaze.com/gcgc/press/) informed the shopkeeper’s viewpoint and making the ordering customer and working counter the center of the composition.
- [Hay Day, Supercell](https://supercell.com/en/games/hayday/) informed the sunlit miniature-world direction, not the content of the alley.

### Source and runtime

| Path | Purpose |
| --- | --- |
| `dist/index.html`, `dist/game.css` | Responsive full-screen stall, molded HUD, touch/keyboard controls |
| `dist/game.js`, `dist/art.js` | Queue visuals, scoring feedback, localization, weather, sound and storage |
| `dist/rules.js`, `tests/rules.test.js` | Deterministic 60-second matching game and rule regressions |
| `tools/build-alley-v5.py` | Original beveled street miniature and both offline camera compositions |
| `tools/build-cast-v5.py` + `tools/build-neighbors-v5.py` | Sculpted mascot, seven posed neighbors, country-specific props |
| `tools/build-umbrellas-v5.py` | Canopy mesh, ribs, decals, bent handle and four material variations |
| `dist/assets/v5-*.webp` | Game-ready transparent sprites and location plates |

Blender is an **offline authoring tool** only. The web game does not load Blender, a GPU 3D engine, third-party analytics, remote art, fonts, or external runtime libraries. The UI uses HTML/CSS, vanilla JavaScript, tiled animated rain, Web Audio and local storage; VI/EN are included. No image-generation model or commercial kit was used for these runtime bitmaps: they are exported renders of geometry authored using AI-assisted code. The 14 current WebP assets total about 364 kB (decimal). Only the current art assets are needed to run the game.

To regenerate the finished graphics with Blender 4.x, ImageMagick and FFmpeg:

```sh
blender -b -P tools/build-cast-v5.py
blender -b -P tools/build-neighbors-v5.py
blender -b -P tools/build-umbrellas-v5.py
blender -b -P tools/build-alley-v5.py -- /tmp/mua-wide.png 1440 112
blender -b -P tools/build-alley-v5.py -- /tmp/mua-phone.png 820 112 portrait
ffmpeg -y -i /tmp/mua-wide.png -vf 'nlmeans=s=3:p=5:r=9' -c:v libwebp -quality 88 dist/assets/v5-alley.webp
ffmpeg -y -i /tmp/mua-phone.png -vf 'nlmeans=s=3:p=5:r=9' -c:v libwebp -quality 88 dist/assets/v5-alley-phone.webp
```

## Prototype design

The loop is **read the first request → serve → see the payoff → look at the next person**. A fourth umbrella appears in customer requests as the rain picks up. Useful future playtest metrics are time to first correct delivery, wrong choices per rain phase, and second-shift rate; this build does not collect analytics, and these are questions rather than results.

The VNGGames Launchpad Apprentice program describes building and testing a hybrid-casual core loop and iterating on feedback. The three-ticket queue, streak thresholds and bus payout are design choices specific to this game. [VNGGames Launchpad Apprentice](https://career.vng.com.vn/danh-cho-sinh-vien/vnggames-launchpad-apprentice)

Dream Games documents a readable reward threshold and a reset on failure in its Super Light Ball guide. In this shift the multiplier resets after a mistake, while seats already filled on the bus are kept. [Royal Match help](https://dreamgames.helpshift.com/hc/en/3-royal-match/faq/234-what-is-the-super-light-ball/)
