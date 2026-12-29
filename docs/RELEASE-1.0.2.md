**If Wangan Midnight does not start from RecompLauncher on Windows and says "[WinError 50] The request is not supported", please take this version.** If your game already runs, you can stay with 1.0.1.

### What it is

Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this version with programs that press the buttons, on Linux and without a screen. **I have not tested it by hand.**

### New since 1.0.1

- **"[WinError 50] The request is not supported" on Windows:** the setup finished, but the game did not start from RecompLauncher. A player reported it for two of my other ports, and this one had the same fault.
- **Full screen on Linux without a window manager:** the window kept its small size, and a part of the picture was cut off. It now fills the display.
- **Faster start with the older Windows shader compiler (FXC):** where Direct3D 12 has only that one, the start no longer prepares resolutions that you don't use. The first switch to another resolution can take longer there. Everything else stays as it was.

Nothing else has changed. The new things in [1.0.1](https://github.com/PipeKnight/wangan-midnight/releases/tag/v1.0.1), such as the original CD, are part of this version too.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-Windows-x64.exe), run it and select the disc image. The [Easy Setup ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-Linux-x64.tar.gz) and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-macOS-arm64.dmg) and copy WanganMidnight to Applications. The [ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.0.2/WanganMidnight-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.2/README.md#download-and-play). Setup compiles the game on your computer and prepares the first battle. That took about 10 minutes in my tests and can take longer on a slow computer. Keep the disc image available for play.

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

**With the finished files of this version:**

- **Setup:** from the DVD copy and from my image of the original CD, on Linux. The game starts from both.
- **Update over 1.0.1:** memory card, keys and quick saves were unchanged after the setup, and a quick save of the old version loads. One of 1.0.0 goes on with the same pictures.
- **Pictures and sound:** from power-on into the first battle the 30 pictures I compared and the whole sound are the same as in 1.0.1, with both images.
- **Memory card:** format, save, restart, load and save again, with the CD image: the card is the same byte for byte as with 1.0.0.
- **Settings:** one start with every choice of every setting that RecompLauncher offers.
- **The Windows program** under Wine: it accepts both images, refuses wrong files and begins the setup.

**Shortly before, with the same change:**

- **The start on Windows:** the same start, with an input that cannot be used, fails with the old program and works with the new one. I tried that on Windows 11 with a stand-in for the game, not through RecompLauncher itself.
- **Full screen without a window manager:** seen on a simulated screen, beside 1.0.1: the picture is whole now.
- **The older shader compiler:** the change is not tested on such a computer.

**With 1.0.1 and earlier:**

- **The original disc:** I don't have it. I made an image like it from my copy, and it sets up and plays like the DVD copy. A player has since set 1.0.1 up from their original CD and says that it runs well (SteamOS).
- **The keys:** pressed one after the other in a window during the first battle, starting with the key file of an older version.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a battle and put back.
- **A computer without a graphics card:** started on Linux. The note appears and goes away after 12 seconds.
- **Picture:** from power-on into the first battle the game draws the same 60 test pictures as 0.1.3. A stretch of that battle on an NVIDIA card is unchanged too.
- **Windows:** a slightly earlier build did the whole setup from my disc under Wine on Linux and started the game.
- **Story:** the first scenario from name entry through stages 1 to 7 and both battles of the final stage, each won, up to the end of the staff roll. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first four missions, each won and kept by the memory card after a restart. The fifth starts.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. The story, the missions and the lap were driven with earlier builds of this port, not with these packages.

### Known limits

- Not tested by me: an image of the original CD itself, only the one I made. A player uses the real one.
- Not tested by hand: the picture in motion on a real screen, sound and films, real controllers and wheels.
- Not tested with a disc: a real Windows PC and a Mac. The Windows EXE ran on Linux under Wine. Starting the game through RecompLauncher itself is untested too.
- **SteamOS with its Gaming Mode, and AMD and Intel graphics are untested by me.** One player runs 1.0.1 on SteamOS. If it does not work for you there, please send me the newest file from the `logs` folder.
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

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v1.0.2/docs/ACCEPTANCE.md)
