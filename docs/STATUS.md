# Wangan Midnight — development status

First written on 23 December 2026, before the first release. Everything below was run headless on Linux x64 with the
**software renderer** unless noted, from an empty (unformatted) memory card. "Seen" means that a saved capture shows it.

## Next version (not released)

- [strict-vsync.patch](../patches/strict-vsync.patch): F1 offers VSync off, on and strict. Strict is for a screen that still tears with VSync on. It costs some more delay, and on a screen slower than the game the game slows down too. In the start window and in RecompLauncher, On is already the strict kind.
- [screen-awake.patch](../patches/screen-awake.patch): the screen may sleep while the game is minimized, and five minutes after the last input while its menu is open.
- Linux: a compiler that is slow to answer on a busy computer is not taken for a missing one. The setup then fetched build tools for nothing.

Both patches come from ps2nr. Not seen in the game yet.

## 1.1.0: the disc image read beside the game

[disc-beside.patch](../patches/disc-beside.patch) brings a change of [ps2nr](https://github.com/PipeKnight/ps2nr) (commit `dfd8b2b`) into this game's older engine: a thread of its own reads the disc image and
fetches ahead, so that a disk that is slow for a moment does not stop the picture. The first read at a new place still waits. It is on in a window, except when a recording is played back;
`PS2_DISC_BESIDE=0` turns it off. The package check builds and runs `ps2discbesidetest`, once plain and once as on a busy computer.
Compared with 1.0.2 on the real disc (2 January 2027, software renderer): from power-on into the first battle, 9,000 frames with 150 pictures, and over the recorded win of stage 1, 105 pictures. Pictures, sound and the number of cycles are the same.

## 1.1.0: start window and choice of the folder on Windows

The Windows program is now the shared start program of [ps2nr](https://github.com/PipeKnight/ps2nr), unchanged in [packaging/kit](../packaging/kit); [Launcher.cs](../packaging/Launcher.cs) holds this game's names and settings.
It asks for the disc image, picture format, resolution, VSync, input lag, display and controls. The first four settings are lines of `keys.ini`, the same ones that F1 writes, and the window shows what F1 chose last.
The first start asks where the files go. An installation in `%LOCALAPPDATA%` goes on without that question.
A folder that is or lies in the one of another of my ports is refused, because both would be moved or deleted together.

- [begun-keys.patch](../patches/begun-keys.patch): the window may write `keys.ini` before the first start. The game then makes the whole file with its keys and explanations out of it. `ps2padtest` checks that.
- A start while the game or its setup is running is refused after 5 seconds with exit code 3. It used to wait for up to 30 minutes on Windows, and without an end elsewhere.
- The log of a setup that failed ends with the reason, and the window shows it.
- `tests/windows_folder.py` uses the real windows with a made-up game: first start, settings, later starts, moving, refused folders. It needs Windows, and passed on GitHub's machine on 2 January 2027.

**The release check of 1.1.0** on 2 January 2027, on Linux with the real disc and the software renderer:

- Over an installation of the published 1.0.2 in a folder named `home 102 [ä]`: setup in 1,177 seconds with four compilers, 55 vector programs. Card, `keys.ini` with a changed key and the quick save of 1.0.2 unchanged, one build left. The quick save loads; a second start ends with exit code 3.
- Loading a quick save begins a new recording of the buttons beside it and keeps the old one as `.prev.inputs`, as before.
- The card of a player with five missions: both versions draw the same 16 pictures up to the mission menu, with the same number of cycles.
- The signed files: checksums right; the Linux package differs from the one set up above in its version only; the Windows program, its ZIP and the Mac app hold the same support files. The signed AppImage uses the finished setup without compiling, starts with all 14 choices of the launcher profile and makes a whole `keys.ini` out of what the start window wrote.
- The game as installed above against the installed 1.0.2: the 150 and 105 pictures, the sound and the cycles named below are the same.

## 1.1.0: wide race camera, display settings, patient setup

**State on 2 January 2027:** set up as a whole on Linux from the real disc and driven against 1.0.2.

- **Picture format** ([wide-race.patch](../patches/wide-race.patch)), wished for by a player: 4:3 as before, the whole picture at 16:9, or a wide race camera for windows up to 32:9. F1, Display settings, or `--wide-camera`. Off at first.
  The race keeps two views in memory, 640x224 and 640x112, 2,144 bytes apart, exactly as Tokyo Xtreme Racer: Zero. The width of the first one is 1.0; with 0.75 written there, released 1.0.2 drew the first battle
  with more of the road at both sides in the right shape (14 pictures of frames 7,650 to 9,600; the other car's marker follows). The menus have one view only, so they stay 4:3.
  The displays are known by this: depth 0, drawn without looking at the depth, into the picture of 640 pixels. The mirror, the needles and the frames that cut off the life bars move with them.
  `ps2widetest` checks the camera, the switch, quick saves and the displays with made-up memory.
- **Display settings in F1** ([f1-display-settings.patch](../patches/f1-display-settings.patch), from my Battle Gear 3 port): full screen, window size, VSync, less input lag, the pictures a second.
- **Auto for the resolution waits for the compiler** ([auto-compiling.patch](../patches/auto-compiling.patch), from my TOCA Race Driver 3 port).
- **A slow computer may take as long as it needs in the setup.** The unseen race had one hour in all. Now pictures and lines of the log count, and only a run in which nothing moves for an hour is ended. The setup also shows how far the race is.
- **A folder whose name has letters that the old code page of Windows does not know** no longer stops the setup, from my Rumble Racing port (0f781df). The package check uses such a folder.

**Seen with the real disc** on 2 January 2027, a picture every 150 frames from the software renderer:

| | Result |
| --- | --- |
| 4:3, recorded win of stage 1, 6,300 frames | 42 pictures and the number of cycles exactly as in 1.0.2 |
| The same race with the wide camera at 16:9 and 21:9 | more road at both sides, nothing missing at the edges; dials, needles, mirror, portraits, spoken lines and life bars in shape; time, speed and life bars as at 4:3 |
| 16:9 in Time Attack, mission 1 up to its result menu, pause and back | the same |
| F1 in a window during the battle, drawn by a software Vulkan | 4:3, 16:9 stretched, wide camera and back to 4:3 change at once, and `keys.ini` keeps each choice |

**The whole setup** with the real disc took 719 seconds with four compilers on a busy computer and prepared 55 vector programs, as many as 1.0.2. The installed game against the installed 1.0.2, from power-on into the first battle and
over the recorded win: 150 and 105 pictures, the sound and the number of cycles are the same.

**Open:** a real graphics card; a real Windows PC; the later stages with the wide camera.

## Disc

| Item | Value |
| --- | --- |
| Boot program | `SLPS_201.85`, version 1.02, NTSC, 2,084,016 bytes, entry `0x00100008` |
| Program SHA-256 | `83b38461cea7750f4fc9952cc72514d944319a342b8d70ec67caf28d6a8afe9c` in the DVD copy all tests used; `85803eb5a14fff3647745f7ffb61120743bbd68d55c1390ff6d71c5962ed3e4f` with its two changes undone |
| Original | one CD, 314,140 sectors of 2,352 bytes (738,857,280 bytes), SHA-1 `00354864962b2b24ffce8038cf334b49b45a4947`, after [Redump](http://redump.org/disc/45896/) |
| DVD copy, SHA-256 | `1926b1c5fce96fb81c79f375e5eda03421bfa88d74727539bd63d3821bae7adb` (1,943,984,128 bytes) |
| Contents | 55 files, one layer, 13 IRX modules plus `IOPRP242.IMG`, movies `WAN.PSS` and `WANCSEND.PSS`, no second program |

**The original and the DVD copy** (for 1.0.1). The game came on a CD. The image used here was turned into a DVD image: a filler file
`DUMMY.DAT`, the maker's name in the volume, and two words in the program's disc library. `sceCdMmode` always asks for a DVD
(`0x131054`: `24100002` for `0080802D`), and `sceCdGetDiskType` always answers "a CD" (`0x1316F4`: `24020012` for `0200102D`). The CD's
words are known from the same library in five other games. The setup knew only the changed program and refused the original.
[disc.py](../tools/disc.py) now puts both words back before it compares. It also accepts a program in which at most 16 of 2,036
blocks differ, and says so in the log, because the original's own checksum is not known to me; in another version nearly all blocks
differ. The game's own code asks for a CD and accepts disc type `0x12`, so the drive now answers that
([disc-type.patch](../patches/disc-type.patch)). It reads as fast as before, faster than a real CD drive.

Tested with an image turned back from the DVD copy: 2,352-byte sectors, both words restored, no `DUMMY.DAT`, directories from sector 22
and files from sector 26 on. With 150 empty sectors at the end that gives exactly the size Redump lists, so the files have their
original lengths. From power-on into the first battle (9,000 frames) the CD, the DVD copy and version 1.0.0 give the same 30 pictures,
the same sound and the same cycle count. Losing that battle, saving on a blank card, loading after a restart and saving again gives the
same card byte for byte. On 28 December 2026 a player set 1.0.1 up from their original CD
and reported that it compiles and runs well (SteamOS, Ryzen Z1 Extreme). I have no such image myself. A quick save made with the DVD copy freezes the game when
it runs from the CD, because the files lie elsewhere. Quick saves of the CD therefore have their own folder, `CD/states`; the memory
card works with both.

The image is complete: it covers its declared volume, no file is empty or cut off, and the last entry of `CDDATA.LOC`
ends exactly at the end of `CDDATA.000`. It compresses to a small file because `DUMMY.DAT` (1.3 GB) is all zeros. There was no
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
  The HUD digits have all their rows; single letters needed `field-lines` (see below).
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
stopped that run at frame 22050 on the busy test computer. By then the story had gone on: search, introduction of Masaki (RX-7
typeRS FD3S), dialogue and the start of stage 3 on Route 11.

The rival was in slot 1 of the car table in stage 1 and in slot 2 in stages 2 and 3.

## Third encounter: a win by emptying the gauge

Stage 3, Masaki, RX-7 typeRS FD3S, Route 11 and the Bayshore line. The player passes for good at about frame 24400, the rival's
gauge runs empty and the battle ends **before the timer**: clear time 1'09"183, 45.8% SP left, rank B. Replaying the pad input
alone (`tests/inputs/stage3-win.txt`) gives 35 of 35 identical captures.

Five attempts: one win on time (3.5% SP left, rank E), this win, two losses (rival's gauge at about 23% and at 78%), and one
stopped by my time limit. Below about 25% the gauge flashes, so `tools/gauge.py` is unreliable there and I read the pictures.

## Fourth encounter

Stage 4 ("R200CLUB", Bayshore line) has two battles and one result screen. **Both are won on time**, clear time 2'49"000, 58.1% SP,
rank D.

1. Two rivals at once, 99 seconds. One rival's gauge is empty, the other is behind with about 77% left.
2. A third club member, 70 seconds. The player leads when the time ends, with about 58% against 66%.

The second battle took eleven lost attempts over its full length. The best one led with 17 seconds left; from a state saved
there, eight of ten variants won. The winning inputs are joined in `tests/inputs/stage4-full-win.txt`. Replayed from before the
stage, that file alone gives 76 of 76 captures identical to the runs it was joined from. The second battle, fully drawn, gives
34 of 34 identical to the replay with skipped drawing. After the result the game looks for the next rival and starts stage 5
(state `stage4-full`, frame 41850).

Two of the ten variants stood still for minutes and hit their time limit. The test computer pauses these jobs at times, and both stopped
at the same moment. Run again, both finished and won, with identical pictures up to the pause.

## Fifth encounter

Stage 5, Kuroki, Skyline GT-R (BCNR33), Bayshore line, 70 seconds. **Won on time**, 41.6% SP, clear time 1'10"000, rank D. The rival still
has almost all of his gauge. Six attempts over the full length lost, then nine from a state halfway; one of ten
over the last 17 seconds won. Several of the others were passed in the last second. The joined input is `tests/inputs/stage5-win.txt`, from
the state `stage4-full`. It alone gives 35 of 35 captures identical to the runs it was joined from, and the same 35 fully drawn.

After the result the game goes on by itself to the next rival, Kamiya in a Lancer Evolution, again with 70 seconds. The state
`stage5-full` (frame 49950) is 20 seconds into that battle, with the player standing still.

## Sixth encounter

Stage 6, Kamiya Eiji, Lancer Evolution V GSR, Bayshore line, 70 seconds. **Won on time**, 38.5% SP, clear time 1'10"000, rank E. Two
of six attempts won, this is the better one. `tests/inputs/stage6-win.txt`, from the state `stage4-full`, replays stages 5 and 6 to the
same results. Stage 6 fully drawn gives 33 of 33 captures identical to the replay with skipped drawing. The win was driven
on the build before the shared fixes below and replayed on the one with them.

After it comes stage 7, Kijima Koichi in an RX-7 FC3S, again with 70 seconds.

## Seventh encounter

Stage 7, Kijima Koichi, RX-7 FC3S, from the Bayshore line through the Daikoku junction to the K5, 70 seconds. **Won on time**, 61.5% SP, clear
time 1'10"000, flat out 1'03"983, rank C, total time 9'48"183. The rival has about 40% of his gauge left. With ten seconds to go the game
calls "とにかく前へ出ろ！" (just get in front): whoever leads when the time ends wins.

Twenty-two attempts lost. The recording with a standing player misled the test driver in two ways: this rival drives the ramps much
faster when the player is close, and the free lane is to his right, not to his left. With line, width and speed taken from
the lost races, three of six passed him in the ramps, and two of six from saved states there won. `tests/inputs/stage7-win.txt`, from the
state `stage6-full`, replays the stage alone; 31 of 31 captures are the same fully drawn and with skipped drawing.

## Final stage

The first battle is against Akikawa Reina in a Skyline GT-R (R32), Yokohane line, 99 seconds. **Won on time** with about 15% SP left, 16 m ahead.
The Skyline pulls away by more than 100 m at the start, so the gauge is nearly empty when the player catches up. Eighteen attempts lost,
nearly all just after the end of the road measured so far. With the road known to four seconds before the finish, four
of six won. `tests/inputs/stage8-win.txt`, from the state `stage8-start`, replays the battle alone and gives 41 of 41 captures identical to the
runs it was joined from.

The stage does not end there. After a scene a second battle starts at once: Asakura Akio in the S30 Z and Akikawa again, two gauges and no
visible time limit. With the player standing still it ends in game over and the menu.

**Won on 25 December 2026**, by emptying Akio's gauge: clear time 4'10"283, 29.7% SP left, rank C, total time 13'58"466. After the result
screen the closing lines and the staff roll with a password follow, so the first scenario is finished. The staff roll
runs to its end at frame 88,200 without a fault that I can see. Then the game unlocks Akio's S30 Z for the scenario, Time Attack and i.LINK battles, one
confirmation each, and returns to the scenario menu.

The test driver went from saved state to saved state, 7.5 seconds at a time, and kept the best few of 464 short drives. It reads the positions of
the cars and the gauges from the game's memory. `tests/inputs/stage8-final-win.txt` holds the pad input of the winning chain alone. From the
state `stage8-second` it replays the whole battle in one go; 21 of 21 captures are identical to the drives it was joined from (with
skipped drawing). Fully drawn, the whole battle gives the same 68 of 68 captures.

## Shared fixes taken over

Thirteen patches of the sibling ports were added in one build and compared with the build before it: the first mission fully drawn with its
saved state, the second battle of stage 4, stage 5 and a cold boot, 116 captures in all.

* **`texel-rounding` changes pictures.** At most 18 of 286,720 pixels per capture, by one or two brightness steps, in the largest cases
  around the gauges. The same build with only this fix taken out of `raster.cpp` gives 116 of 116 captures identical to the old
  ones, so the other twelve change none of them. On the graphics card 6, 2 and 0 pixels differ by one step (lap, battle, menu).
* **The saved state differs in 39 of 42 million bytes**, the same with and without `texel-rounding`. Nearly all look like clocks. One
  is a time that the game measures (585,711 before, 586,487 now). The cause is `gif-path3`, which lets the game see a Path 3 transfer
  as busy for a while: the same build without it has the old value in all 39 bytes.
* `tools/backend-tests.sh` builds and runs the backend's tests for the IOP threads and the controller path. All pass.
* `build-simd` chooses AVX2, SSE4.1 or SSE2 for the processor of the building PC. It replaces this port's own patch with the same compiler
  options. The runtime translation uses the shared `live-sse41`. The SSE4.1 and SSE2 builds give the same 116 captures and the same saved state as the AVX2 build. Neither
  contains an AVX instruction. They ran on a processor with AVX2; no older processor has been tried.

Left out: `gs-native32` and `z-parallel-draw` (Intel graphics) do not apply on top of the later scaling and mipmap work.
`z-intel-dx12-draw` uses a variable that `gs-native32` declares, so alone it would break the Windows build. `achievements` downloads a library
during the build and waits for a decision for all ports. `focus-input` is already part of `riding-input`.

**A second round, 25 December 2026:** `decode-index`, `vif-in-place`, `upstream-tile-spans`, `upstream-shape-append`, `upstream-packed-triplets`,
`quick-load-version-notice`, `host-uploads`, and for tests `no-sdl-picture` and a newer `test-driver`. With the software renderer they change
nothing: the first mission fully drawn, stage 5, the second battle of stage 4 and a cold boot give 116 of 116 identical captures, and the
saved state after the mission is the same to the last byte. The new build was made by the player setup, the old one by `tools/port.sh`.
`achievements-bracket-path` is left out, because this port has no achievements.

* `host-uploads` (from Battle Gear 3, 3b73629, for 0.1.2) watches for very slow copies to the graphics card (Linux with NVIDIA). When several in a row
  or within a second lose too much time, the game sends its data through ordinary memory from then on, now with the textures too. All checks on the
  card, 26 December 2026, against the build before it:

  | Run | Way of the data | Captures the same |
  |---|---|---|
  | Power-on into the first battle, 1x | normal; changed over by itself after 4 slow copies (282 ms lost, 0.29 MB in 212 ms) | 60 of 60 |
  | The same, every texture copy slowed (`PS2_TEST_SLOW_TEXTURES=1`) | changed over after 49 texture copies (253 ms lost) | 60 of 60 |
  | Stage 4, 1x and 2x | normal, no change | 20 of 20 each |
  | Stage 4, 1x and 2x, every texture copy slowed | no change: this scene copies too few textures (91 to 109 of the 250 ms) | 20 of 20 each |
  | Stage 4, 1x and 2x | ordinary memory from the start (`PS2_GPU_HOST_UPLOADS=1`) | 20 of 20 each |

  After both changes no copy went the direct way any more. The first run is the only change in this game that nobody forced. Whether it was the lasting fault
  of the other ports or a short jam on the shared computer is not known: the run took as long as the one of the build before, 115 and 120 s.
  Speed after a change was not measured. `tools/check_package.py` runs the test of the rule (`ps2uploadtest`).
* `sound-driver` and `silent-clock` (both from Battle Gear 3, 1156b53) come after it, for 0.1.2. With a sound driver that SDL cannot use
  (`SDL_AUDIODRIVER=nosuch`) 0.1.1 stops at once with "Audio target not available"; with the patch the game goes on without sound, 3,000 refreshes in
  50.00 s. `silent-clock` keeps the speed when a driver but no device is there. That fault hardly shows in this game: from the opening to the
  title 0.1.1 ran at 60.06 and 60.13 refreshes a second, the new build at 59.98 and 60.01 (`AUDIODEV=nosuchdevice`, on the graphics card).
  `tools/check_package.py` runs the tests of both and of `field-motion`.
  With the software renderer 80 of 80 captures with these two and an earlier form of `host-uploads` are as before.
* The lap, the battle and the main menu on the card are identical to the build before, one capture each.

* `field-lines` (from Battle Gear 3) was added last. The game draws 224 lines per field and moves the whole display up by half a line in
  every second field, so that a TV shows the two halves of each letter between each other. The window mixed both at the same height, which
  smeared the upper edges of the letters. With `PS2_FIELD_LINES=1`, which the player setup sets, names, digits and signs are complete in
  window pictures of stages 1 and 4. Saved captures hold one field and do not change: stage 5, the second battle of stage 4 and a cold boot
  give 80 of 80 identical ones. `tools/run.py --every 0` saves none, so that a window shows what a player sees.
* `field-motion` (from Battle Gear 3), `field-motion-text` (new) and `field-motion-both` (from Battle Gear 3) follow it for 0.1.1. The game draws a new picture for every field, 60 a
  second, so mixing two fields showed whatever moved twice: in 0.1.0 the number plate of the RX-7 in stage 1 reads "KK..OO" in a bend. With
  `PS2_FIELD_MOTION=1` what moves comes from the newest field alone. That alone broke up the lettering, which
  lies over the moving road all the time: "FC3S" and the name of the road lost half their lines whenever a wall or a sign passed behind them.
  `field-motion-text` counts for how long each pixel has kept its colour. After 22 fields of its kind (about three quarters of a second) it
  counts as fixed and stays complete. When something changes after standing still that long, in the pixel or within four lines of it, the
  newest field alone is shown, so that no old digit is mixed into a new one. It also keeps the last two fields of each kind apart: a field can
  be missing when the card is not done in time, and in the order of arrival the rule then compared fields with different rows.
  * That alone brought back mixed numbers: a pixel counted as fixed when it stood still in one kind of field, and running digits keep coming
    round to the same few shapes. With `field-motion-both` and `PS2_FIELD_MOTION=2`, which the player setup sets, it must have stood still in
    both kinds. Counted on 349 successive fields of a Time Attack lap: parts of an older number in the running lap time in 70 fields without
    any lettering rule, in 215 with `field-motion-text` alone and in 70 with both. The fixed lettering there stays as complete (0.5 % and less
    from one field only, 1.5 % for the small labels). The numbers on the dials pay for it: 10 to 14 % instead of 5 to 8 %, against 36 to 49 %
    without the rule. Taking only the field before for the condition was tried too; it mixed more of the moving road and helped no digit.
  * The picture reaches the window in two ways: directly from the card (WebGPU, the default, the rule is in the shaders) or through SDL (the
    rule is in C++). Pictures of stages 1 and 4 were taken both ways at 1920x1080 and 4x, and directly also with every seventh field left out
    (`PS2_TEST_DROP_FIELDS=7`). In 24 of them cars and plates are there once and sharp and the lettering is complete. In 83 enlarged samples
    of "STAGE" and "FC3S" some lines are missing only in the first pictures after a state is loaded and where a bright lamp has just come
    up behind the letters. Those were taken with the value 1. With 2, 14 whole pictures from the same runs and a lap look the same, and 16
    enlarged ones of the running lap time show one clear number each.
  * The backend's test `ps2fieldmotiontest` covers lettering over a moving picture, a digit that changes after a long time, a parked car that
    starts to move and missing fields, without game data. It tests the C++ version; the shaders were only checked in the pictures, none of
    which caught the very field in which a digit changes. Saved captures do not change: 80 of 80 are the same as before.
  * Measured on 700 successive fields of the two stages: of the label "STAGE", which lies on the road, 77 to 85 % of the pixels that differ
    between the two kinds of field were shown from one field only without `field-motion-text`, 6 to 7 % with a wait of eight fields and 0.1 %
    with 22. For the numbers on the dials it was 29 to 39 %, 7 to 9 % and 3 to 5 %.
  * Limits: digits that change more often than about every three quarters of a second still have half their lines while they run, and new
    lettering needs that long to become complete over a moving picture. Letters next to something that appears after a long dark stretch can
    look jagged for a field or two, and enlarged pictures show a few faint specks along moving edges. Nobody has judged it in motion on a
    screen. What it costs the graphics card stands under [Speed](#speed).

The references in `tests/references/` hold for both builds. Against the build before
them the pictures of all runs differ by the 18 pixels above at most.

Skipped drawing is exact in battles but not in scenes. Some scenes mix each picture with the one before (motion blur). When the frames between
are not drawn, an old picture stays in the mix. After the first battle of the final stage this shows as a ghost of the driver's
face over the road; fully drawn it is not there. In `mission-drive` it changes one capture during a change of scene (frame 5,900). The references
`mission-drive`, `stage7-win` and `stage8-win` are fully drawn. The older ones hold for the way they were recorded.

## Player setup

`tools/desktop.py --prepare` built the game from the real disc on Linux on 25 December 2026: 72 units, no rejected code addresses, no unsupported
instructions. It took 8 minutes with four compile jobs on a shared server and needs about 260 MB. It then plays from
power-on with a blank card into the first battle (`tests/prepare.route`) and compiles the 55 vector programs used on the way; the next start
loaded all 55. The first mission needs at least two more and stage 5 one more, which are compiled during play.

The published 1.0.2 (9b71ffb) went through its trial on 29 December 2026, on a shared server. The AppImage did a fresh setup from the DVD copy and one from the
[turned-back CD image](#disc), started from both, refused wrong files and took every launcher setting. Over the published 1.0.1 it kept the card, the keys and the quick
saves and loaded a quick save. From power-on into the first battle (9,000 frames) the 30 captures, the whole sound (28.7 MB) and the cycle count are those of 1.0.1 with
both images; 1.0.1 ran twice as a control. A card saved with the CD, read after a restart and saved again is the card of 1.0.0 byte for byte. A quick save
of 1.0.0 goes on with the same 7 captures. Under Wine the Windows EXE knew both images, refused another game and began the setup; I stopped it there. Not tried: a real Windows PC and a Mac with a disc, RecompLauncher itself.

The published 1.0.1 (c242b92) went through its trial on 28 December 2026, on a shared server. The AppImage refused a cut-off image, a file
that is no image and another game, whose sums it wrote into the log. It did a fresh setup from the DVD copy and one from the
[turned-back CD image](#disc), started from both, and took every launcher setting. Over the published 1.0.0 it rebuilt the game in about five minutes, kept the card,
the keys and the quick saves, loaded a quick save of 1.0.0, found the progress on the card and removed the old build. With both images the first battle has
the pictures, the sound and the cycle count of 1.0.0; a card saved with the CD, read after a restart and saved again is the card of 1.0.0
byte for byte. Under Wine the Windows EXE knew both images, refused another game and began the setup; I stopped it there. The tarball, the
ZIP and the Mac app hold the same files. Not tried by me: an image of the original CD itself (a player did, see above), a real Windows PC and a Mac with a disc.

The published 0.1.3 (119379c) went through its trial on 26 December 2026, on a shared server. The AppImage refused a cut-off image and a file that is no
image. Over a data folder of 0.1.2, with a card holding the won fourth mission, a quick save and a changed key, the setup took 5 1/2 minutes, fetched no
build tools and removed the former build. Card, quick save and keys stayed byte for byte the same, F8 loaded the quick save, and the fifth mission was
offered as NEW! (16 of 16 captures as before). With the graphics card the setup's last steps said "Graphics card ready", and the game ran 3,000 frames
from power-on in a window without a fault; I looked at 36 pictures, up to the opening film. The AppImage, the tarball and the macOS ZIP hold the files
of that commit, and with the same files a fresh setup had passed before (see "Linux without build tools" below). The finished Windows EXE itself, under Wine,
accepted the real disc, refused another game and a file of zeros, and began the setup, which I stopped after 100 seconds. The DMG was only compared
with its checksum. The seven choices of the launcher profile were last tried with 0.1.2.

The published AppImage of 0.1.2 (0854e34) went through the same on 26 December 2026, on a shared server: both wrong files refused, a fresh
setup and starts with the defaults and with all seven choices in 9 1/2 minutes together. Over a data folder of 0.1.1, with a card holding the
won fourth mission, a quick save and a changed key, the setup took 8 1/4 minutes and removed the former build. Card, quick save and keys stayed
byte for byte the same, F8 loaded the quick save, and the fifth mission was offered as NEW! (16 of 16 captures as before). Loading a quick
save starts a new recording of the buttons beside it; the former one is kept as `.prev.inputs`. In that folder the setup's last steps were then
repeated with the graphics card, which said "Graphics card ready", and the game ran 3,000 frames from power-on without a fault; I looked at 16
pictures of the opening film. The files for Windows and macOS were only compared with their checksums.

The published AppImage of 0.1.1 went through the same on 25 December 2026: both wrong files refused, a fresh setup, a start with the defaults
and with all seven choices. It was also set up over a data folder in which 0.1.0 had been set up and had written a card with the won fourth
mission and a quick save. The setup built the game again in 6 1/2 minutes and removed the former build. Card, quick save and a key file with a
changed line stayed byte for byte the same; the new version loaded the quick save with F8 and offered the fifth mission as NEW! (16 of 16 captures as
before). On the graphics card it ran 1,500 frames from power-on to the title without a fault. The files for Windows and macOS were only
compared with their checksums.

The published AppImage of 0.1.0 did the same through the commands of the RecompLauncher profile: it refused a file that is no disc image,
built the game, and started it with all seven choices of the profile (display, resolution, controller layout), for 150 frames each with
the software renderer on a dummy screen. Card and keys lie where the profile says. Setup and starts together took 7 minutes. The
tarball holds the same files and starts the finished build. On that build the end of the final battle gives 10 of 10 captures identical to
the earlier runs, and the start of stage 5 matches 14 of 14 references. The files for Windows and macOS were only compared with their checksums.

**Black window at the first start.** The graphics driver has to compile the game's shaders once, for each of the four resolutions of the F1 menu. In 0.1.1
that happens behind a black window at the first start. From 0.1.2 the setup does it at its end (from Kaido Battle 2, e166743): it runs two pictures
without a window, and the driver keeps the shaders. RTX 4000 SFF on Linux, 26 December 2026, a shared server with a load of 39 to 52, every row with an
empty shader cache at its beginning:

| First start | First picture after | Compiling, for each resolution |
| --- | --- | --- |
| Without the step | 36.3, 31.3 and 41.0 s | 4.7 to 7.4 s |
| After the step, which took 20.8, 17.4 and 24.7 s | 9.8 and 9.3 s | 0.03 to 0.06 s |

"First picture" is the first one that is not black, the Genki logo. Without a usable card the setup says so and still finishes, which a full setup with the
card hidden showed. Seen only on Linux with an NVIDIA card; whether other drivers and Windows keep the shaders is not tested. The wait comes back when
the driver is updated or its cache is emptied.

**The Windows EXE and the disc.** The EXE looks at the disc image before it downloads anything. In [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3/issues/1)
this look refused every right disc, because it searched only the first 1,024 sectors. Here `SYSTEM.CNF` lies at sector 330, so the published 0.1.2 is not affected.
Its EXE, run under Wine 9 with Wine Mono on 26 December 2026, accepted the real disc, refused the disc of another game and a file of zeros, and began the setup, which I
stopped while it compiled the translator. For 0.1.3 the EXE reads the disc's directory as in Battle Gear 3 (df2c7df), so the place no longer matters, and
names the disc it found when it refuses one. The new EXE, compiled from the same source as the package does it, passed the same test, and on Windows 11 it recognised two made-up
discs and refused a third. The package build on Windows repeats that. For the setup under Wine the build tools were already in place; their download was not
tested, nor a whole setup, nor a real Windows PC with the real disc.

**Linux without build tools.** SteamOS comes without Clang, CMake and Ninja, so the setup stopped there at once. From 0.1.3 it fetches a locked set of packages when the
system lacks them (`tools/linux_tools.py`, from my [Initial D](https://github.com/PipeKnight/initial-d-special-stage) port, c631619). Tested on Linux on 26 December 2026
from the package's own files, with only the programs of a published SteamOS package list in reach, no internet and the graphics card hidden, in a data folder named
`Games (SD card) & Wangan's [2]`:

* The whole setup took 457 seconds: 72 units, 55 vector programs ready, no header of the test computer among 27,267, at most 1.3 GB of memory for all processes and
  350 MB for one compiler. The tools took at most 1.9 GB while they were unpacked and 1.5 GB after. The packages came from a copy; Initial D tried the real download.
* Such a folder needs both the tool file, which puts the tools into `~/.local/share/game-build-tools` when the path has characters such as `[`, and
  [any-folder.patch](../patches/any-folder.patch) (Initial D, 09b598f), which protects the paths in the runtime's own build steps.
* Without the packages and without internet the setup says so, and that it goes on where it stopped. A `.chd` file is refused with a hint to convert it, also in a window.
* The same setup with this server's own tools fetched nothing (976 seconds, the server was busier). Both builds, and the published 0.1.2, give the same 60 of 60 captures over
  9,000 frames from power-on into the first battle.
* The runtime's 13 small build steps, run alone in a folder with that name with the server's own CMake 3.28: all fail without any-folder.patch and all pass with it.
  WRC 3 found that a `#` in the path still stops a build with CMake 3.28.
* The build made with the fetched tools ran 3,000 frames in a window on an RTX 4000 SFF. I looked at the pictures: the Genki logo, the caution screen and the
  memory card question, where it waited because nobody pressed a button.

Not tested: a real SteamOS, its Gaming Mode, a Radeon card, a read-only system, and the whole download with this game.

**Ending the setup early.** In WRC 3 the unseen game of the setup went on until its last frame when something without a terminal, as a launcher may be,
ended only the first process. For 0.1.3 `tools/together.py` from my [WRC 3](https://github.com/PipeKnight/wrc-3) port ties the compiler, the unseen game and
the graphics card step to the setup: a small watcher on Linux and macOS, a job object on Windows. A test kills a made-up setup and waits until everything
it started is gone; it passes on Linux. Complete setups on Linux run with it as before; no real Windows PC or Mac has tried it. A launcher that ends only
the Windows EXE still leaves the setup below it running.

**Started by RecompLauncher on Windows** (for 1.0.0). RecompLauncher does not hide the console of a game it starts, and the EXE is a console program, so an empty console window
stood beside the game for as long as it ran. With `--direct` and a console that nobody else uses, the EXE now lets go of it and passes messages and exit code on. The setup, a
double-click and a start from a terminal keep their console. Checked on Windows 11 with made-up programs in place of the launcher, Python and the game: the old EXE shows the
window the whole time, the new one for about 0.1 seconds.

The new EXE also did the first whole Windows setup with the real disc, under Wine on Linux on 26 December 2026: 72 units and 55 vector programs in 665 seconds, with the build
tools already in place. It then ran the game for 1,500 frames with the software renderer; I looked at the pictures, from the Genki logo to the memory card question. On Linux the
package's start command with the profile's arguments ran 3,000 frames in a window on an RTX 4000 SFF. In 468 looks at the list of windows there was only the game's. Not tested:
RecompLauncher itself, the game on a real Windows PC, and the start on a Mac.

**The game did not start on Windows: "[WinError 50] The request is not supported"** (after 1.0.1). RecompLauncher starts the finished game with `--direct`. The EXE
then closes its own empty console, but the number of that console's input stayed behind and went on to Python, which copies the input for every program whose output it
redirects. A player reported it for two of my other ports. Now the EXE hands on an empty input, and every start in the tools names one as well. The fix comes
from my Kaido Battle 2 port. On Windows 11, without game data, `tests/windows_launcher.py` and `tests/test_stale_input.py` fail with the old program and tools and pass now.
On that computer the old program failed when its own input was unusable (error 6). RecompLauncher itself was not run.

**Full screen on X11 without a window manager** (after 1.0.1; [fullscreen-guard.patch](../patches/fullscreen-guard.patch) from my Enthusia port).
On a bare X server SDL reports the size of the display while the window keeps its own, so the published 1.0.1 shows only a part of the
picture there. On a 1600x1200 screen its window stayed at 960x720; with the patch it is 1600x1200 and the picture is whole. Under
openbox both fill the screen. New in 1.0.2.

**A crash when the X server goes away** (29 December 2026, not fixed). If the X server is killed while the game runs, the X library ends the program at once, and the threads
that still run reach for memory that is gone: the log shows a crash in the sound or the vector thread. The published 1.0.1 does the same, at the same place. Closing the
game normally ends cleanly, in full screen, in a window and without a sound driver.

**A computer without a usable graphics card** (for 1.0.0; [no-software-card.patch](../patches/no-software-card.patch) from my Enthusia port, 1cda224, with the correction for Macs
in e49ca32 and one of my own, below). Where a graphics chip has neither Direct3D 12 nor Vulkan, Windows offers only Microsoft's Basic Render Driver, a graphics card that a program only plays. A player of
Enthusia had such a computer, and the runner crashed inside that driver at the start. The crash was not reproduced. This game has the same code, so it now passes over such a
driver too: its own software renderer draws, and a note over the picture names the cause for 12 seconds. The setup says it as well.

- Checked on Linux in a window: no driver at all, a software driver (lavapipe), the same asked for by name, and with a virtual controller plugged in. Each start ran 1,000 frames to its
  end with the note, and the 10 captures are the same as with the software renderer chosen. `PS2_GPU_SOFTWARE_ADAPTER=1` still takes the software driver, for tests.
- A real card (RTX 4000 SFF, Vulkan) is used as before: 16 captures of the first battle are the same as without the patch, and no note appears.
- In the form from Enthusia the note never went away: its last moment was not counted, so it was put up again without end. A picture every 2 seconds showed it for 48 seconds. Corrected
  here, it is gone after its 12 seconds, also when a controller's message or the F1 menu (open for 14 seconds) comes in between.
- The package check now also starts the runner without choosing an API, as a player does. That passed here from the package's files on Linux without a driver, before the note was corrected.
- The setup step that prepares the graphics card could not work on a Mac, because it asked for a Metal window without a screen. It no longer does.
- Not checked: such a computer, Windows and a Mac with this version.

**It is too slow to play like that.** In the first battle the whole program needs about 300 million processor cycles for a picture with the software renderer (E-cores of an
i5-13500, 300 pictures). Two cores at 1.7 GHz have 3,400 million a second: at best 11 pictures a second instead of 60. This is counted in cycles, not measured on such a computer.

**A setup that goes on** (for 1.0.0). The setup prepares the vector programs with a run of the game. If that failed, the setup stopped, although the game was built. Now it says so and
finishes. Without any prepared program and without a compiler the first battle ran 200 frames from a saved state to its end, only slower.

**A line for each slow second** (for 1.0.0; [slow-seconds.patch](../patches/slow-seconds.patch) from my Enthusia port, 72d2637, in the form of my Kaido Battle 2 port). It names the load of the
processor and the waits for values from the graphics card, at most 600 times.

## Keyboard

New default keys for 1.0.0, [driving-keys.patch](../patches/driving-keys.patch) from my WRC: Rally Evolved port (e4bf165) with a table for this game. The game's own page BUTTON CONFIG names Circle for "back",
Cross for the accelerator, Triangle for the view, Square for the brake, R1 and L1 for the gears. Each button was held for 40 frames in the first battle:

| Button | Effect in the first battle |
| --- | --- |
| Cross, Square, Triangle | accelerates, brakes, changes the view |
| Circle | nothing while the car moves, reverse gear when it stands |
| Start | pause menu; Start again goes on |
| Start with Triangle | the same, but the view changes when the pause ends. So Escape is Start alone |
| L1, R1 | nothing with the automatic gearbox |
| L2, R2, L3, R3, Select, D-pad up and down, right stick up and down, left stick up | nothing |

The right stick is no pedal here, so the arrow keys up and down stay for the menus: on Cross they would choose something in every menu. With the key file of an older version, real key presses in a window gave:
W faster, S slower, C another view, Escape the pause menu, the down arrow the next line, Escape on with the same view, W with A faster and to the left. The controller test has 18 more checks for this and for the hint.

**The hint "F1: menu and quit"** ([start-hint.patch](../patches/start-hint.patch), from the same port, 19a9c44) stands for five seconds at the top of the first black pictures and the Genki logo and covers no text.

## Pedal pressure

The game reads how hard Cross and Square are pressed. Each run held one pressure from the same moment: Cross for 88 frames in the first
battle, starting at 90 km/h, Square for 116 frames in stage 4, starting at 318 km/h. Speed at the end:

| Cross | 10 | 20 | 30 | 40 | 48 | 56 | 60 to 255 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| km/h | 75 | 76 | 81 | 91 | 100 | 112 | 117 |

| Square | 0 to 4 | 8 | 20 | 40 | 80 | 100 | 120 | 128 to 255 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| km/h | 299 | 273 | 257 | 248 | 223 | 209 | 173 | 162 |

So the throttle is full at 60 and the brake at about 128 of 255. The setup spreads the analog triggers over 20 to 60 and 8 to 128
(`PS2_PAD_PEDAL_RANGE`). The runtime's controller test passes with it for the classic and the racing trigger layout. In the wheel layout 6 of
22 checks fail with it, because they compare with the fixed values of the full range; half travel gives 39 and 66, as it should, and
releasing and unplugging the pedals still work. Without the range all 22 pass. No real controller or wheel has been tried.

**Controllers without a known layout** (for 1.0.0; [pad-layout.patch](../patches/pad-layout.patch) from my Initial D port, c4c85e4, with one line of context changed). SDL has
no button layout for some controllers, for example 8BitDo pads in their D-input mode, and the runner ignored them. Such a pad now gets the usual layout for its shape and
joins at its first button. The runtime's controller test uses SDL's virtual pads and passes: 155 checks with the classic layout, 157 with the racing triggers, 22 for a wheel.
In the game itself, a virtual pad of that shape (6 axes, 24 buttons, a hat) showed both messages on the picture, and its Start and Cross led from the title through the menus to the choice of the car maker. No real pad
was tried, and the places of the buttons can differ on a model. The same build gives the same 60 of 60 captures as 0.1.3 over 9,000 frames from power-on into the first battle.

**The community's list of layouts** (for 1.0.0; [pad-list.patch](../patches/pad-list.patch) from my Initial D port, 0d75bd1, corrected in my Bomberman Kart port, eb7936a). A pad that SDL has no layout for is looked up in
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) first; the usual layout by shape is for those that are not there. A pad that already works keeps its layout.
The test tries all 71 entries of 8BitDo for Windows on virtual pads, each button, stick and trigger alone, and one model twice at the same time: 154 checks passed.
In the first form only the first of several pads of one model joined when they were connected together; one of the 154 checks fails without the correction. In the game, two
such pads connected in the same frame are now in ports 1 and 2; before, only port 1 was filled. The first battle gives the same 58 of 58 captures as before. All with virtual
controllers; no real one was tried.

**A controller that gets lost and comes back** (for 1.0.0; [pad-ports.patch](../patches/pad-ports.patch) from my Rumble Racing port, a50c700). It gets its old port again, and
messages on the picture say that it is gone or back. The runtime's controller test passes with 180, 182 and 22 checks (classic, racing triggers, wheel). The patch also shows
the game an empty port for 30 frames, so that it can pause. **This game does not pause**, not in 30 empty frames and not in 300: in the first battle the clock runs on and the
car rolls to a stop. Afterwards the game takes about 78 frames to set the controller up again. With a controller back after 60 frames and Cross held at once, the car picks up
speed about 0.7 seconds later than without the empty port. So I added the switch `PS2_PAD_EMPTY`, and this game leaves the empty moment out. The race is then the same as before
the patch in 58 of 58 captures. After a return Start opens the pause menu and Continue goes on. All with virtual controllers; no real one was tried.

**The picture format.** The game has no option of its own for 16:9. The next version brings one in F1, see above. Game Option lists sound output, two volumes, vibration, view, transmission, quick select, loading, saving,
buttons, default and exit.

## Speed

Version 0.1.1 (program built from 4d345d1), measured on 25 December 2026 on the E-cores of a Core i5-13500 (3.5 GHz) with nothing else running,
Vulkan on an RTX 4000 SFF Ada, AVX2. The scene is the first battle of stage 4 at about 300 km/h with two rivals and traffic, 899 pictures a run,
drawing uncapped. The picture goes to a window through WebGPU, as for a player, but the window is only 64x48 (see below for the reason).

| Cores | Scale | Average fps | 5% low fps | 1% low fps | Worst picture | Pictures over 16.7 ms |
|---|---|---|---|---|---|---|
| 2 | 1x | 156.5 | 105.3 | 92.4 | 11.95 ms | 0 |
| 2 | 2x | 142.1 | 87.5 | 76.9 | 15.55 ms | 0 |
| 2 | 3x | 134.3 | 83.3 | 71.7 | 15.19 ms | 0 |
| 2 | 4x | 129.6 | 82.4 | 72.6 | 15.24 ms | 0 |
| 4 | 1x | 224.3 | 199.5 | 193.2 | 5.39 ms | 0 |
| 4 | 2x | 222.6 | 198.2 | 191.9 | 5.46 ms | 0 |
| 4 | 3x | 213.0 | 139.5 | 110.4 | 10.12 ms | 0 |
| 4 | 4x | 209.8 | 130.6 | 108.5 | 10.09 ms | 0 |
| 8 | 1x | 228.4 | 203.9 | 198.1 | 5.30 ms | 0 |
| 8 | 2x | 228.0 | 203.9 | 197.7 | 5.30 ms | 0 |
| 8 | 3x | 226.3 | 201.8 | 195.7 | 5.34 ms | 0 |
| 8 | 4x | 225.0 | 201.1 | 195.4 | 5.36 ms | 0 |

So two such cores hold 60 pictures/s up to 4x. The card's own time per picture was 1.67 ms at 1x (at 1560 MHz), 1.91 ms at 2x (1856 MHz), 2.30 ms at
3x and 2.85 ms at 4x (both near 2250 MHz), each step timed on its own; the clocks differ, so these four do not compare exactly. This card is far
faster than a weak PC's, and one scene is not the whole game.

### Version 0.1.0, without a window

`python3 -B tools/perf.py`, on a quiet computer, times 1,200 frames of the first battle of stage 4 (`--scenes start` adds the start of the first battle): two rivals and
traffic at about 300 km/h, Vulkan, 1x and 2x, on all allowed cores and on two. It prints average, 1% low and worst frame and
writes `local/perf/results.json`. It needs the state `fourth-mid` (see ACCEPTANCE.md) and about three minutes.

Version 0.1.0 as published, measured on 25 December 2026 on the E-cores of a Core i5-13500 (3.5 GHz) with nothing else running. Vulkan on an
RTX 4000 SFF Ada, AVX2, 1,194 frames of each scene, drawing uncapped. The budget is 16.7 ms.

| Cores | Scale | Scene | Average fps | 1% low fps | Worst frame | Frames over budget |
|---|---|---|---|---|---|---|
| 2 | 1x | busy | 139.1 | 80.7 | 14.15 ms | 0 |
| 2 | 1x | start | 123.9 | 74.5 | 15.04 ms | 0 |
| 4 | 1x | busy | 196.0 | 137.3 | 8.17 ms | 0 |
| 4 | 1x | start | 177.7 | 122.1 | 9.10 ms | 0 |
| 8 | 1x | busy | 211.4 | 174.0 | 6.18 ms | 0 |
| 8 | 1x | start | 194.8 | 166.7 | 7.03 ms | 0 |
| 2 | 2x | busy | 116.9 | 71.8 | 17.65 ms | 1 |
| 2 | 2x | start | 106.3 | 68.2 | 15.94 ms | 0 |
| 4 | 2x | busy | 133.7 | 96.4 | 10.73 ms | 0 |
| 4 | 2x | start | 123.9 | 81.5 | 17.31 ms | 1 |
| 8 | 2x | busy | 156.0 | 122.6 | 11.85 ms | 0 |
| 8 | 2x | start | 146.5 | 116.7 | 14.04 ms | 0 |

A second round on two and four cores at 1x gave averages within 2 % and 1% lows within 5 %. Two such cores are enough for full speed at 1x.
The script draws to SDL's dummy window, so the picture's way to a real window is left out, and with it the mixing of the two fields on the
card. The card is far faster than a weak PC's, so this says nothing about slow graphics hardware.

### What the picture patches for 0.1.1 cost

`field-motion`, `field-motion-text` and `field-motion-both` together, 0.1.0 against the build of 4d345d1 with `PS2_FIELD_MOTION=2`: the busy
battle, picture shown through WebGPU, on a computer with other work. The card's own time per picture in ms, each step timed on its own
(`PS2_GPU_PROFILE`), one run each; drawing the polygons took both builds equally long, so the card ran at the same clock:

| Scale | 0.1.0 | New | Difference | Display step 0.1.0 / new |
|---|---|---|---|---|
| 1x | 1.69 | 1.71 | +0.01 (1 %) | 0.007 / 0.022 |
| 2x | 2.25 | 2.30 | +0.06 (3 %) | 0.019 / 0.075 |
| 4x | 2.76 | 2.97 | +0.21 (8 %) | 0.091 / 0.321 |

The picture rate does not change measurably: three alternating runs each gave 120 to 141 pictures/s with 0.1.0 and 127 to 131 with the new
build at 4x. A slow graphics card at 4x may notice the 8 %; none was tried.

On the quiet computer the build of 0.1.1 was also timed with the motion rule on and off, each twice. At 4x and nearly the same clock
(2164 to 2250 MHz) that was 2.85 against 2.62 ms both times, +0.23 ms (9 %); at 3x 2.30 against 2.16 ms, +0.14 ms (6 %).

How to measure: not in a large window under Xvfb. Copying a 1920x1080 picture to it takes about 190 ms, and the idle card then drops to
210 MHz; a first attempt gave 19 % at 4x that way. The window has to be tiny (start at 320x240, the smallest size the program takes, and shrink
it to 64x48 from outside). The final draw to a large window is therefore not in the table.

### The slow 22nd frame after loading a state (shared backend, open)

On 24 December 2026, with other work on the computer, one frame stood out in every run on 8 cores: 31522, the 22nd after the state is loaded.
On the quiet computer the 22nd frame still takes 2 to 4 ms longer than its neighbours in three of four runs on 8 cores, but at most 9.62 ms, so
it stays within the budget. In the busy battle at 1x it does not stand out any more. The neighbours on 24 December, in ms:

| Run | Frame 31521 | Frame 31522 | of it waiting for the window thread | Processor time 31521 / 31522 | Frame 31523 |
|---|---|---|---|---|---|
| 1x | 8.19 | **16.98** | 8.71 | 22.5 / 32.2 | 8.00 |
| 1x, unmeasured run before it | 8.28 | **17.06** | 8.96 | 22.1 / 31.9 | 8.10 |
| 2x | 11.70 | **19.78** | 11.88 | 25.3 / 35.1 | 11.45 |

* The game draws the same amount as in the frames around it (about 18,200 shapes), and no sound wait, compiling or interpreting occurs.
* At 2x a smaller wait of 7 to 8 ms (13 to 15 ms per frame) follows at 256, 512, 768 and 1024 frames after loading. At 1x those frames take only about 3 ms longer.
* Bomberman Kart's worst frame at 2x on 8 cores is also its 22nd after loading (5212 after 5190: 18.98 ms, 10.68 of it waiting).
  So it follows the start of the run and not the scene.
* On two cores other frames wait too, so it does not stand out here. In Bomberman Kart it does at 1x (19.26 ms).
* Measured without a real screen (SDL's dummy driver) and without a frame limit. Whether a player sees it is not known.
* Not done: finding out what the window or submit thread does then. A start: log the submit and present threads around
  frames 20 to 24 and at every 256th frame, and look for a buffer that is filled for the first time or swept.

The figures come from the columns `wall_ms`, `cpu_ms`, `wait_window_ms` and `shapes` of `PS2_FRAME_LOG`, which
`tools/perf.py` leaves in `local/perf/*/frames.txt`.

### What the graphics card spends its time on

Measured on 26 December 2026 with 0.1.4-dev on an RTX 4000 SFF Ada, every command of the renderer timed (`PS2_GPU_PROFILE`), four runs at each scale through the first part of
the stage 4 battle, 2,700 to 4,800 pictures a run. The method and the scripts come from my Rumble Racing port, where a player with a Radeon handheld found the game slow.

| Share of the card's time | 1x | 2x |
| --- | --- | --- |
| Drawing | 64 to 65% | 68 to 71% |
| Uploads | 20 to 21% | 17 to 20% |
| Colour tables | 13 to 14% | 10 to 11% |
| Largest single drawing command (median, of about 32) | 13 to 14% | 16 to 20% |

So no single command dominates here, and a third of the time at 1x is not drawing at all but the many small uploads (98 and 126 in the two pictures below).

**Split tiles (`PS2_GPU_STRIPS=2`)** change no picture: two pictures replayed at 1x and 2x leave the same graphics memory with and without them, and all captures of the race are
the same (10 at 1x, 9 to 11 at 2x). **Whether they are faster is not decided.** Milliseconds for the drawing alone, 20 replays, best of 3, two runs each:

| Picture | 1x off | 1x split | 2x off | 2x split |
| --- | --- | --- | --- | --- |
| `fourth-mid` + 400 | 0.61, 0.66 | 0.61, 0.69 | 1.45, 0.87 | 1.00, 0.93 |
| `pre-fourth` + 600 | 0.74, 0.71 | 0.69, 0.68 | 1.19, 1.24 | 1.25, 1.00 |

At 1x the difference is as small as that between two equal runs. At 2x the two methods disagree: over the race, drawing took about 15% more time with split tiles, measured against the
uploads of the same pictures, and the replays show nothing of the kind. Other programs shared the card. The default stays: split tiles on Intel only. A Radeon was not tested.

## Time Attack

One complete lap of the C1 inner loop, start time 23:25, RX-7 FC3S: **5'06"890, rank 1**, against the built-in 7'00"000. The game shows
a record password. The lap was driven in two parts joined at a saved state. Replaying the joined pad input from the start
line (`tests/inputs/c1-lap.txt`) gives the same time and 85 of 85 identical captures up to the finish. The road of the half that no
rival had driven comes from the road geometry in guest memory.

The result screen ignores Cross. Triangle opens RESULT MENU (RETRY, REPLAY, SAVE REPLAY DATA, EXIT). An earlier version of this
file reported a saved-state fault here: that was wrong. The run that made the state had not left the screen either, and the same
state (`lap-win`, frame 22800) reacts normally to Triangle.

**The card keeps the record.** EXIT leads to the Time Attack menu, which has SAVE DATA. After that save and a cold boot with the
card, RECORDS lists AAA 5'06"890, 23:25, FC3S first for this course, with the same password, above the two built-in times.

## Mission mode

Open from the start. Series 1 (Asakura Akio in the S30 Z against Akikawa Reina): story text, garage dialogue, then a battle on the
Rainbow Bridge with the goal of emptying her gauge in time. With Cross held the car reaches 220 km/h in a capture and answers
to two steering inputs. It then runs along the wall.

With the pilot the first mission is won: Reina's gauge runs empty with 26 seconds left, MISSION CLEAR!, about 69% of the player's
gauge left. Two attempts in the same round won, five before them failed. Replaying the pad input alone
(`tests/inputs/mission1-win.txt`) gives 36 of 36 identical captures. After EXIT the story continues with a dialogue.

**The card keeps the mission.** Before the win SELECT MISSION offers only series 1, marked NEW!. After the win, a save, and a cold
boot with that card, series 1 has no mark and series 2 is offered as NEW!. So the game keeps mission progress, while no
screen I opened shows stage wins of an unfinished scenario.

**The second mission is won too.** Akio against Shima Tatsuya and Hiramoto, 99 seconds from the Fukagawa line to the Bayshore line; whoever
leads when the time ends wins. One of six drives won, with 2.5% of the gauge left. `tests/inputs/mission2-win.txt`, from the state
`m2-pre`, leads to MISSION CLEAR! again: 20 of 20 captures up to the end of the drive are the same, and 46 of 46 fully drawn and with
skipped drawing. With the car standing still the mission fails after 50 seconds, when the gauge is empty.

After a save and a cold boot with that card series 3 is offered as NEW!.

**The third mission is won as well.** Akio against Shima Tatsuya and Masaki on the C1, 6 km; the goal is to exceed 300 km/h on the Akasaka
straight at the end. The speedometer at the finish seems to decide: 300 won, 299 in a drive with the same measured top speed was MISSION FAILURE!. It took a
driver that follows the opponents' line and about 230 short drives of the last two bends and the straight. `tests/inputs/mission3-win.txt`,
from the state `m3-pre`, leads to the win in one go; 45 of 45 captures are the same fully drawn and with skipped drawing. The card keeps it:
after a save and a cold boot series 4 is offered as NEW!.

**The fourth mission is won.** Shima in the Blackbird against Yamanaka, 4.4 km on the C1; the goal is to be first through the Shiodome S-curve.
Four drives of the whole way lost, the closest by 20 m. Of 24 drives of the last kilometre two show MISSION CLEAR!; the recordings of at least
seven more that were ahead end before the result. `tests/inputs/mission4-win.txt`, from the state `m4-pre`, leads to the win in one go, 41 of
41 captures the same fully drawn and with skipped drawing. After a save and a cold boot series 5 is offered as NEW!: Akio against Shima and
Aizawa, whose gauge must run empty in time. Its story runs up to the battle, which is not driven yet.

**The game's own replay** of the second mission runs through the whole race with changing cameras and returns to the result menu. I looked at
one picture every 200 frames.

## Memory card

The game formats the blank card, saves, and reports success. After a cold boot with only that card it says that the
data was loaded and skips the format question. Saving again right after that load, over the existing save, gives the
same five files byte for byte (`tools/card.py`).

The save differs from one made without playing in six data bytes of the scenario file (`0x6F0`) and one of the time
attack file, plus their checksums. The six bytes return after the reload and appear in memory only after a session has ended.

I saved again after a session with stages 1 and 2 won and stage 3 lost, restarted from that card and opened AC Scenario Records,
the first page of Time Attack Records, Game Option and the Replay Theater menu. **None of them shows a stage win.** The
scenario starts again at the car selection. The card does change with the wins: a counter at `0x6F4` went from 4461 to 8693,
about 70 seconds of frames for the extra stage, and a byte in the time attack file (`0x4B4`) went from 2 to 3, the stage
reached. I have not confirmed what either value means.

**A finished scenario is kept.** Saved after the staff roll and started from power-on with only that card, the game lists the run first in
AC Scenario Records (13'58"466, 23:45, FC3S) and shows CHARACTER'S CAR as a seventh entry in the car selection, with Akio's S30 Z in it.
With a card from before the win and the same buttons the list ends after six. So the card keeps finished runs only, as in an arcade.

**Writing the card in parts** (for 1.0.0; the changed [card patch](../patches/ps2-native-recomp-z-card-write.patch) of my WRC: Rally Evolved port, fb5f1d4). After a save the
runner copied the whole card for its writer in one frame, which could cost a small hitch on a weak computer. Now it copies 32 parts over quiet frames. I replayed the save
after the fourth mission with the published 0.1.3 and with the new build: 48 of 48 captures and the two card files are the same. From power-on with the card of the new
build, 16 of 16 captures match the earlier run that led into the fifth mission. Rally Evolved's test of the card writer (interrupted copies, a blocked writer, a retry, a
save at the end of the program) passes here too. I did not measure the hitch itself.

## Sound of the winning battle

85.0 s at 48 kHz, software renderer. No jump between two samples above 20,000 (largest 10,468). 1,005 samples sit at
full scale, so there is some clipping. The only digital silences are 1.65 s and 2.87 s long, at 74.7 s and 82.1 s, when
the battle is over. The graphics card run gives the same samples. **Nobody has listened to it yet.**

## Graphics card against software renderer

Same state (`pre-battle`), same input, 34 captures through battle and result screen, RTX 4000 SFF on Vulkan. No capture
is bit-identical. In the worst one 0.05% of the pixels differ, visible as thin vertical slivers in the digits of the
result screen. In the median capture 0.003% of the pixels differ by more than 8 levels.

The same check on Route 11 (the whole stage 3 win from `pre-third`, 35 captures): again none is bit-identical, at most 0.06% of
the pixels differ, and in the median capture 0.003% differ by more than 8 levels. In the three pictures I looked at most
closely, the densest differences are single pixel columns in overlay text and signs. In the worst driving picture 120 pixels
differ by more than 8 levels. Both runs show the same battle and result.

One frame each of other scenes, 24 December 2026, `tools/run.py` with and without `--gpu`, compared with `tools/compare.py pictures`:

| Scene | From, input, frame | Pixels that differ |
|---|---|---|
| Stage 4 battle at 319 km/h | `fourth-mid`, `stage4-win.txt`, 31800 | 0.05% |
| C1 lap | `time-mid` (`c1-lap.txt` up to 15900), 16200 | 0.02% |
| Main menu | cold boot, `--card mission-save`, 1000/1300 start, 1440 | 0.02% |
| Memory card dialog | cold boot, 1000/1300 start, 1500 | none |

In the lap and the battle these are single pixels in the outlines of letters and faces. The software picture is the reference
here, not a real console.

## Not seen or not tested

* The ending movie, missions after the fourth (the fifth starts, six drives lost), saved replays.
* Sound by ear, movie sync, frame rate and pacing. The test computer is shared, so run times outside the measurement above prove nothing.
* A window, Windows or macOS builds, a live controller, analog pressure, wheels.
* i.LINK Battle mode. The patch answers like a console with no cable. The driver still prints `sce1394SbEui64(): failed -1`.
* A comparison with a console or PCSX2. "Readable" is my reading of the captures, not a match against a reference.

## What carries over from Tokyo Xtreme Racer Zero

* Shared: the general runtime patches (through the Tourist Trophy stack in `patches/order.txt`), content-based disc
  recognition and the `CDDATA.LOC`/`CDDATA.000` archive layout.
* Not needed so far: `txrz-hud.patch`. It matches Zero's own counter textures, and the digits here are complete with `field-lines`.
* Left out for now, optional: wide race camera, texture filtering, achievements.
* The keyboard has [keys for this game](#keyboard) since 1.0.0. Up to 0.1.3 the brake was on B and Triangle on Z, as in the other PipeKnight ports.

## Reproduce

    tools/port.sh game.iso --no-explore
    python3 tools/run.py card-prompt --frames 720 --every 120 --live --save 700

Continue with `--from`. The full input route is in [ACCEPTANCE.md](ACCEPTANCE.md).

## Next step

Listen to the recorded battle. Playing through the remaining missions and courses is not planned.
