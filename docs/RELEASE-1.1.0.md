This update gives races a **wide camera without black bars**, Windows a **start window** in which you also choose the folder, and the F1 menu a page with **display settings**.

### What it is

Wangan Midnight (湾岸ミッドナイト, Genki, 2002) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPS-20185, version 1.02)**, as `.iso` or as `.bin` with raw CD sectors. Other editions are not accepted. No game files or BIOS are included. The game's menus are in Japanese.

I tested this port with programs that press the buttons, on Linux and without a screen. **For this version I used no real Windows PC and no graphics card: the processor drew every picture. I have not tested it by hand either.** If you try it on Windows, I would be glad to hear how it goes.

### New since 1.0.2

- **Wide race camera, wished for by a player.** A race can now fill a 16:9 screen, or a wider one up to 32:9, and shows more of the road at the sides. Nothing is stretched: dials, mirror and the other displays keep their shape. Choose it under "Picture format" in the Windows start window, in F1 under Display settings, or in RecompLauncher's settings. At first the picture stays 4:3. "16:9, stretched" pulls the whole picture wide, the menus included.
- **Display settings in F1:** full screen, window size, picture format, VSync, less input lag and a line with the pictures a second. Changes count at once and are kept, except full screen.
- **Windows: a start window.** It asks for the disc image and your settings and remembers them. If you do not want to see it at every start, take away the tick at the bottom. It comes back when you hold Ctrl while you start the program, or start it with `--settings`. Nothing changes for RecompLauncher.
- **Windows: you choose the folder.** Until now everything went to drive C. The first start asks where the game's files should go. If you already have the game, it stays where it is; hold Shift while you start the program to move everything, to another drive too.
- **A slow disk stops the game less often.** The disc image is now read beside the game, and ahead of it where it reads on in a row. The first read at a new place can still hold the game for a moment.
- **The setup gives slow computers the time they need.** The last long step ended after an hour, even if it was still getting on. Now it ends only after an hour in which nothing happens at all, and it shows how far it is.
- **Folders with unusual letters** in their names no longer stop the setup on Windows.
- **Mac: the own Python of macOS (3.9) should now be enough.** With it the setup stopped with an error near its end. I have not tried the whole setup on a Mac.
- **Auto for the resolution is fairer:** it no longer goes down to 1x only because the game was compiling something.
- **Starting the game twice** is now refused with a message. The second start used to wait without a word.

**Coming from an earlier version?** Start the new version with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-Windows-x64.exe), run it, choose the disc image and your settings, then the folder for the game's files. The [Easy Setup ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-Linux-x64.tar.gz) and run `WanganMidnight/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-macOS-arm64.dmg) and copy WanganMidnight to Applications. The [ZIP](https://github.com/PipeKnight/wangan-midnight/releases/download/v1.1.0/WanganMidnight-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/wangan-midnight/blob/v1.1.0/README.md#download-and-play). Setup compiles the game on your computer and prepares the first battle. That took 10 to 20 minutes in my tests and can take longer on a slow computer. Keep the disc image available for play.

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

The gears are automatic unless you choose otherwise in the game. The quick menu holds quick saves, picture, resolution, display settings, keys and quit. For analog triggers, choose "Controller with the triggers as pedals" in the Windows start window or launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake. A wheel layout is available with `--controls wheel`; I have not tried it in this game.

### What I tested

**With the finished files of this version, on Linux:**

- **The files:** checksums are right, and the packages for the three systems hold the same program files. For the Mac I looked into the ZIP; GitHub's build compares the app in the DMG with it. The program knows the right disc and refuses a wrong file.
- **Settings:** one start with every choice of every setting that RecompLauncher offers.
- **Settings of the start window:** a `keys.ini` as the window writes it before the first start is taken over and completed.

**Shortly before, with the same program files and the real disc:**

- **Update over 1.0.2:** the whole setup took 20 minutes on a busy computer. Memory card, keys and the quick save were unchanged afterwards, the old build was gone, and the quick save of 1.0.2 loads. With that card both versions show the same mission menus.
- **Starting twice:** the second start is refused while the game runs.
- **4:3 is as before:** from power-on into the first battle and over a recorded win of stage 1, all 255 compared pictures, the sound and the number of processor cycles are the same as in 1.0.2.

**A few hours earlier, with a slightly older build of this version:**

- **Wide camera:** a whole first battle at 16:9 and 21:9, and at 16:9 Time Attack, the first mission up to its result and the pause menu. Time, speed and life bars run as at 4:3.
- **Display settings:** the picture formats changed in F1 during a battle in a window, drawn by the processor. Each change showed at once and was kept.

**On GitHub's machines, without the game:**

- **The start window and the folder on Windows:** used by a test program on Windows, with a made-up game instead of the real one: first start, settings, later starts, moving to another drive, refused folders.

**With 1.0.2 and earlier:**

- **The original disc:** I don't have it. I made an image like it from my copy, and it sets up and plays like the DVD copy. A player has since set 1.0.1 up from their original CD and says that it runs well (SteamOS).
- **The keys:** pressed one after the other in a window during the first battle, starting with the key file of an older version.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a battle and put back.
- **A computer without a graphics card:** started on Linux. The note appears and goes away after 12 seconds.
- **Picture:** from power-on into the first battle the game draws the same 60 test pictures as 0.1.3. A stretch of that battle on an NVIDIA card is unchanged too.
- **Windows:** a slightly earlier build did the whole setup from my disc under Wine on Linux and started the game.
- **Story:** the first scenario from name entry through stages 1 to 7 and both battles of the final stage, each won, up to the end of the staff roll. I drove it in parts, each continued from a saved state.
- **Mission mode:** the first four missions, each won and kept by the memory card after a restart. The fifth starts.
- **Time Attack:** a full lap of the C1, with the record still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. The story, the later missions and the full lap were driven with earlier builds of this port, not with this version.

### Known limits

- **The wide race camera is new.** I have seen it in the first battle, in Time Attack and in the first mission, never on a graphics card. Later stages and courses are untested with it. The menus stay 4:3, with black sides.
- Not tested by me: an image of the original CD itself, only the one I made. A player uses the real one.
- Not tested by hand: the picture in motion on a real screen, sound and films, real controllers and wheels.
- **Not tested with a disc: a real Windows PC and a Mac.** The Windows EXE of 1.0.2 and earlier ran on Linux under Wine; that of 1.1.0 has only run on GitHub's machines, without the game. Starting the game through RecompLauncher itself is untested too.
- **SteamOS with its Gaming Mode, and AMD and Intel graphics are untested by me.** One player ran 1.0.1 on SteamOS. If it does not work for you there, please send me the newest file from the `logs` folder.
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

[Setup and controls](https://github.com/PipeKnight/wangan-midnight/blob/v1.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/wangan-midnight/blob/v1.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/wangan-midnight/blob/v1.1.0/docs/ACCEPTANCE.md)
