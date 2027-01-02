# Wangan Midnight Recomp

An independent port of *Wangan Midnight* (湾岸ミッドナイト, Genki, 2002) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPS-20185`, version 1.02, only. The game's
menus are in Japanese.

The current version is [1.1.0](docs/RELEASE-1.1.0.md). Its files are on the [Releases](https://github.com/PipeKnight/wangan-midnight/releases) page.
**Nobody has played the port by hand yet**; the table below says what was tested and how.

No game data is included. You need an image of your own disc, which is a CD: `.bin` with raw sectors, or `.iso`.

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | The story of the first scenario, every stage won and the staff roll seen to its end, the first four missions, a full Time Attack lap of the C1, saving and loading on a memory card |
| Not tested by hand | Screen, sound and films, real controllers and wheels |
| Not tested with a disc | A real Windows PC and a Mac. A whole Windows setup and the first pictures ran under Wine on Linux; the Mac package was only built, and tested with a made-up program |
| Not seen | The ending movie, later missions, saved replays, other Time Attack courses |
| Does not work | i.LINK battles between two consoles |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md)
what the RecompLauncher profile covers.

## Download and play

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). On Windows, Intel graphics of the 4th Core generation (2013, such as HD Graphics 4400) and older have neither.
There the game should start from 1.0.0 on, but the processor has to draw the picture, and that is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `WanganMidnight-Windows-x64.exe`, or `WanganMidnight-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `WanganMidnight-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `WanganMidnight-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher. `SHA256SUMS` lists the
checksums. GitHub's tool shows where a file comes from:

```sh
gh attestation verify WanganMidnight-Windows-x64.exe --repo PipeKnight/wangan-midnight
```

Start it and choose your disc image. On Windows a window asks for it, together with the picture, resolution and controls, and then for the folder of the game's files. The first start builds the game, which took about 10 minutes in my tests and needs about 260 MB, on Windows more for the build tools. A Linux system
without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the data folder; they take
1.5 GB there and change nothing in the system. If the data folder's path has characters such as `:` `,` `[` in it, the tools go to
`~/.local/share/game-build-tools` instead, because CMake cannot work from such a place. If something fails, the newest file in the folder `logs`
says why.

Later starts go straight to the game. A new version builds the game once more and keeps memory card, keys and quick saves. Keep the image where it is. Memory card, keys, quick saves and logs are kept in the data folder: on Windows the one you chose, on Linux
`~/.local/share/WanganMidnightRecomp`, on a Mac `~/Library/Application Support/WanganMidnightRecomp`.

**The folder on Windows.** Everything of the game is in this one folder: memory card, keys, quick saves, logs, build tools and the compiled game, about 1.6 GB, or 2.3 GB with a `.bin` image. The first start suggests a folder beside the program.
An installation of an earlier version stays where it is, in `%LOCALAPPDATA%\WanganMidnightRecomp`. Hold Shift while you start the program, or use `--move`, to move the files, to another drive too. `--where` lists the places.
Hold Ctrl, or use `--settings`, to see the start window again after you switched it off. RecompLauncher chooses the folder itself and shows none of these windows.

- **Keyboard:** W or Space accelerates, S brakes, A and D or the arrow keys steer, Q and E change gear, B is the reverse gear, C changes the view and Escape pauses. In the menus the arrow keys
  move, Enter chooses and C goes back. These keys are new in 1.0.0; a `keys.ini` with changed keys stays as it is.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, display settings, keys, quit.
- **Display settings** in F1 holds full screen, window size, picture format, VSync, less input lag and the pictures a second. A change counts at once and is kept in `keys.ini`. With VSync off a picture does not wait for the screen, so it may tear. *Less input lag*
  lets no picture wait to be drawn; it can cost speed on slow PCs. Until you choose, the game runs as before. `--vsync on` or `off` and `--size` at the start win over the page.
- **Picture format** is on the same page: **4:3** is the picture as the game has it. **16:9, stretched** pulls the whole picture wide. With the **wide race camera** a race fills a window or screen that is wider than 4:3, up to 32:9, and shows more
  of the road. The dials, the mirror and the other displays keep their shape and stand nearer to the middle; the menus stay 4:3, with black sides. `--wide-camera`, `--widescreen` or `--original-aspect` choose it for one start.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

## Developing

```sh
python3 tools/disc.py IMAGE local/game          # identify the disc
CXX=clang++ python3 tools/build.py --entries tools/entries.txt --cpu auto  # translate and build the runner
python3 -m unittest discover -s tests           # needs no game data
python3 tools/package.py                        # packages for this system, in local/packages
```

`tools/port.sh IMAGE` builds the variant that `tools/run.py` uses for the recorded [test routes](docs/ACCEPTANCE.md#route-absolute-frames-unformatted-card).
`tools/entries.txt` lists code addresses that the translator cannot find by itself. For the Windows package see
[docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md).

Images, the boot program, generated code, saves and captures stay under `local/`, outside Git.

## Credits

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1) at a
pinned revision plus the [patch stack](patches/order.txt) shared with my other PS2 ports. Several patches bring later upstream work
(MIT) to that revision; each file names its source. See [patches/LICENSE](patches/LICENSE). MIT licence.

The start window on Windows, the choice of the folder and the check of the disc image and [tools/scratch.py](tools/scratch.py) are the unchanged files of my
[ps2nr](https://github.com/PipeKnight/ps2nr) at the commit in [packaging/kit/COMMIT](packaging/kit/COMMIT) (MIT).

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE).

Where the width of the game's view comes from was first known from the 16:9 patch for this disc in
[pcsx2_patches](https://github.com/PCSX2/pcsx2_patches) (read on 1 January 2027 at commit `1b2f9080d45ea626df84b818bcedf23c6edd635b`; the project had no licence file). None of its lines are used.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).
The picture comes from [xlenore/ps2-covers](https://github.com/xlenore/ps2-covers), which had no licence on 25 December 2026.

I use AI coding tools to help implement and test the port.
