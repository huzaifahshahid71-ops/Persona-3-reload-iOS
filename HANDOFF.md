# Persona 3 Reload iOS — repo handoff (for Codex or a fresh Claude chat)

Written 2026-12-12. **Task:** put the P3R iOS port work into the user's GitHub repo
`https://github.com/huzaifahshahid71-ops/Persona-3-reload-iOS` (owner = the logged-in `gh` account, ADMIN).

**The repo is PUBLIC.** Never commit: prod.keys/title.keys or key values, the `.nup`, RomFS, `040091C0232EE000_build/`
(extracted/rewritten game code, shaders), any `.ipa` (contains the rewritten game executable), build/run logs,
the phone's device id or container ids, the user's email. Keep game art (wallpaper/icon) out of the public repo too:
it is the publisher's artwork — the repo says where to drop it in locally.

## Where everything is (local)

Base folder: `<P3R folder>/`

| Path | What |
|---|---|
| `nxnative/` | upstream `https://github.com/seedds/nxnative.git` at **`6a916734839a95c8e257e2a45c0094d959e4239d`** (2026-12-20), with the P3R work on local branch `p3r-v9` (V8 as one commit, then the merge of upstream) |
| `tools/` | `progress.py`, `est-feed.sh`, `run-mac.sh`, `machost.py`, `port_hunks.py` (ok to publish; `copy-feed.sh` has a device id in it, scrub or skip) |
| `app-env.txt` | the env file builds use (`--env-file`) |
| `reference/extended_va.entitlements` | iOS entitlements (`DM_ENTITLEMENTS`) |
| `art/`, `ICONS/` | user-supplied wallpaper + icon (NOT for the public repo) |
| `HANDOFF.md` | the original start-of-port handoff (build commands, phone rules) |

## Repo layout to create

```
README.md                 what this is, status, how to build
HANDOFF.md                this file (trimmed of private ids)
patches/BASE.txt          the upstream commit the patch applies to (6a916734…)
patches/nxnative-p3r.patch  `git -C nxnative diff --binary 6a916734 p3r-v9 -- . ':!dm/games/040091C0232EE000/launcher_bg.jpg'`
tools/                    progress.py est-feed.sh run-mac.sh machost.py port_hunks.py
config/app-env.txt
config/extended_va.entitlements
```

Check the patch applies: fresh clone of nxnative, `git checkout 6a916734`, `git apply --check patches/nxnative-p3r.patch`.
Commit as the user's account, message ending `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## What the patch contains (all verified 2026-12-12)

1. **`dm/tools/ue_region.py`** — Switch 2 UE 4.27 names the option `-SageVirtualAddressSpaceSize=`; the matcher only knew
   `SwitchVirtualAddressSpaceSize`. Fixing it removed the 62 GiB heap reservation that blocked boot. (P3R-V1)
2. **RE9 launcher/UI ported** — `touch_theme` in game.py, "Edit controls" in the game menu (DmGameMenu.h, GameMenu.swift,
   DmGamepad.m), themed launcher hook in Launcher.swift, `LauncherRequiem.swift`, build_ipa.sh copies
   `launcher_theme.txt` + `launcher_bg.jpg` from the profile.
3. **Persona launcher** — `dm/ios/Sources/LauncherPersona.swift` (enabled by profile `launcher_theme.txt` = `persona`):
   wallpaper, drifting shards, slanted menu bars, START, calendar/Dark Hour readout, typed notes.
   Profile: `launcher_theme.txt`, `touch_theme persona` in game.tsv; the touch theme is DmGamepad.m theme 3 (blue/cyan).
4. **Fullscreen** — `DM_SCREEN_FILL` fit/zoom/stretch (`present_fill*` in nvn_mtl.m, row in settings.tsv, docs row).
5. **No-BC (6 GB iPhones / A15–A16)** — ported from `https://github.com/mianmuhammadse/nxnative-nobc`
   (BC1–3 → ASTC on GPU, others decompressed, iOS no longer refuses non-BC GPUs, memory-warning trim), plus our own
   **CPU BC7 → ASTC 4x4 encoder** `dm/gfx/tex/nvn_bc7astc.c` (GPU test `dm/gfx/tests/t_bc7astc_hw.m`: ok).
   Mac `DM_TEST_NO_BC=1`: footprint 3.56 GiB vs 3.29 native (4.87 without the BC7 encoder). `DM_NO_BC_BC7=rgba8` = old path.
   Known gap: the game GPU-writes into BC7 (0x4e) mips; without BC those writes are dropped (log: "not written into its storage").
