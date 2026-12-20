# Persona 3 Reload — iOS (nxnative)

Runs the Switch 2 release of Persona 3 Reload (`040091C0232EE000`, update v262144) on iPhone through
[nxnative](https://github.com/seedds/nxnative), installed with LiveContainer / Strata. This repo holds only the port's
changes to nxnative, as a patch, plus helper tools. **No game files, keys or builds are here:** you need your own copy
of the game.

## Status

| Build | What changed | Result |
|---|---|---|
| P3R-V12 | **Texture filtering** option (anisotropy cap, 4x by default, from cheemu21's kid-with-sword-remake): less GPU work and heat | Built 2026-12-20; **current version**, not yet played |
| P3R-V11 | Auto resolution reacts to heat (lowers sooner once the phone is warm, so iOS keeps the fast CPU cores) and can go down to 50% | On the phone, not yet reported |
| P3R-V10 | **Auto resolution** (lowers the 3D resolution only in heavy scenes to keep the frame rate steady, on by default), **Button names** tags beside the touch keys (Touch controls › Button names), iPhone 17 Pro button removed | Played: steady 60 until the phone warmed up (~80 s), then ~45 |
| P3R-V9 | Latest upstream nxnative merged in, **40 FPS** mode, iPhone 17 Pro preset button | Played: saves load; docked 60 not steady (GPU-bound) |
| P3R-V8 | Top-corner keys show their actions (Shift, Recover, Log, Camera) with icons | Played on iPhone (2026-12-15), works great |
| P3R-V7 | ZL / L3 / R3 / R restyled and mirrored in the top corners, menu button can be hidden (three-finger tap shows it), Texture memory 25 MB to 1500 MB | Built |
| P3R-V6 | New touch controls (white glass buttons with icons and labels, choose their color in Touch controls › Color), Persona-style ALL SETTINGS page, Texture detail setting and Texture memory down to 100 MB for 6 GB phones | Built |
| P3R-V5 | Texture memory setting (lower it on 6 GB phones such as the iPhone 15), GitHub button in the launcher | Built |
| P3R-V4 | Launcher fixes: Render scale slider (Unreal screen percentage), one Frame Rate bar (30 / 30 + Frame Gen / 60), fullscreen zoom and stretch really fill the screen | Built |
| P3R-V3 | Frame rate and frame generation are changeable in the launcher again (start at 30 fps + frame generation via the profile's new `launcher_default`, not the env file) | Built |
| P3R-V2 | Persona-styled launcher and touch controls, app icon, fullscreen mode (`DM_SCREEN_FILL`), texture conversion so iPhones without BC support (A15/A16, 6 GB) can try it | Built; on-phone testing in progress |
| P3R-V1 | Fix for Unreal's 62 GiB address-space reservation (`ue_region.py` learns the Switch 2 option name `SageVirtualAddressSpaceSize`) | Plays at a smooth 60 fps on iPhone |

### For testers on iPhones without BC textures (A15/A16)

Textures are converted to ASTC as they load: BC1–3 on the GPU, BC7 by a CPU encoder written for this port
(`dm/gfx/tex/nvn_bc7astc.c`). On the Mac this costs about 0.3 GB more than the native path (3.56 vs 3.29 GiB).
What to watch for:
- softer or slightly blocky detail on some surfaces (BC7 blocks with complex colour patterns)
- some textures the game draws into on the GPU may show stale content
- running out of memory

`DM_NO_BC_BC7=rgba8` in the app's `env.txt` makes BC7 exact again, at about 1.3 GB more memory.

## Build

```
git clone https://github.com/seedds/nxnative.git && cd nxnative
git checkout $(cat ../Persona-3-reload-iOS/patches/BASE.txt)
git apply ../Persona-3-reload-iOS/patches/nxnative-p3r.patch
```

Optional launcher wallpaper: put a 16:9 JPEG at `dm/games/040091C0232EE000/launcher_bg.jpg` (not included here).

```
DM_ENTITLEMENTS=../Persona-3-reload-iOS/config/extended_va.entitlements \
python -u scripts/build_ipa_from_nsp.py "<game>.nup" --platform ios --romfs separate --gpu none \
  --env-file ../Persona-3-reload-iOS/config/app-env.txt --app-name "Persona 3 Reload" --icon <icon.png>
```

The RomFS goes to the app's Documents folder as `romfs.img` once after installing.

`tools/` has the progress bar (`progress.py <build log>`), the Mac runner (`run-mac.sh`) and copy helpers.
`HANDOFF.md` has the full engineering notes.

## Credits

[nxnative](https://github.com/seedds/nxnative) · no-BC texture path from
[nxnative-nobc](https://github.com/mianmuhammadse/nxnative-nobc) · [bcdec](https://github.com/iOrange/bcdec) (MIT).
Persona 3 Reload is © ATLUS / SEGA; this project is not affiliated with them.
