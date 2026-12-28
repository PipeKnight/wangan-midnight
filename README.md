# Wangan Midnight Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `f21f4eeb92ad69e3941519c20e6b2a3a8d07b853`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of *Wangan Midnight* (湾岸ミッドナイト, Genki, 2002) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPS-20185`, version 1.02, only. The game's
menus are in Japanese.

The current version is [1.0.1](docs/RELEASE-1.0.1.md). Its files are on the [Releases](https://github.com/PipeKnight/wangan-midnight/releases) page.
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

Start it and choose your disc image. The first start builds the game, which took about 10 minutes in my tests and needs about 260 MB, on Windows more for the build tools. A Linux system
without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the data folder; they take
1.5 GB there and change nothing in the system. If the data folder's path has characters such as `:` `,` `[` in it, the tools go to
`~/.local/share/game-build-tools` instead, because CMake cannot work from such a place. If something fails, the newest file in the folder `logs`
says why.

Later starts go straight to the game. A new version builds the game once more and keeps memory card, keys and quick saves. Keep the image where it is. Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\WanganMidnightRecomp`, `~/.local/share/WanganMidnightRecomp` or
`~/Library/Application Support/WanganMidnightRecomp`.

- **Keyboard:** W or Space accelerates, S brakes, A and D or the arrow keys steer, Q and E change gear, B is the reverse gear, C changes the view and Escape pauses. In the menus the arrow keys
  move, Enter chooses and C goes back. These keys are new in 1.0.0; a `keys.ini` with changed keys stays as it is.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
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

The runtime is [ps2nr](https://github.com/PipeKnight/ps2nr) adapts the original ps2-native-recomp at a
pinned revision plus the [patch stack](patches/order.txt) shared with my other PS2 ports. Several patches bring later upstream work
(MIT) to that revision; each file names its source. See [patches/LICENSE](patches/LICENSE). MIT licence.

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE).

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).
The picture comes from [xlenore/ps2-covers](https://github.com/xlenore/ps2-covers), which had no licence on 25 December 2026.

I use AI coding tools to help implement and test the port.
