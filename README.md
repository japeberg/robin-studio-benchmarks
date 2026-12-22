# Robin Studio Benchmarks

Two AI models built chicken coops in Blender. Then we sent in a hen.

**[Open the page](https://japeberg.github.io/robin-studio-benchmarks/)** for the films and an interactive viewer.

![Marigold the hen inspecting both finished coops](docs/media/coops.webp)

We are a small game studio using AI in Blender 5.3 and Unreal Engine 5.9. This repo holds our tests of GPT-6.3 Astra and Claude Opus 5.6, and what we learned moving the results into games.

## Scores

| Test | Astra | Opus | What decided it |
|---|---:|---:|---|
| Coop round 1, one script and one revision | 84 → **98** | 76 → 92 | Opus's final ramp stopped 1 mm short of the doorway |
| Coop round 2, live access to Blender | 88 → **98** | 81 → **98** | Nothing. A tie |
| Coop round 3, prompts tuned for each model | 94 → **98** | 56 → 97 | Opus won on looks, but its two-part legs broke a support rule |
| Nono's Cookie Break, repair a broken scene | **97** | 77 | Opus revised a passing pose and pushed the cookie into the hands |

Coop scores are 90 points of measured engineering and 10 for looks. Arrows show the first try and the one allowed revision.

**These are single paired runs, not a general model ranking.** [How the tests worked](METHODS.md) covers the rules, the judges and the places where our scorer was unfair.

## Blender to Unreal

![Five versions of the same plush character, one offline and four in Unreal](docs/media/unreal-looks.webp)

A is the offline film. B to E run in Unreal with the same rig and animation.

| Look | GPU ms, one doll | GPU ms, three dolls |
|---|---:|---:|
| B: Substrate fuzz | 1.20 | 1.55 |
| C: brushed minky | 1.23 | 1.60 |
| D: shell fur | 1.66 | 2.94 |
| E: groom strands | 1.74 | 2.15 |

Measured on an RTX 5070 Ti in the editor's game mode, not a packaged build. The empty scene takes 0.94 ms.

What we'd tell another small team:

- Measure contact as well as looking at it. The cookie grip that failed looks fine in a still.
- Try light and brushed fabric before hair strands. They made most of the visible difference for almost no GPU time.
- Import FBX files into a clean asset. Replacing one in place kept old animation keys.
- Save a checkpoint before scripted edits. One of the two Blender MCP servers we tried left a failed edit half done.

## Game prototypes

All made in Unreal Engine 5.9. The films are scripted playthroughs. There are no downloads yet.

| Prototype | What happens | Films |
|---|---|---|
| Nestbell Farm | Wash, feed and carry six residents, then get them to bed | [petting](docs/media/farm-petting.mp4), [bedtime](docs/media/farm-bedtime.mp4), [hatchling](docs/media/farm-hatchling.mp4), [touch version](docs/media/farm-touch.mp4), [first build](docs/media/nestbell-farm.mp4) |
| Derelict Corridor | Walk among six small wanderers, feed them or nudge them aside | [walk](docs/media/corridor-walk.mp4), [feed](docs/media/corridor-feed.mp4), [nudge](docs/media/corridor-push.mp4) |
| Midnight Biscuit Raid | Reach the biscuit tin without waking anyone | [watch](docs/media/biscuit-raid.mp4) |
| Cookie Collision | Set off a soft tackle with ragdoll physics | [watch](docs/media/cookie-collision.mp4) |
| Snack Room | Put down treats and watch two characters decide what to do | [watch](docs/media/snack-room.mp4) |
| Pet Nono | Stroke her hair and she leans in | [watch](docs/media/nono-touch.mp4) |
| Nono Pocket | The kitchen toys in an Android layout | [watch](docs/media/nono-pocket.mp4) |

The touch version of the farm and Nono Pocket are shown in desktop previews. Neither has been tested on a phone.

## What's in here

| Path | Contents |
|---|---|
| [`docs/`](docs) | The web page, films and all 108 judged coop renders |
| [`data/coops/`](data/coops) | Raw score files and both models' Blender scripts for all 12 builds |
| [`data/`](data) | Cookie Break, Unreal timing and MCP results |
| [`scripts/build_data.py`](scripts/build_data.py) | Rebuilds the page data and checks every coop total |

The `coop.py` files are model output, unedited. Read them before running them. We keep the coop scoring code private so that we can reuse the test.

## Credits

Unofficial fan work. Miyabi and Phoebe are inspired by existing game characters, which belong to their respective owners. The Derelict Corridor building is a Quixel Megascans sample scene. This project is not affiliated with or endorsed by them, or by Blender, Epic Games, OpenAI or Anthropic.

The cover puts [Astra’s revised round 3 coop](docs/views/r2c-astra-final-open.jpg) in an illustrated meadow. The interactive viewer shows the original renders. The page links to the revision of the evidence it uses, so later changes to the repository won’t change those sources.

The page uses [Fraunces](https://fontsource.org/fonts/fraunces), [Instrument Sans](https://fontsource.org/fonts/instrument-sans) and [Caveat](https://fontsource.org/fonts/caveat). These fonts and the previous design’s [Unbounded](https://fontsource.org/fonts/unbounded) are under the SIL Open Font License. See the [font notices](docs/fonts/). No licence has been set for the rest of the repo.
