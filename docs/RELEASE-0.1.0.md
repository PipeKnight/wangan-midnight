This is the first public build of my independent port of Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions and patched discs are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this build with programs that press the buttons, on Linux and without a screen. **Nobody has played it by hand yet, and the last battle of the first scenario has not been won in my tests.** Everything before that battle has.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v0.1.0/WanganMidnight-Windows-x64.exe), run it and select the disc image. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage, or extract the tarball and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy WanganMidnight to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.0/README.md#download-and-play). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first battle, which can take tens of minutes. Keep the disc image available for play.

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

- **Story:** the first scenario from name entry through stages 1 to 7, each won, and the first of the two battles of the final stage. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first mission, won and kept by the memory card after a restart.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.
- **Memory card:** format, save, restart, load and overwrite.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **The final battle, against Asakura Akio's S30 Z, has never been won in my tests.** The battle itself runs, and losing it leads to the game over screen as it should. So I have not seen what follows a win: the end of the scenario and the ending movie.
- Not tested by hand: the picture on a real screen, sound and films, real controllers and wheels.
- Not tested with a disc: a real Windows PC and a Mac. Starting the game through RecompLauncher is untested too.
- Not seen: missions after the first, courses other than the C1 in Time Attack, replays.
- i.LINK battles between two consoles do not work. The game behaves as if no cable were connected.
- The game keeps the progress of a scenario only when it is finished; that is how I read its memory card. Use a quick save (F1) to stop in the middle of the story.
- A place or mode I have not played can stutter on first use while something new is compiled. Try 1x if the game is slow.

If something is wrong, please [open an issue](https://github.com/PipeKnight/wangan-midnight/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v0.1.0/docs/ACCEPTANCE.md)
