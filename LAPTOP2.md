# LAPTOP2: a parallel batch on a second laptop (15 reels + 5 long videos, ~$250)

Written 2026-12-21. Every Claude chat on laptop 2 reads **Rules** below before anything else. The main laptop keeps
posting, fixes, channel data and its own short list; laptop 2 builds only the items it owns, on its own branch, so
the two never collide. **Laptop 2 has no GitHub access:** the code arrives as zips and the work goes back on a USB
drive as one send-back zip (section 6); nothing on laptop 2 ever pushes or downloads from GitHub.

## 1. Set up laptop 2 (about 1 hour, once)
1. **Unzip, don't clone.** Unzip `1_shorts-factory_code_and_reel_assets.zip` (it creates `shorts-factory/`, the repo
   with its git history and the reel assets). Unzip `2_music_for_long_videos.zip` and `3_voice_models_required.zip`
   *inside* `shorts-factory/`. Then move the folders inside `shorts-factory/huggingface_cache/hub/` to
   `%USERPROFILE%\.cache\huggingface\hub\` (the narration word timer: the code never downloads it, it must be
   there). The voice model lands in `models/kokoro/` by itself (it can't download from GitHub here).
   Then SETUP.md steps 1, 2 (only `pip install`), 3 (`npm ci` + the node_modules link).
2. Restore Claude's memory: [CONTINUE.md](CONTINUE.md) step 2. Check it: a new chat should know the three-chat rule.
3. **Assets** (already inside the zips; listed so a chat can check them):
   - `Math_visual_generator/three/public/` (~155 MB: planet/Earth/Moon textures, the brand mark in every reel's
     signature frame, 3D models + draco decoder, photos). **Needed for reels and long videos.**
   - `Math_visual_generator/assets/` (~5 MB: world-map borders for map shots). Tiny; copy it with the above.
   - `Math_visual_generator/music/` (~406 MB, music beds). **Long videos only** (reels make their own sound); needed
     before the first long video's chat B.
4. Git identity and branch (Git Bash, in the repo):
   ```
   git config user.name "roshan1208"
   git config user.email "roshan1208@users.noreply.github.com"
   git checkout -b laptop2
   ```
5. RAM check (Task Manager → Performance). 32 GB or more: the defaults are fine. 16 GB: tell build chats
   "use `--jobs 6` for 480p drafts and `--jobs 2` for 4K finals; never two renders at once".
6. Run `claude update` (Opus 5.5 needs CLI 2.1.280+).

## 2. What laptop 2 owns
**15 reels** (all standalone, `reels/<name>/`; plans in `Math_visual_generator/videos/REELS_PLANS.md`; build order =
this order, highest viral odds first):
1 red_spot · 2 everest_trench · 3 great_wall · 4 rolling_race · 5 domino_chain · 6 tallest_mountain · 7 eclipse_400 ·
8 saturn_rings · 9 earth_smooth · 10 penny_drop · 11 summer_closer · 12 dead_stars · 13 sugar_cube · 14 honeycomb ·
15 ice_glass

**5 long videos** (the top of `Math_visual_generator/videos/SERIES.md` "Build queue"; the everyday track is the only
long-video type that has broken out so far):
1 blind_spot · 2 qr_damage · 3 crash_floors · 4 jpeg_missing · 5 missing_bass
(pizza_size is built on the main laptop, decided 2026-12-21.)

**The main laptop keeps:** jump_space, all_gold, sunflower, wagon_wheel (their long videos' renders live there),
earth_marble (waits for the black_hole proof), posting, fixes and Studio data. In `reels/REEL_STATUS.md` and
`SERIES.md` the laptop-2 items are marked `laptop 2`, so `/reel next` and chat A on the main laptop skip them.

## 3. Rules (every laptop-2 chat follows these; they override the cards where they differ)
1. Work only on branch `laptop2`. Never check out or merge `main`, and never push (no GitHub here).
2. **Don't edit the shared boards:** `reels/REEL_STATUS.md`, `videos/SERIES.md`, `channel/*`, `videos/cards/*`,
   `.claude/skills/*`, `videos/REEL_LEDGER.md`. Record status, looks and notes in the **Board** at the bottom of this
   file instead. In `videos/REELS_PLANS.md` only add a "Built (laptop 2)" note under your own entry.
3. **Variety:** read the Look register in REELS_PLANS.md *and* the Board's Look column; differ from both (the batch
   must not repeat itself). `identity.py assign` and `looks.py claim` may run as normal (the merge sorts them out).
4. **Pipeline code (`core/`, `three/src/kit/`):** no refactors. A real bug fix is allowed only if it's small; list it
   in the Board's "Code changes" so the merge can review it. New 3D heroes and shots go in new files.
5. Quality gates are unchanged: script/plan approved by the user, stills approved before animating, preflight PASS,
   `verify.py` on every number, and the user's two stops for reels (peek sheet, 480p draft).
6. **Cost:** one stage per fresh chat; past ~120k tokens (`/context`) write HANDOFF.md and stop; at most 2 chats at
   once (one reel + one long video) and never two renders at the same moment; don't poll renders.
7. **Commit locally** when an item is finished (code + .md only; media travels in the send-back zip):
   ```
   git add -A -- . ':!*.jpg' ':!*.jpeg' ':!*.png' ':!*.webp' ':!*.gif' ':!*.bmp' ':!*.ttf' ':!*.otf' ':!*.glb' ':!*.gltf' ':!*.bin' ':!*.wasm' ':!*.srt' ':!Math_visual_generator/three/public' ':!numberstruct_v2' ':!huggingface_cache'
   git commit -m "laptop2: <what>"
   ```
   Before committing, check the staged list for secrets (`.env`, keys, tokens) and files over 1 MB.

## 4. The chats, in order (copy-paste each prompt into a fresh chat)

### Reels
**R0: plan all 15** (`/model opus`, `/effort high`, about $12):
```
Read LAPTOP2.md (Rules) first. Plan the 15 laptop-2 reels listed there. For each: read cards/REEL_CARD.md once,
the newest entry of channel/DATA_LOG.md once, and only that reel's entry in videos/REELS_PLANS.md. Write
reels/<name>/PLAN.md: the bet line (<= 5 big words, frame 0), frame.json text (header, counter keyframes, answer),
every fact with a source and a verify.py that checks it, the shot list with times (payoff at 60-80%, held 2-3 s),
the look (setting / camera / music bed, different from the Look register and from each other), and which 3D
heroes already exist in three/src vs must be made. Then write one list of all NEW heroes needed. No rendering.
Show me the 15 bet lines + payoffs in one table and wait for my OK.
```
**R1: make the new 3D heroes** (`/model opus`, `/effort high`, about $20; split into 2 chats if the list is long):
```
Read LAPTOP2.md (Rules) and cards/VISUAL_CARD.md. Build the NEW 3D heroes listed by the R0 plans, as new files
under three/src (register them in the heroes registry). Render one look-dev still per hero with core/still3d.py
and show me a sheet; wait for my OK. No reels yet.
```
**R2–R16: build one reel per chat** (`/model sonnet`, `/effort medium`; `/effort high` while writing 3D shot code;
about $5 each):
```
Read LAPTOP2.md (Rules) first; it overrides the board steps of the skill. /reel <name>
Build from reels/<name>/PLAN.md (approved) and the approved heroes. Status goes to the LAPTOP2.md Board.
```
If a Sonnet build stalls twice on the same 3D problem, finish that reel in an Opus chat (it's cheaper than a third
try).

### Long videos (three chats each, as in `Math_visual_generator/videos/cards/BUILD_CARD.md`)
Length: aim for 8–10 minutes only where the material earns it (a second layer that deepens the question, a turn
every 30–40 s). Never pad: if the script can't hold 8 minutes honestly, it stops at its natural length (≥ 4:00).

- **A. Script** (`/model opus`, `/effort high`, about $7):
  ```
  Read LAPTOP2.md (Rules) first. Chat A of BUILD_CARD for videos/<name> (laptop-2 item). Target 8-10 min if the
  material earns it. Stop when I approve the script; write HANDOFF.md.
  ```
- **B. Build** (`/model opus` if shots.json has custom shots, else `/model sonnet`; about $10–15):
  ```
  Read LAPTOP2.md (Rules) first. Chat B of BUILD_CARD for videos/<name>; read its HANDOFF.md.
  ```
- **C. Finish** (`/model sonnet`, `/effort medium`, about $3):
  ```
  Read LAPTOP2.md (Rules) first. Chat C of BUILD_CARD for videos/<name>; read its HANDOFF.md. Plan its reel entry
  in the Board (not in REELS_PLANS.md); don't build the reel.
  ```

### Suggested order
Day 1: setup → R0 (approve plans) → blind_spot A. Then R1 → blind_spot B, with reels 1–3 alongside → **budget
check** → the rest, one reel chat + one long-video chat at a time.

## 5. Budget (API list prices; on a subscription, read these as usage)
| Item | Est. |
|---|---|
| R0 plan 15 reels | $12 |
| R1 new 3D heroes | $20 |
| 15 reel builds (Sonnet) | $75 |
| 5 long videos × ~$22 (A + B + C) | $110 |
| Spare for fixes / one redo | $30 |
| **Total** | **~$247** |

**Budget check** after reel 3 and blind_spot's chat B: run `python Math_visual_generator/core/cost_report.py` and
read the laptop-2 rows in `videos/COST_LEDGER.md`. If spend is more than 20% over these estimates, drop the last
items in order (ice_glass, honeycomb, sugar_cube, then missing_bass) rather than lowering quality. Redos are the
biggest risk (one rejected reel cost 3× a normal one): never skip the plan and stills approvals.

## 6. Send back and merge (by USB, no GitHub)
**On laptop 2** (when the batch is done, or weekly), a fresh chat (`/model sonnet`, `/effort low`):
```
Read LAPTOP2.md section 6. Make the send-back zip: commit any finished work (rule 7), then create
laptop2_sendback/laptop2.bundle with `git bundle create laptop2_sendback/laptop2.bundle main..laptop2`
(it must include every laptop2 commit), and zip into laptop2_sendback_<date>.zip: the bundle; every Board item's
folder (reels/<name>/ and videos/<name>/) without build/, media/ and __pycache__/; and every file in
Math_visual_generator/three/public/ newer than the unzip (new 3D heroes, textures). Keep paths relative to
shorts-factory/. Tell me the zip's path and size, and list what's in it.
```
Copy that zip to the main laptop by USB.

**On the main laptop**, tell a chat: "merge laptop2 from <path to the zip>". It unzips next to the repo, fetches the
bundle (`git fetch <bundle> laptop2:laptop2`), merges into main, copies the media folders and three/public files into
place, moves the Board rows into `reels/REEL_STATUS.md` / `SERIES.md` / the Look register, resolves
`videos/identities.json` and `core/looks/*.json`, reviews the Code changes, then pushes (code + .md only).
Finished .mp4 files arrive in the zip, so you can post from the main laptop.

## Board (laptop 2 edits only this section)
| Item | Status (todo / planned / building / ready to post) | Look (setting · camera · music bed) | Folder | Notes |
|---|---|---|---|---|
| red_spot | todo | | reels/red_spot | |
| everest_trench | todo | | reels/everest_trench | |
| great_wall | todo | | reels/great_wall | |
| rolling_race | todo | | reels/rolling_race | |
| domino_chain | todo | | reels/domino_chain | |
| tallest_mountain | todo | | reels/tallest_mountain | |
| eclipse_400 | todo | | reels/eclipse_400 | |
| saturn_rings | todo | | reels/saturn_rings | |
| earth_smooth | todo | | reels/earth_smooth | |
| penny_drop | todo | | reels/penny_drop | |
| summer_closer | todo | | reels/summer_closer | |
| dead_stars | todo | | reels/dead_stars | |
| sugar_cube | todo | | reels/sugar_cube | |
| honeycomb | todo | | reels/honeycomb | |
| ice_glass | todo | | reels/ice_glass | |
| blind_spot (long) | todo | | videos/blind_spot | |
| qr_damage (long) | todo | | videos/qr_damage | |
| crash_floors (long) | todo | | videos/crash_floors | |
| jpeg_missing (long) | todo | | videos/jpeg_missing | |
| missing_bass (long) | todo | | videos/missing_bass | |

**Code changes** (file · one line why):
- (none yet)

**Reel entries planned for the 5 long videos:**
- (none yet)
