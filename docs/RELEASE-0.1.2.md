This version of my independent port of Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2 starts in more cases and shows its first picture sooner. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions and patched discs are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this build with programs that press the buttons, on Linux and without a screen. **Nobody has played it by hand yet.**

### New since 0.1.1

- **The game now also starts on a computer without a usable sound driver**, without sound. Before, it stopped at once.
- **The window stays black for less time at the first start.** The setup now prepares the graphics card at its end. On my busy test computer (Linux, NVIDIA) the first picture then came after about 10 seconds instead of 31 to 41, and the setup took about 20 seconds longer. I have not tried other cards and systems.
- On Linux with an NVIDIA card, pictures sometimes reach the card very slowly; in another port of mine such a start stayed slow until the game was restarted. The game now notices this and takes another way. In my tests of this game it did so once by itself, and the picture stayed the same. I have not measured its speed after such a change.

The game itself and its picture have not changed. I have not measured the speed again; the figures I have are from 0.1.1.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: on Linux the new version opened a card and a quick save from 0.1.1 and left the changed key file as it was.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-Linux-x64.tar.gz) and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-macOS-arm64.dmg) and copy WanganMidnight to Applications. The [ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.2/WanganMidnight-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.2/README.md#download-and-play). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first battle. That took about 10 minutes in my tests and can take longer on a slow computer. Keep the disc image available for play.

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

- **Picture:** window pictures of two battles and a Time Attack lap, on a graphics card under Linux: cars and plates are there once and the lettering is complete. This was seen with 0.1.1; captures of a battle and of the way from power-on into the first battle are the same in this version.
- **Story:** the first scenario from name entry through stages 1 to 7 and both battles of the final stage, each won, up to the end of the staff roll. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first four missions, each won and kept by the memory card after a restart. The fifth starts.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.
- **Memory card:** format, save, restart, load and overwrite.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from my disc with the AppImage, once fresh and once over 0.1.1, and started it with every setting that the RecompLauncher profile offers. The story, the missions and the lap were driven with earlier builds of this port, not with these packages.

### Known limits

- Not tested by hand: the picture in motion on a real screen, sound and films, real controllers and wheels.
- Not tested with a disc: a real Windows PC and a Mac. Starting the game through RecompLauncher is untested too.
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

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.2/docs/ACCEPTANCE.md)
