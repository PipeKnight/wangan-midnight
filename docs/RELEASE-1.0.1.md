**The original disc is accepted now.** Versions 0.1.0 to 1.0.0 refused it and accepted only copies that somebody had turned into a DVD image. If the setup told you that your disc is "another version of the game, or its program was changed", it was wrong, and I'm sorry. Thank you to the player who checked the image and told me!

### What it is

Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this version with programs that press the buttons, on Linux and without a screen. **I have not tested it by hand.**

### New since 1.0.0

- **Discs:** the setup accepts the original CD, as `.bin` or converted to `.iso`, and still accepts the DVD copies. The game now also hears from the drive that a CD is in it, as it did on the console.
- **Quick saves** made with a DVD copy do not work with the original CD, because the files lie elsewhere on it. The CD's quick saves are therefore kept in their own folder. The memory card works with both.
- **A refused disc is described in the log:** its checksums, name and date. If the setup refuses your disc, please send me that log.

Nothing else has changed. The new things in [1.0.0](https://github.com/PipeKnight/wangan-midnight/releases/tag/v1.0.0) are part of this version too.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-Linux-x64.tar.gz) and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-macOS-arm64.dmg) and copy WanganMidnight to Applications. The [ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.1/WanganMidnight-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.1/README.md#download-and-play). Setup compiles the game on your computer and prepares the first battle. That took about 10 minutes in my tests and can take longer on a slow computer. Keep the disc image available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate | W or Space | Cross |
| Brake | S | Square |
| Steer | A and D, or the left and right arrow keys | left stick or D-pad |
| Gear down, gear up | Q, E | L1, R1 |
| Reverse, when the car stands still | B | Circle |
| Change the view | C | Triangle |
| Pause | Escape | Start |
| Move through the menus, choose, back | arrow keys, Enter, C or Backspace | D-pad, Cross, Triangle |
| Quick menu | F1 | Select and Start together |

The gears are automatic unless you choose otherwise in the game. The quick menu holds quick saves, picture, resolution, keys and quit. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake. A wheel layout is available with `--controls wheel`; I have not tried it in this game.

### What I tested

- **The original disc:** I don't have it. I made an image like it from my copy: the size and form of the CD, the two changed places in the program put back, and the files in other places. It sets up from that `.bin`. The first battle has the same pictures and the same sound as before, and the memory card is the same byte for byte after saving, restarting and loading.
- **The keys:** pressed one after the other in a window during the first battle, starting with the key file of an older version.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a battle and put back.
- **A computer without a graphics card:** started on Linux. The note appears and goes away after 12 seconds.
- **Picture:** from power-on into the first battle the game draws the same 60 test pictures as 0.1.3. A stretch of that battle on an NVIDIA card is unchanged too.
- **Windows:** a slightly earlier build did the whole setup from my disc under Wine on Linux and started the game.
- **Story:** the first scenario from name entry through stages 1 to 7 and both battles of the final stage, each won, up to the end of the staff roll. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first four missions, each won and kept by the memory card after a restart. The fifth starts.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.
- **Memory card:** format, save, restart, load and overwrite.

The packages for all three systems are built and checked on GitHub's machines without game data. The story, the missions and the lap were driven with earlier builds of this port, not with these packages.

### Known limits

- **Not tested with an image of the original CD itself**, only with the one I made.
- Not tested by hand: the picture in motion on a real screen, sound and films, real controllers and wheels.
- Not tested with a disc: a real Windows PC and a Mac. The Windows EXE ran on Linux under Wine. Starting the game through RecompLauncher itself is untested too.
- **A real SteamOS, its Gaming Mode, and AMD and Intel graphics are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Not seen: the ending movie, missions after the fourth, courses other than the C1 in Time Attack, saved replays.
- Digits that change all the time, such as the last ones of a running lap time, show only half their lines while they run, and now and then parts of the number before. Some numbers on the dials can miss a line where the road moves behind them.
- New lettering over a moving picture needs just under a second to become complete. Enlarged pictures show a few faint specks along moving edges.
- I have not tried a slow graphics card. Try 1x in the F1 menu if the game is slow.
- i.LINK battles between two consoles do not work. The game behaves as if no cable were connected.
- The game keeps the progress of a scenario only when it is finished; that is how I read its memory card. Use a quick save (F1) to stop in the middle of the story.
- A place or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/wangan-midnight/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.1/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.1/docs/ACCEPTANCE.md)