6. Tests updated: `test_launcher_settings.py`, `docs/env_switches.tsv`. `python -m unittest dm.tools.tests.test_env_switches
   dm.tools.tests.test_launcher_settings dm.tools.tests.test_settings dm.tools.tests.test_game_profile dm.tools.tests.test_ue_region` → 63 OK.

## Current state (2026-12-20, V12)

- **P3R-V12 is built, not yet played** (V11 is on the phone, not yet reported). V10 was played: steady 60 until the phone warmed (see V11). Before that, V10: V9 was played 2026-12-20: saves load (the save file must be named `SaveData001`, no extension), but docked 60 was not steady (GPU-bound), which V10's Auto resolution addresses.
- V9 builds on upstream nxnative `6a916734` (427 upstream commits merged into the V8 work; the patch base moved from `12f891ef`). The Python build scripts now need Python 3.10 or newer. A shader archive for one GPU (`--gpu g18p`) needs Xcode's Metal Toolchain (`xcodebuild -downloadComponent MetalToolchain`), but V9 stays on `--gpu none`: shaders compile on each phone, for any iPhone.
- Older sections below describe each version as it was when built.

## V12 (2026-12-20 22:25)

- **Texture filtering** (`DM_NVN_ANISO_MAX`, launcher: Game › Texture filtering; Game's own / 8x / 4x / 2x / Off; **4x by default for P3R** via `launcher_default`): a ceiling on every sampler's anisotropy (`nvn_aniso.h` `nvn_aniso_cap`, applied in `nvn_mtl.m` beside `DM_NVN_ANISO`'s floor; the single-level game twin compares against the capped game value). Ported from cheemu21's kid-with-sword-remake (Ocarina of Time on nxnative), whose iPhone builds run 4. Less texture reading per pixel → less GPU power/heat. The log names the highest anisotropy P3R asks for (`DM_NVN_ANISO_MAX: sampler ID … asks anisotropy …`).
- Reviewed the rest of kid-with-sword-remake (to L10.5): its engine fixes are already upstream (per-range texture view generations 98286e7b4, a 32768-entry serial log instead of its 1024 ring); Deadline boost (os_workgroup) is gone from its newest code; Cool mode ≈ our Auto resolution; 12 GB alias region not needed (P3R ~3 GB). Not ported: L10.3 per-draw cache fix (fb40045cc), aimed at Ocarina's always write-pending OS lock page; needs a `DM_NVN_CPUPROF` run to see whether P3R has the same pattern.
- V11 not yet reported on the phone.

## V11 (2026-12-20 22:10)

- V10 on the phone: a steady 60 for ~75 s (Auto resolution held 0.60-0.70), then at the first conversation the phone reached thermal *fair* (80 s after launch) and iOS moved the whole process to the efficiency cores (56% → 0% of CPU time on performance cores; the queue replay thread 4.5 ms at 3.2 GHz → 16.6 ms at 1.4 GHz). The frame rate fell to ~45 from the CPU side, while the GPU sat at 11-15 ms (18 ms peaks in the conversation at the 0.60 floor). Log: private `logs/phone-v10-docked60.log`.
- **Auto resolution is heat-aware:** while `dm_thermal_now() >= 1` every budget fraction is scaled by 0.8 (more GPU headroom, less power, so the CPU keeps more of the phone's budget). The floor is now **0.50** (was 0.60). Simulated on the V10 conversation: 18.5 ms at 0.60 → 0.52 (13.7 ms), or 0.50 (12.8 ms) when warm.
- Not yet confirmed on the phone. Suggested test besides: Handheld + 60 (less GPU work than docked).

## V10 (2026-12-20 21:50)

- **Auto resolution** (`DM_AUTO_RES`, launcher: Auto resolution; on by default for P3R via `launcher_default`): the host moves Unreal's render scale between 0.60 and Render scale to hold the frame rate. Every 30 presents it takes the mean GPU time of the last 30 frames (`hle_nvn.c` `nvn_recent_gpu_ms`) against the budget of `nvn_game_fps()` (60 / 40 / 30): above 92% it drops in one step to where the pixels fit 82%; under 68% it rises 0.03; 45 presents settle after each change (`hle_uecvar.c` `dm_ue_auto_res_step`). Why: the V9 phone log (docked, 60, scale 1.0) had GPU p50 ~21 ms (39 fps), not CPU or shader compiles. Simulated on that log it settles at 0.78 (~14.4 ms). Not yet confirmed on the phone.
- **Button names** (Touch controls › Button names, and a tick box in Edit controls; saved as `DmPadButtonNames`, off by default): a small tag with the real button's name (A, B, X, Y, ZL, ZR, L, R, L3, R3, +, −) at each key's lower right, like the Corpse Party / White Day ports. Persona theme only (`DmGamepad.m` `_tag`).
- The V9 **IPHONE 17 PRO MODE** button is removed (the owner did not want a device-specific button).

## V9 (2026-12-20 21:20)

- Upstream merge: 427 commits (memory, sparse textures, present pacing and more). Eight files were in conflict and were merged by hand, keeping both sides (`nvn_mtl.m`: the no-BC texture zero-fill takes the format, `tex_zero_fill(tex, bc_astc)`, next to upstream's render-target zero-fill).
- **40 FPS** on the launcher's Frame Rate bar (30 / 30 + Frame Gen / 40 / 60). Unreal games without a frame-step page: the host writes 40 to `t.MaxFPS`, and presents are held 3 ticks of the 120 Hz display link (`hle_nvn.c` `cap40()`: `fps_present_cap` accepts 40, `link_target_hz` returns 40, `present_period` 25 ms). `settings.tsv` offers 40 also with `fixups:UE_CVAR:t.MaxFPS`.
- **IPHONE 17 PRO MODE** button on the launcher (`LauncherPersona.swift` `a19Preset`): one tap sets Docked, 60 fps, frame generation off, render scale 1.0, 1080p out, 1000 MB texture pool, full texture detail; it lights up cyan with a check mark when all are set. Settings fixed by an env file are left alone. Aimed at a steady 60 on A19 Pro (12 GB); not yet confirmed on the phone.
- One shader of 32,286 fails to convert: a ray-tracing entry (`unsupported executable entry kind`), not used for normal drawing.

## V8 (2026-12-14 22:49)

- ZL / R / L3 / R3 show their P3R actions with icons, like the other keys: **SHIFT** (ZL, battle Shift), **RECOVER** (R, field Auto-Recover; Assist in battle), **LOG** (L3, conversation log), **CAMERA** (R3, centre camera). From the PS/Xbox guides (LT/RB/L3/R3 by position). Slightly bigger keys (`PK_SH_R` 27, `PK_CLK_R` 22).
- Fixed: the saved in-game menu-button choice was read through an `NSInteger *` passed as `int *` (V7 bug; could misread the saved mode).

## V7 (2026-12-14 22:46)

- **ZL, L3, R3, R** restyled for the persona theme: round glass keys with the button name, mirrored in the top corners (ZL+L3 left, R3+R right; `PK_SH_*`, `PK_CLK_*`, `personaNamedKey`), joined by a thin line with a slanted end tick. Button names, not actions (their P3R roles are unverified).
- **Menu button Hidden mode** (`DM_MENU_BUTTON=hide`, `DmMenuModeHidden`): the gear stays at 0% until a three-finger tap shows it for 3 s. Also choosable in-game (Touch controls › Menu button: Dimmed / Auto-hide / Hidden; bridge `dm_menu_mode*`), saved as `DmMenuMode` with the launcher value it overrode (`DmMenuModeEnv`); a changed launcher value wins.
- **Texture memory** options: Game's own, 1500, 1250, 1000, 700, 500, 300, 200, 100, 50, 25 MB (the host has no lower limit).
- Incremental build (game files, rewrite and shaders reused), 3 files compiled.

## V6 (2026-12-14 22:28)

- **Touch controls redesigned** (theme 3, `DmGamepad.m`): white-ish round glass buttons with thin rims, gloss streaks, icon + label. Right cluster ATTACK (Y, largest), TALK (A), PERSONA (X), BACK (B), DASH (ZR); bottom-centre bar MENU (+), MAP (L), NAVI (−) with slanted end ticks; stick ring with chevrons and a Persona mask on the knob. ZL, R, L3/R3, D-pad unchanged. Button roles are a best guess from PC/console guides, not checked against the Switch prompts.
- **Control color**: in-game menu › Touch controls › Color (White default, Silver, Cyan, Blue, Red, Gold, Pink, Green), saved per game as `DmPadColor`; Reset restores white. C bridge `dm_pad_color*` in `DmGameMenu.h`.
- **ALL SETTINGS** is a Persona-styled page (`PersonaAllSettings` in `LauncherPersona.swift`): section tabs, slanted rows, changed-from-default dot, side panel with note, chips or slider, DEFAULT. MORE opens the old sheet (account, cloud saves).
- **Memory**: tester logs (iPhone 15) showed growth is the game's GPU pools (193 → 305 pools, +1.2 GB), not the shader library (45 MB copied). New **Texture detail** (`DM_UE_MIP_BIAS` Full/Reduced/Low → `r.Streaming.MipBias` kept at least that value, `ue_mip_bias_tick` in `hle_uecvar.c`; cvar added to `ue_cvar.py`). **Texture memory** now goes down to 100 MB (500/400/300/200/100).
- Mac check (no Mac shader library, logic only): PoolSize 2000 → 100 MB and MipBias 0 → 1 on both threads. Rewriter found MipBias at main+0x85f6678. 1 of 32,286 iOS shaders failed (same as before).
- Suggested for iPhone 15 testers: Texture detail Reduced + Texture memory 500 MB.

## V5 (2026-12-13 20:44)

- **Texture memory** (launcher, under ALL SETTINGS; iOS only): `DM_UE_TEXTURE_POOL` = Game's own / 1500 / 1000 / 700 MB. P3R asks for a 2000 MB `r.Streaming.PoolSize`. `hle_uecvar.c` `ue_pool_tick` now also lowers it when the env/launcher sets it (the profile still only raises). On the Mac title screen 800 MB kept the footprint at 3.15 GB vs 3.5 GB default. Meant for 6 GB phones (regular iPhone 15). Phone V4 log at 0.5 render scale: 2.72 GB footprint at frame 2700.
- **GitHub button** on the Persona board above the note: opens the public repo in an in-app Safari sheet (fallbacks: openURL, then copy the link). Not checked on a device yet.
- Phone check of V4: render scale writes landed (100 → 50, game never reset them); stretch applied.

## V4 (2026-12-13 20:15)

Fixes for the three launcher bugs the user found on V3:
1. **No render resolution slider:** `DM_RENDER_SCALE` was shown only for games with a per-game render-scale stub. For Unreal it now works through the engine's own variables. `ue_cvar.py` NAMES gained `r.ScreenPercentage`, `r.DynamicRes.OperationMode` and `r.DynamicRes.MaxScreenPercentage`. `dm.h` widened `ue_cvar` to 12 entries x 48-char names, since the last name is 32 chars. `hle_uecvar.c` `ue_render_scale_tick` multiplies the game's own value by the scale. settings.tsv shows the row for `fixups:RENDER_SCALE|fixups:UE_CVAR:r.ScreenPercentage`. settings.py gained `|` conditions, and `fixups_keys` now accepts `:` and `.` in keys. P3R runs dynamic resolution (OperationMode 2). On the Mac at 0.5, both percentages were written 100 → 50. The visual change has not been confirmed (only the intro movie was reachable without a controller).
2. **30 fps still showed 60:** the Persona board showed only 6 bars, so Frame Gen (default on) never appeared. Now there is one Frame Rate bar cycling 30 FPS → 30 + FRAME GEN → 60 FPS, and 7 bars. Launcher `apply()` also now turns off a hidden sub-setting (Frame gen with 60 fps). On the Mac, `DM_FPS_TARGET=30 DM_FRAMEGEN=0` holds 30.0 fps.
3. **Fullscreen zoom/stretch showed 16:9:** front_ios.m laid the game view out at 16:9 (dm_layout aspect fit), so the drawable was 16:9. Now the landscape overlay view takes the whole screen for zoom/stretch. DmGamepad pushGame maps touches onto the cropped picture for zoom.

## V3 (2026-12-12 23:13)

`app-env.txt` no longer sets DM_FPS_TARGET / DM_FRAMEGEN: a value from an env file is **fixed** in the launcher (DM_ENV_FILE_KEYS),
which locked the frame rate on V1/V2. New profile key `launcher_default` (dm/games/settings.py, README, docs_patches NOT_SWITCHES)
gives the launcher's starting values instead: P3R `launcher_default DM_FPS_TARGET=30 DM_FRAMEGEN=1`, changeable by the player.

## Status

- **P3R-V1** (ue_region fix only): on the phone, plays at a smooth 60.
- **P3R-V2** (everything above): built 2026-12-12 23:02, copied to Strata Documents; user has not reported on it yet.
- Untested: the Persona launcher, screen fill and touch theme on a real phone; no-BC on a real A15/A16 phone.

## Build (from `nxnative/`)

```
PATH="<python venv with nxnative deps>/bin:$HOME/.local/bin:$PATH" \
DM_ENTITLEMENTS="../reference/extended_va.entitlements" \
python -u scripts/build_ipa_from_nsp.py "../Persona 3 Reload [040091c0232ee000][v262144].nup" \
  --platform ios --romfs separate --gpu none --env-file ../app-env.txt --app-name "Persona 3 Reload" \
  --icon ../art/icon.png > ../build-vN.log 2>&1
```
Then rename the IPA to `P3R-V<n>.ipa`. Open `python3 tools/progress.py <log>` in a terminal tab. The wallpaper goes to
`nxnative/dm/games/040091C0232EE000/launcher_bg.jpg` (made from art/launcher_bg_src.jpg with sips, JPEG q85).

## User rules

Never sign/install builds (user installs). Copy to the phone only when asked, with a progress bar. Never list phone folders.
Never print key values. Commit/push only when asked (this push was asked for).
