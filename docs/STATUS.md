# Wangan Midnight — development status

23 December 2026. Early development, no release. Everything below was run headless on Linux x64 with the
**software renderer** unless noted, from an empty (unformatted) memory card. "Seen" means that a saved capture shows it.

## Disc

| Item | Value |
| --- | --- |
| Boot program | `SLPS_201.85`, version 1.02, NTSC, 2,084,016 bytes, entry `0x00100008` |
| Program SHA-256 | `83b38461cea7750f4fc9952cc72514d944319a342b8d70ec67caf28d6a8afe9c` |
| Image SHA-256 | `1926b1c5fce96fb81c79f375e5eda03421bfa88d74727539bd63d3821bae7adb` (1,943,984,128 bytes) |
| Contents | 55 files, one layer, 13 IRX modules plus `IOPRP242.IMG`, movies `WAN.PSS` and `WANCSEND.PSS`, no second program |

The image is complete: it covers its declared volume, no file is empty or cut off, and the last entry of `CDDATA.LOC`
ends exactly at the end of `CDDATA.000`. The download was small because `DUMMY.DAT` (1.3 GB) is all zeros. There was no
reference checksum to compare with, so I cannot tell whether that file held other filler on the pressed disc.

## Translation

280,074 instructions, 2,608 functions, 24,288 entries, 71 units. No rejected seeds and no unsupported instructions.
No run below reached untranslated EE code. 55 recorded VU1 programs give 97 compiled programs, 42 of them jump targets.

## First failure and fix

The first boot stayed black for ever. `ILSAMPLE.IRX` starts the i.LINK port while loading, and `ILINK.IRX` waited for an
interrupt that the runtime never raised, then for a valid node ID. `patches/ilink-interrupt.patch` supplies both.
Before: 20 of 20 captures black. After: the game boots with the same input.

## Seen

* Genki logo, caution screen, memory card prompt, opening movie to frame 4400, title, main menu.
* AC Scenario: maker, car, colour and transmission selection, name entry, course and time selection.
* First encounter, stage 1, Kandabashi at 23:00: toll gate scene, dialogue, free drive with countdown, introduction of
  Ota Kazuo (RX-7 typeRS), 3-2-1 start, battle, closing line, YOU LOSE, continue countdown, scenario menu.
* Battle gauge: both fill at the start. While the rival leads, the player's gauge turns orange and drains to empty,
  which ends the battle.
* Night visibility at 640x448: road, barriers, lane markings, buildings, mirror and rival are readable, also in a tunnel.
  The HUD digits have all their rows.
* Holding Cross accelerates (up to 182 km/h in a capture). Left taps move the car from the right wall to the left wall.

Captures with compiled VU programs are identical to the interpreted ones: 20 of 20 in the menus, 17 of 17 up to the
battle start. Hashes are in `tests/references/`.

## First win

`tools/pilot.py` reads the car positions from guest memory and drives with pad input only. It follows the rival's
recorded path and picks lanes around traffic. Two runs at different pace both won stage 1.

* The player passes the rival at about frame 10600. From then on the player's gauge stops falling and the rival's gauge
  drains: from 92% to 65% in the slower run, from 92% to 38% in the faster one (`tools/gauge.py`).
* **Both wins were decided by the 70 second timer.** Neither run emptied the rival's gauge.
* YOU WIN!, result screen (1'10"000, 59.8% SP left, rank D), then the story continues with the search for rival 2.
* Replaying the recorded pad input without the pilot gives 30 of 30 identical captures (`tests/inputs/stage1-win.txt`).

## Second encounter

Stage 2, Hiramoto Koichi, Skyline GT-R BNR32. Left alone the player loses. With the pilot the player leads from about
frame 16400, the rival's gauge drains to 23%, and the battle ends **on time again**: YOU WIN!, 72.3% SP left, rank C.
Three earlier attempts lost to traffic or a bend taken too fast.

The winning drive was made in two parts, joined at a state saved in mid-battle. Replaying the joined pad input from before
the battle (`tests/inputs/stage2-win.txt`) gives 34 of 34 identical captures, through the result screen. My 1300 s limit then
stopped that run at frame 22050 on the busy server. By then the story had gone on: search, introduction of Masaki (RX-7
typeRS FD3S), dialogue and the start of stage 3 on Route 11.

Every rival keeps his own slot in the car table: slot 1 in stage 1, slot 2 in stage 2.

## Memory card

The game formats the blank card, saves, and reports success. After a cold boot with only that card it says that the
data was loaded and skips the format question. Saving again right after that load, over the existing save, gives the
same five files byte for byte (`tools/card.py`).

The save differs from one made without playing in six data bytes of the scenario file (`0x6F0`) and one of the time
attack file, plus their checksums. The six bytes return after the reload. They appear in memory only after the session
ended (stage 1 won, stage 2 lost), and I do not know what they mean. The scenario menu offers no way to resume at
stage 2, and RECORDS still shows only the built-in times, so **no screen shows the stage 1 win after a restart**.

## Sound of the winning battle

85.0 s at 48 kHz, software renderer. No jump between two samples above 20,000 (largest 10,468). 1,005 samples sit at
full scale, so there is some clipping. The only digital silences are 1.65 s and 2.87 s long, at 74.7 s and 82.1 s, when
the battle is over. The graphics card run gives the same samples. **Nobody has listened to it yet.**

## Graphics card against software renderer

Same state (`pre-battle`), same input, 34 captures through battle and result screen, RTX 4000 SFF on Vulkan. No capture
is bit-identical. In the worst one 0.05% of the pixels differ, visible as thin vertical slivers in the digits of the
result screen. In the median capture 0.003% of the pixels differ by more than 8 levels.

## Not seen or not tested

* A win by emptying the rival's gauge, a win in stage 3 or later, Mission mode, replays, the ending movie.
* Sound by ear, movie sync, frame rate and pacing. The server is shared, so its run times prove nothing.
* A window, Windows or macOS builds, a live controller, analog pressure, wheels.
* i.LINK Battle mode. The patch answers like a console with no cable. The driver still prints `sce1394SbEui64(): failed -1`.
* A comparison with a console or PCSX2. "Readable" is my reading of the captures, not a match against a reference.

## What carries over from Tokyo Xtreme Racer Zero

* Shared: the general runtime patches (through the Tourist Trophy stack in `patches/order.txt`), content-based disc
  recognition and the `CDDATA.LOC`/`CDDATA.000` archive layout.
* Not needed so far: `txrz-hud.patch`. It matches Zero's own counter textures, and the digits here are complete.
* Left out for now, optional: wide race camera, texture filtering, achievements.
* `riding-input.patch` adds Tourist Trophy's B and Z keys. Later patches depend on it. Replace those bindings before a release.

## Reproduce

    tools/port.sh game.iso --no-explore
    python3 tools/run.py card-prompt --frames 720 --every 120 --live --save 700

Continue with `--from`. The full input route is in [ACCEPTANCE.md](ACCEPTANCE.md).

## Next step

Win stage 3 (Masaki, RX-7 typeRS FD3S, Route 11) and look for a win that empties the rival's gauge. Listen to the recorded
battle. `second-win` saved no state, so replay `tests/inputs/stage2-win.txt` with `--save` first.
