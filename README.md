<div align="center">

<a href="https://teehihi.itch.io/saigon-umbrella-rush"><img src="docs/screenshots/mua-toi-key-art.webp" alt="Mưa Tới! cover illustration: a frog in a yellow raincoat with a red umbrella in Sài Gòn" width="620"></a>

# Mưa Tới! · Saigon Umbrella Rush

Three tickets, one umbrella stand, and a Saigon downpour.

**[▶ Play on itch.io](https://teehihi.itch.io/saigon-umbrella-rush)** · [Gameplay](#gameplay) · [Run locally](#run-locally)

</div>

## Behind the counter

You're running an umbrella stand in Hẻm 17. The rain comes in waves, customers won't wait forever, and the next bus is about to pull in. The game is built around a simple decision: **serve the first ticket, but read the next two**. Only the front customer loses patience; after they leave, the other two advance and a new request joins the queue.

| Mode | What you're playing for |
| --- | --- |
| **Hẻm 17 campaign** | Clear ten timed shifts with different goals: streaks, quick tips, special tickets and buses. Each clear unlocks the next stop. |
| **60-second arcade** | Chase a high score through a single downpour. Build a streak, fill buses late in the run and beat the target on your receipt. |

The rain on the awning, plucked delivery notes, bus bell and closing tune are original Web Audio synthesis for this game. The game generates the sound locally after a gesture, using one small reusable rain buffer. The speaker button remembers your choice. Pausing or hiding the tab silences the stand. Reduced-motion settings keep the three tickets in place and skip the umbrella flight and score bounce.

Campaign progress, arcade high scores and your language preference are stored locally in the browser.

## How to play

1. Open **Mở hàng / Open shop** and choose a shift, or select **Săn kỷ lục / High score** for arcade mode.
2. Match the umbrella pictured on the first ticket, marked **GIAO / SERVE**. Tap or click an umbrella, or press **1–4**. Each umbrella has a distinct shape as well as a color.
3. Keep the line moving. In arcade mode, three correct deliveries build a ×2 multiplier and six build ×3. A quick follow-up earns a tip; a wrong delivery breaks your streak. From second 39, every three successful deliveries fill a bus for bonus points.
4. Pause with **P**, **Esc** or the pause button. The game also pauses when you switch tabs.

## Gameplay

<p align="center">
  <img src="docs/screenshots/last-bus-payout.webp" width="260" alt="Three customer tickets and the late-shift bus payout">
  <img src="docs/screenshots/last-bus-receipt.webp" width="260" alt="End-of-shift receipt with score, deliveries, streak and buses">
</p>

<p align="center"><sub>Actual browser captures: a bus payout at the counter and the arcade receipt.</sub></p>

[Landscape campaign](docs/screenshots/campaign-landscape.webp) · [Portrait campaign](docs/screenshots/campaign-portrait.webp) · [In-game controls](docs/screenshots/buttons-play.webp) · [Desktop gameplay](docs/screenshots/last-bus-desktop.webp)

<details>
<summary><strong>See all ten shifts</strong></summary>

| # | Shift | Clock | Objective |
| --- | --- | ---: | --- |
| 01 | Mưa lất phất | 40 s | Serve 12 customers with two umbrella types. |
| 02 | Tan tầm | 50 s | Serve 22 customers as patience shortens. |
| 03 | Hẹn dưới mái hiên | 40 s | Build a nine-delivery streak. |
| 04 | Phiếu chợ sớm | 48 s | Complete four marked special tickets. |
| 05 | Tay quen quầy ô | 42 s | Earn eight quick tips. |
| 06 | Trạm đầu hẻm | 46 s | Fill three buses after boarding starts at 15 s. |
| 07 | Hẻm hoa mơ | 50 s | Deliver five lilac umbrellas. |
| 08 | Phiên chợ mưa | 48 s | Earn 4,300 points through two bursts of rain. |
| 09 | Hai hồi còi | 54 s | Fill a bus in each of two boarding windows. |
| 10 | Chuyến cuối | 60 s | Serve 24 or more customers and fill four buses in the final 21 s. |

</details>

## Run locally

The game is a static HTML/CSS/JavaScript build. You don't need to install packages, set up a backend or open Blender to play.

```sh
python3 -m http.server 8080 --directory dist
```

Open <http://localhost:8080/>. For static hosting, publish the contents of `dist/`. To export a single self-contained offline file:

```sh
python3 tools/package-offline.py Mua-Toi.html
```

### Tests

With Node.js 22 or later:

```sh
npm test
npm run check
```

Deterministic tests cover all ten win conditions and timeouts, queue advancement, and the bus windows. The arcade build was also played through twice using real-time touch automation in Chromium at 390 × 844, once in Vietnamese and once in English. Those checks don't establish performance on physical phones or player retention.

## How it's made

- **Runtime:** vanilla JavaScript, HTML and CSS, Web Audio, and local storage. The runtime ships its assets locally and has no backend, third-party runtime libraries, or analytics.
- **Art:** original Blender scenes and props, rendered offline to game-ready WebP assets. The portrait and landscape street views are composed separately. The mascot and seven neighbors were modeled alongside the shopfronts, umbrellas and tropical trees.
- **AI disclosure:** AI-assisted code was used for development and to author Blender geometry. No image-generation model or commercial art kit was used for the game’s runtime bitmaps.
- **Game feel:** color and shape make requests readable at speed. The visible queue stays stable as rain changes upcoming requests; reduced motion leaves the rules unchanged. Missing a delivery resets the streak without taking away already filled bus seats.

<details>
<summary><strong>Source map, art pipeline and design references</strong></summary>

| Path | Purpose |
| --- | --- |
| `dist/index.html`, `dist/game.css` | Responsive counter, HUD, touch and keyboard interface |
| `dist/game.js`, `dist/art.js` | Queue visuals, localization, weather, sound and storage |
| `dist/rules.js`, `dist/shifts.js` | Arcade rules and ten campaign schedules |
| `tests/` | Deterministic arcade and campaign regressions |
| `tools/build-*.py` | Blender authoring scripts for the alley, cast and umbrellas |
| `dist/assets/v5-*.webp` | Location plates and transparent sprites |

Regenerate the art with Blender 4.x, ImageMagick and FFmpeg:

```sh
blender -b -P tools/build-cast-v5.py
blender -b -P tools/build-neighbors-v5.py
blender -b -P tools/build-alley-v5.py -- /tmp/mua-wide.png 1440 112
blender -b -P tools/build-alley-v5.py -- /tmp/mua-phone.png 820 112 portrait
ffmpeg -y -i /tmp/mua-wide.png -vf 'nlmeans=s=3:p=5:r=9' -c:v libwebp -quality 88 dist/assets/v5-alley.webp
ffmpeg -y -i /tmp/mua-phone.png -vf 'nlmeans=s=3:p=5:r=9' -c:v libwebp -quality 88 dist/assets/v5-alley-phone.webp
```

Design references, not asset sources: [Royal Match](https://www.dreamgames.com/games/royal-match) for readable match pieces and its [Super Light Ball](https://dreamgames.helpshift.com/hc/en/3-royal-match/faq/234-what-is-the-super-light-ball/) for a clear streak threshold; [Good Coffee, Great Coffee](https://tapblaze.com/gcgc/press/) for the counter viewpoint; [Hay Day](https://supercell.com/en/games/hayday/) for the miniature-world art direction. The [VNGGames Launchpad Apprentice](https://career.vng.com.vn/danh-cho-sinh-vien/vnggames-launchpad-apprentice) brief informed the prototype's focus on a testable hybrid-casual loop. Future tests could measure time to first delivery, errors by rain phase and second-shift starts; the build does not collect that data.

</details>

The promotional cover was created with OpenAI ImageGen using the original Blender frog as a reference. The screenshots above show the actual browser game.
