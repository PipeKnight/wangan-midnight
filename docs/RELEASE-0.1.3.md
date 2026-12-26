The setup of my independent port of Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2 now works on Linux systems that come without build tools. SteamOS seems to be one, but I could not try a real one. If 0.1.2 already works for you, you do not need this version. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions and patched discs are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this build with programs that press the buttons, on Linux and without a screen. **Nobody has played it by hand yet.**

### New since 0.1.2

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. Systems that have the tools use their own, as before.
- **Folder names:** on Linux the setup now works in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with the error, on KDE too, and the disc can be chosen in a KDE window.
- **Little memory:** the setup compiles fewer files at the same time when little memory is free.
- **Ending the setup early**, for example from a launcher, now also ends the parts it started. Before, the game could go on preparing itself unseen for minutes. On Windows this does not help yet if only the EXE itself is ended.
- **Disc images in other forms**, such as `.chd` or `.cso`, get a message that says what to do. On Windows, the message about a wrong disc now names the disc it found.

The game itself and its picture have not changed.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced. I tried that on Linux with the update from 0.1.1 to 0.1.2.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-Linux-x64.tar.gz) and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-macOS-arm64.dmg) and copy WanganMidnight to Applications. The [ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.3/WanganMidnight-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.3/README.md#download-and-play). Setup compiles the game on your computer and prepares the first battle. That took about 10 minutes in my tests and can take longer on a slow computer. Keep the disc image available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate, confirm | Space | Cross |
| Brake | B | Square |
| Steer | A and D, or the arrow keys | left stick or D-pad |
| Back | Z | Triangle |
| Start | Escape | Start |
| Quick menu | F1 | Select and Start together |

The quick menu holds quick saves, picture, resolution and keys. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake. A wheel layout is available with `--controls wheel`; I have not tried it in this game.

### What I tested

- **The setup without build tools**, with only the programs of a published SteamOS package list in reach and in a folder named `Games (SD card) & Wangan's [2]`: the whole setup, then a start in a window on an NVIDIA card. The pictures up to the memory card question look right. The build tools came from a copy; I tried their real download with another port of mine.
- **A system with its own tools:** nothing was downloaded. From power-on into the first battle the game drew the same pictures as 0.1.2, with either set of tools.
- **Picture:** window pictures of two battles and a Time Attack lap, on a graphics card under Linux: cars and plates are there once and the lettering is complete. This was seen with 0.1.1.
- **Story:** the first scenario from name entry through stages 1 to 7 and both battles of the final stage, each won, up to the end of the staff roll. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first four missions, each won and kept by the memory card after a restart. The fifth starts.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.
- **Memory card:** format, save, restart, load and overwrite.

The packages for all three systems are built and checked on GitHub's machines without game data. The story, the missions and the lap were driven with earlier builds of this port, not with these packages.

### Known limits

- Not tested by hand: the picture in motion on a real screen, sound and films, real controllers and wheels.
- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Not tested with a disc: a real Windows PC and a Mac. The Windows EXE of 0.1.2 accepted my disc under Wine on Linux and began the setup, which I stopped after 100 seconds. The changed check passed the same test. Starting the game through RecompLauncher is untested too.
- Not seen: the ending movie, missions after the fourth, courses other than the C1 in Time Attack, saved replays.
- Digits that change all the time, such as the last ones of a running lap time, show only half their lines while they run, and now and then parts of the number before. Some numbers on the dials can miss a line where the road moves behind them.
- New lettering over a moving picture needs just under a second to become complete. Enlarged pictures show a few faint specks along moving edges.
- The clearer picture takes a little more work on the graphics card, about 8 % at 4x and less below. I have not tried a slow graphics card. Try 1x if the game is slow.
- i.LINK battles between two consoles do not work. The game behaves as if no cable were connected.
- The game keeps the progress of a scenario only when it is finished; that is how I read its memory card. Use a quick save (F1) to stop in the middle of the story.
- A place or mode I have not played can stutter on first use while something new is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/wangan-midnight/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.3/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.3/docs/ACCEPTANCE.md)
