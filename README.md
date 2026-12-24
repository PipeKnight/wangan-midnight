# Wangan Midnight Recomp

An independent port of *Wangan Midnight* (湾岸ミッドナイト, Genki, 2002) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPS-20185`, version 1.02, only. The game's
menus are in Japanese.

Files are on the [Releases](https://github.com/PipeKnight/wangan-midnight/releases) page from v0.1.0 on. If that page is empty, the
first version is not out yet. **Nobody has played the port by hand yet**; the table below says what was tested and how.

No game data is included. You need an image of your own disc: `.iso`, or `.bin` with raw CD sectors.

## What works, and what nobody has tested

Everything was tested with programs that press the buttons, on Linux and without a screen.

| | |
| --- | --- |
| Seen working | The story of the first scenario through all seven stages before the final one and the first battle of the final stage, the first mission, a full Time Attack lap of the C1, saving and loading on a memory card |
| Not won | The last battle of the first scenario, against Asakura Akio. It runs, but no test has won it, so nobody has seen the ending |
| Not tested by hand | Screen, sound and films, real controllers and wheels |
| Not tested with a disc | A real Windows PC and a Mac. There the packages were only built, and tested with a made-up program |
| Not seen | Later missions, replays, other Time Attack courses |
| Does not work | i.LINK battles between two consoles |

[Status](docs/STATUS.md) names the evidence, [acceptance](docs/ACCEPTANCE.md) what is open, and [launcher features](docs/LAUNCHER.md)
what the RecompLauncher profile covers.

## Download and play

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `WanganMidnight-Windows-x64.exe`, or `WanganMidnight-Easy-Setup-Windows-x64.zip` for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `WanganMidnight-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+, Clang, CMake, Ninja, curl, SDL2 development files |
| macOS 15 or later, Apple Silicon | `WanganMidnight-macOS-arm64.dmg`, or the `.zip` for RecompLauncher | the same, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher. `SHA256SUMS` lists the
checksums. GitHub's tool shows where a file comes from:

```sh
gh attestation verify WanganMidnight-Windows-x64.exe --repo PipeKnight/wangan-midnight
```

Start it and choose your disc image. The first start builds the game, which can take tens of minutes. Later starts go straight to the
game. Keep the image where it is. Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\WanganMidnightRecomp`, `~/.local/share/WanganMidnightRecomp` or
`~/Library/Application Support/WanganMidnightRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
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

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).
The picture comes from [xlenore/ps2-covers](https://github.com/xlenore/ps2-covers), which had no licence on 25 December 2026.

I use AI coding tools to help implement and test the port.
